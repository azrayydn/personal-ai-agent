import sqlite3
import unittest
from datetime import date, timedelta


class TestPersonalAIAgentCore(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        self.cursor = self.conn.cursor()
        self.cursor.execute(
            "CREATE TABLE tasks (id INTEGER PRIMARY KEY, title TEXT, start_date TEXT, due_date TEXT, status TEXT)"
        )

    def tearDown(self):
        self.conn.close()

    def test_task_insertion_and_urgency_window(self):
        today = date.today()
        due = today + timedelta(days=2)
        self.cursor.execute(
            "INSERT INTO tasks (title, start_date, due_date, status) VALUES (?, ?, ?, ?)",
            ("Yoneylem Simpleks Tekrari", today.isoformat(), due.isoformat(), "Bekliyor"),
        )
        self.conn.commit()

        row = self.cursor.execute("SELECT title, due_date FROM tasks").fetchone()
        self.assertEqual(row[0], "Yoneylem Simpleks Tekrari")
        self.assertEqual((date.fromisoformat(row[1]) - today).days, 2)


if __name__ == "__main__":
    unittest.main()