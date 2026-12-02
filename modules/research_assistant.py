
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from database.db import get_connection
from modules.memory_system import get_memory_context_text

load_dotenv()

def save_research_report(topic: str, sub_questions: str, report_md: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO research_reports (topic, sub_questions, report_md) VALUES (?, ?, ?)",
        (topic, sub_questions, report_md)
    )
    conn.commit()
    conn.close()

def get_all_research_reports():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM research_reports ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def delete_research_report(report_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM research_reports WHERE id = ?", (report_id,))
    conn.commit()
    conn.close()

def run_structured_research(topic: str, depth: str) -> tuple[str, str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "buraya_api_anahtarini_yapistir":
        return "", "⚠️ `.env` dosyasında geçerli bir `GEMINI_API_KEY` bulunamadı."

    client = genai.Client(api_key=api_key)
    user_context = get_memory_context_text()

    prompt = f"""
Sen akademik ve endüstriyel araştırmalar yürüten uzman bir Araştırma Asistanısın.
Kullanıcının profili ve hedeflerini göz önünde bulundurarak aşağıdaki araştırma konusunu derinlemesine incele:

KULLANICI BAĞLAMI:
{user_context}

ARAŞTIRMA KONUSU: {topic}
DETAY SEVİYESİ: {depth}

Lütfen çıktını tam olarak şu iki ana bölümde yapılandır:
### 1. Alt Araştırma Soruları
Konuyu 4-5 net alt araştırma sorusuna ayır.

### 2. Kaynak Karşılaştırması ve Sentez Raporu
- Güncel literatür ve endüstriyel yaklaşımları karşılaştır (yöntem, avantaj, kısıtlar).
- Bulduğun gerçek kaynaklara ve çalışmalara atıf yap (yazar/kurum, yıl, başlık veya URL).
- Kullanıcının projelerine (ör. kestirimci bakım, yöneylem, veri analitiği) uygulanabilir somut çıkarımlarla bitir.
"""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[{"google_search": {}}]
            )
        )
        full_text = response.text or "Rapor oluşturulamadı."
        sub_q_part = full_text.split("### 2.")[0].strip() if "### 2." in full_text else "Alt sorular rapor içinde yer alıyor."
        return sub_q_part, full_text
    except Exception as e:
        return "", f"❌ Araştırma sırasında hata oluştu: {str(e)}"