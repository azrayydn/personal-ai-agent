import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "agent.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Görevler Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            start_date TEXT,
            due_date TEXT NOT NULL,
            done INTEGER DEFAULT 0
        )
    """)
    cursor.execute("PRAGMA table_info(tasks)")
    columns = [col[1] for col in cursor.fetchall()]
    if "start_date" not in columns:
        cursor.execute("ALTER TABLE tasks ADD COLUMN start_date TEXT")
        cursor.execute("UPDATE tasks SET start_date = due_date WHERE start_date IS NULL")

    # 2. Memory System Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 3. Career Manager (Başvurular) Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL,
            deadline TEXT,
            notes TEXT,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 4. Study Manager Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            progress INTEGER DEFAULT 0,
            next_review TEXT,
            notes TEXT
        )
    """)

    # 5. Research Assistant Tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS research_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            sub_questions TEXT,
            report_md TEXT,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # Başlangıç Hafıza Kayıtları (Eğer tablo boşsa ekle)
    cursor.execute("SELECT COUNT(*) FROM user_memory")
    if cursor.fetchone()[0] == 0:
        seed_memories = [
            ("🎓 Akademik", "Bölüm & Odak", "Endüstri Mühendisliği 3. sınıf öğrencisi. Yöneylem Araştırması, İstatistiksel Kalite Kontrol, Sistem Simülasyonu ve Veri Analitiği ana odak alanları."),
            ("💻 Teknik Stack", "Yazılım & Araçlar", "Python, C# (WinForms), MS SQL Server (T-SQL), Power BI, Minitab, Jamovi, Arena, Simio, İleri Excel."),
            ("🎯 Kariyer Hedefi", "Yaz 2027 Stajı", "Otomotiv, savunma ve üretim sektörlerinde (Toyota, Baykar, Ford Otosan, Tofaş, P&G, PepsiCo, Coca-Cola, Şişecam) Veri Analitiği, Üretim Planlama, Dijital Dönüşüm veya Satın Alma stajı."),
            ("🔬 Araştırma", "TÜBİTAK 2209-A", "Kestirimci bakım çizelgeleme ve dinamik kalite kontrol optimizasyonu üzerine bireysel araştırma projesi."),
            ("🇬🇧 Dil Hedefi", "YDS / YÖKDİL 2027", "2027 YDS ve YÖKDİL sınavlarından en az 70 puan hedefi.")
        ]
        cursor.executemany(
            "INSERT INTO user_memory (category, title, content) VALUES (?, ?, ?)",
            seed_memories
        )

    conn.commit()
    conn.close()