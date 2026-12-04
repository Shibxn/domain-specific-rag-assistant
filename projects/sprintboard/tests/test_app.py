import tempfile
import unittest
from pathlib import Path

from app import app, init_db


class SprintBoardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        app.config.update(TESTING=True, DATABASE=str(Path(self.temp.name) / "test.db"))
        self.client = app.test_client()
        with app.app_context():
            init_db()

    def tearDown(self):
        self.temp.cleanup()

    def test_dashboard_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Task overview", response.data)

    def test_create_project_and_task(self):
        response = self.client.post("/projects", data={"name": "Test project"}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        with app.app_context():
            from app import get_db
            project_id = get_db().execute("SELECT id FROM projects WHERE name='Test project'").fetchone()["id"]
        response = self.client.post("/tasks", data={"title": "Ship feature", "project_id": project_id}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Ship feature", response.data)

    def test_summary_api(self):
        response = self.client.get("/api/summary")
        self.assertEqual(response.status_code, 200)
        self.assertIn("by_status", response.get_json())

    def test_csv_export(self):
        response = self.client.get("/export/tasks.csv")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"title", response.data)


if __name__ == "__main__":
    unittest.main()
