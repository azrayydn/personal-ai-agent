
from database.db import get_connection

def add_memory(category: str, title: str, content: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user_memory (category, title, content) VALUES (?, ?, ?)",
        (category, title, content)
    )
    conn.commit()
    conn.close()

def get_all_memories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM user_memory ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def delete_memory(memory_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM user_memory WHERE id = ?", (memory_id,))
    conn.commit()
    conn.close()

def get_memory_context_text() -> str:
    memories = get_all_memories()
    if not memories:
        return "Kullanıcı hakkında kayıtlı özel hafıza bilgisi yok."
    lines = [f"- [{m['category']}] {m['title']}: {m['content']}" for m in memories]
    return "\n".join(lines)