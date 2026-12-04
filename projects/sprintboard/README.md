# SprintBoard — Project & Task Management App

A full-stack, multi-page project management dashboard built with Flask, SQLite, Jinja templates, HTML, CSS and vanilla JavaScript.

## Features
- Overview dashboard with project/task metrics and a status distribution chart
- Projects page: create and delete projects, view completion progress
- Tasks page: create, update status, delete, search and filter by status/priority
- SQLite persistence with foreign-key cascade deletion
- JSON summary endpoint at `/api/summary`
- CSV export at `/export/tasks.csv`
- Responsive layout, accessible form labels and confirmation prompts
- Demo seed data on first launch
- Dockerfile and automated unit tests

## Run locally
Python 3.10+ recommended.

```bash
cd projects/sprintboard
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Run tests
```bash
python -m unittest discover -s tests -v
```

## Run with Docker
```bash
docker build -t sprintboard .
docker run --rm -p 8000:8000 -e SECRET_KEY=change-this -e SPRINTBOARD_DATABASE=/app/data/sprintboard.db -v sprintboard-data:/app/data sprintboard
```
For persistent Docker data, set `SPRINTBOARD_DATABASE=/app/data/sprintboard.db` and mount the volume at `/app/data`.

## Deploy on Render

The included `render.yaml` defines a starter web service and persistent disk. In Render, create a new Blueprint from this repository and select the `render.yaml` configuration. Review the service and disk settings before deploying. The persistent disk keeps the SQLite database across restarts; the free tier may not support persistent disks, so choose a plan that supports them or switch to a managed database.

## API
- `GET /api/summary` — project count, task count and task totals grouped by status.
- `GET /export/tasks.csv` — download all tasks as CSV.

## Notes
This is a portfolio/demo application, not a production multi-user service. It has no authentication or role-based access. Before public multi-user deployment, add authentication, CSRF protection, rate limiting, per-user data isolation, managed database storage and secure secret management. Set `SECRET_KEY` in the deployment environment; the fallback key is for local development only.
