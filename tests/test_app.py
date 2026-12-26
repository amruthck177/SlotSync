import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app import create_app


class AppSmokeTests(unittest.TestCase):
    def test_health_and_home_on_isolated_database(self):
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / "test.db")
            with patch("database.db.DB_PATH", database):
                app = create_app()
                app.config["TESTING"] = True
                with app.test_client() as client:
                    health = client.get("/health")
                    self.assertEqual(health.status_code, 200)
                    self.assertEqual(health.json["status"], "ok")
                    self.assertEqual(client.get("/").status_code, 200)


if __name__ == "__main__":
    unittest.main()
