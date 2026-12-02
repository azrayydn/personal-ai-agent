
import os
from datetime import date, timedelta
from dotenv import load_dotenv
from google import genai
from database.db import get_connection
from modules.memory_system import get_memory_context_text

load_dotenv()

def add_study_topic(subject: str, topic: str, progress: int, next_review: str, notes: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO study_topics (subject, topic, progress, next_review, notes) VALUES (?, ?, ?, ?, ?)",
        (subject, topic, progress, next_review, notes)
    )
    conn.commit()
    conn.close()

def get_all_study_topics():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM study_topics ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def update_study_progress(topic_id: int, new_progress: int):
    # Aralıklı tekrar (Spaced Repetition): İlerleme arttıkça sonraki tekrar tarihini ötele
    days_add = 1 if new_progress < 40 else (3 if new_progress < 80 else 7)
    next_rev = (date.today() + timedelta(days=days_add)).strftime("%d.%m.%Y")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE study_topics SET progress = ?, next_review = ? WHERE id = ?",
        (new_progress, next_rev, topic_id)
    )
    conn.commit()
    conn.close()

def delete_study_topic(topic_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM study_topics WHERE id = ?", (topic_id,))
    conn.commit()
    conn.close()

def generate_daily_study_plan(available_hours: float, focus_area: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "buraya_api_anahtarini_yapistir":
        return "⚠️ `.env` dosyasında geçerli bir `GEMINI_API_KEY` bulunamadı."

    client = genai.Client(api_key=api_key)
    user_context = get_memory_context_text()
    topics = get_all_study_topics()
    topics_summary = "\n".join(
        [f"- {t['subject']} | {t['topic']} (İlerleme: %{t['progress']}, Tekrar: {t['next_review']})" for t in topics]
    ) or "Henüz kayıtlı konu yok."

    prompt = f"""
Sen Endüstri Mühendisliği öğrencisi için çalışan akıllı bir eğitim ve çalışma planlayıcısısın.
Aşağıdaki bağlama göre bugün için saatlik bloklara ayrılmış, uygulanabilir bir çalışma programı ve tekrar/test önerisi hazırla:

KULLANICI HAFIZASI:
{user_context}

KAYITLI DERS & KONULAR:
{topics_summary}

BUGÜNKÜ MÜSAİT SÜRE: {available_hours} saat
ÖNCELİKLİ ODAK ALANI: {focus_area}

Lütfen yanıtını net, maddeli ve saat blokları halinde (ör. 09:30 - 11:00) ver. Sonuna kısa bir aktif hatırlama / mini test tavsiyesi ekle.
"""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"❌ Gemini API hatası: {str(e)}"