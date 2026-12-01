from database.db import get_connection

def add_task(name: str, category: str, priority: str, start_date: str, due_date: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (name, category, priority, start_date, due_date, done) VALUES (?, ?, ?, ?, ?, 0)",
        (name, category, priority, start_date, due_date)
    )
    conn.commit()
    conn.close()

def get_all_tasks():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tasks ORDER BY done ASC, id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def toggle_task_status(task_id: int, current_status: int):
    new_status = 0 if current_status == 1 else 1
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE tasks SET done = ? WHERE id = ?", (new_status, task_id))
    conn.commit()
    conn.close()

def delete_task(task_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()