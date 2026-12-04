from __future__ import annotations

import csv
import io
import os
import sqlite3
from datetime import date, datetime
from pathlib import Path

from flask import Flask, Response, abort, flash, g, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = Path(os.environ.get("SPRINTBOARD_DATABASE", BASE_DIR / "sprintboard.db"))

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-me")
app.config["DATABASE"] = str(DATABASE)


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            color TEXT NOT NULL DEFAULT '#8b9cf7',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            title TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'To do' CHECK(status IN ('To do','In progress','Done')),
            priority TEXT NOT NULL DEFAULT 'Medium' CHECK(priority IN ('Low','Medium','High')),
            due_date TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """)
    if db.execute("SELECT COUNT(*) FROM projects").fetchone()[0] == 0:
        cursor = db.execute("INSERT INTO projects(name,description,color) VALUES(?,?,?)",
            ("Website refresh", "Plan and ship the next version of the company website.", "#8b9cf7"))
        project_id = cursor.lastrowid
        db.executemany("""INSERT INTO tasks(project_id,title,description,status,priority,due_date)
            VALUES(?,?,?,?,?,?)""", [
            (project_id, "Audit current pages", "Review content, navigation and performance.", "Done", "Medium", date.today().isoformat()),
            (project_id, "Create component library", "Define reusable UI patterns and tokens.", "In progress", "High", date.today().isoformat()),
            (project_id, "Build responsive homepage", "Implement mobile-first homepage layout.", "To do", "High", None),
        ])
        db.commit()


@app.before_request
def ensure_db() -> None:
    init_db()


def project_or_404(project_id: int):
    project = get_db().execute("SELECT * FROM projects WHERE id=?", (project_id,)).fetchone()
    if project is None:
        abort(404)
    return project


@app.get("/")
def dashboard():
    db = get_db()
    stats = {
        "projects": db.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
        "tasks": db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0],
        "completed": db.execute("SELECT COUNT(*) FROM tasks WHERE status='Done'").fetchone()[0],
        "in_progress": db.execute("SELECT COUNT(*) FROM tasks WHERE status='In progress'").fetchone()[0],
    }
    recent = db.execute("""SELECT t.*, p.name AS project_name, p.color AS project_color
        FROM tasks t JOIN projects p ON p.id=t.project_id
        ORDER BY CASE t.status WHEN 'In progress' THEN 0 WHEN 'To do' THEN 1 ELSE 2 END,
        COALESCE(t.due_date,'9999-12-31'), t.id DESC LIMIT 6""").fetchall()
    chart_rows = db.execute("SELECT status, COUNT(*) AS total FROM tasks GROUP BY status").fetchall()
    chart = {row["status"]: row["total"] for row in chart_rows}
    return render_template("dashboard.html", stats=stats, recent=recent, chart=chart)


@app.get("/projects")
def projects():
    rows = get_db().execute("""SELECT p.*, COUNT(t.id) AS task_count,
        SUM(CASE WHEN t.status='Done' THEN 1 ELSE 0 END) AS done_count
        FROM projects p LEFT JOIN tasks t ON t.project_id=p.id
        GROUP BY p.id ORDER BY p.created_at DESC""").fetchall()
    return render_template("projects.html", projects=rows)


@app.post("/projects")
def create_project():
    name = request.form.get("name", "").strip()
    if not name:
        flash("Project name is required.", "error")
        return redirect(url_for("projects"))
    get_db().execute("INSERT INTO projects(name,description,color) VALUES(?,?,?)",
        (name[:80], request.form.get("description", "").strip()[:500],
         request.form.get("color", "#8b9cf7")))
    get_db().commit()
    flash("Project created.", "success")
    return redirect(url_for("projects"))


@app.post("/projects/<int:project_id>/delete")
def delete_project(project_id: int):
    project_or_404(project_id)
    get_db().execute("DELETE FROM projects WHERE id=?", (project_id,))
    get_db().commit()
    flash("Project and its tasks deleted.", "success")
    return redirect(url_for("projects"))


@app.get("/tasks")
def tasks():
    db = get_db()
    status = request.args.get("status", "")
    priority = request.args.get("priority", "")
    query = request.args.get("q", "").strip()
    sql = """SELECT t.*, p.name AS project_name, p.color AS project_color
        FROM tasks t JOIN projects p ON p.id=t.project_id WHERE 1=1"""
    params = []
    if status in ("To do", "In progress", "Done"):
        sql += " AND t.status=?"; params.append(status)
    if priority in ("Low", "Medium", "High"):
        sql += " AND t.priority=?"; params.append(priority)
    if query:
        sql += " AND (t.title LIKE ? OR t.description LIKE ?)"; params.extend([f"%{query}%", f"%{query}%"])
    sql += " ORDER BY CASE t.status WHEN 'In progress' THEN 0 WHEN 'To do' THEN 1 ELSE 2 END, t.id DESC"
    rows = db.execute(sql, params).fetchall()
    project_rows = db.execute("SELECT id,name FROM projects ORDER BY name").fetchall()
    return render_template("tasks.html", tasks=rows, projects=project_rows,
        selected_status=status, selected_priority=priority, search=query)


@app.post("/tasks")
def create_task():
    db = get_db()
    title = request.form.get("title", "").strip()
    project_id = request.form.get("project_id", type=int)
    if not title or not project_id or not db.execute("SELECT id FROM projects WHERE id=?", (project_id,)).fetchone():
        flash("Choose a project and enter a task title.", "error")
        return redirect(url_for("tasks"))
    status = request.form.get("status", "To do")
    priority = request.form.get("priority", "Medium")
    if status not in ("To do", "In progress", "Done"): status = "To do"
    if priority not in ("Low", "Medium", "High"): priority = "Medium"
    due = request.form.get("due_date") or None
    db.execute("""INSERT INTO tasks(project_id,title,description,status,priority,due_date)
        VALUES(?,?,?,?,?,?)""", (project_id, title[:120],
        request.form.get("description", "").strip()[:500], status, priority, due))
    db.commit()
    flash("Task added.", "success")
    return redirect(url_for("tasks"))


@app.post("/tasks/<int:task_id>/update")
def update_task(task_id: int):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    if task is None: abort(404)
    status = request.form.get("status", task["status"])
    if status not in ("To do", "In progress", "Done"): abort(400)
    db.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    db.commit()
    flash("Task status updated.", "success")
    return redirect(request.referrer or url_for("tasks"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id: int):
    db = get_db()
    cursor = db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    if cursor.rowcount == 0: abort(404)
    db.commit()
    flash("Task deleted.", "success")
    return redirect(url_for("tasks"))


@app.get("/api/summary")
def api_summary():
    db = get_db()
    counts = {row["status"]: row["total"] for row in db.execute(
        "SELECT status, COUNT(*) AS total FROM tasks GROUP BY status")}
    return jsonify({"projects": db.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
        "tasks": sum(counts.values()), "by_status": counts})


@app.get("/export/tasks.csv")
def export_tasks():
    rows = get_db().execute("""SELECT p.name AS project,t.title,t.description,t.status,t.priority,t.due_date
        FROM tasks t JOIN projects p ON p.id=t.project_id ORDER BY p.name,t.id""").fetchall()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["project", "title", "description", "status", "priority", "due_date"])
    writer.writerows([tuple(row) for row in rows])
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=sprintboard-tasks.csv"})


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, message="We couldn't find that page."), 404


@app.errorhandler(500)
def server_error(_error):
    return render_template("error.html", code=500, message="Something went wrong. Please try again."), 500


if __name__ == "__main__":
    with app.app_context():
        init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
