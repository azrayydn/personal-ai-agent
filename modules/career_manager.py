import os
from dotenv import load_dotenv
from google import genai
from database.db import get_connection
from modules.memory_system import get_memory_context_text

load_dotenv()

def add_application(company: str, role: str, status: str, deadline: str, notes: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO applications (company, role, status, deadline, notes) VALUES (?, ?, ?, ?, ?)",
        (company, role, status, deadline, notes)
    )
    conn.commit()
    conn.close()

def get_all_applications():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows

def update_application_status(app_id: int, new_status: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE applications SET status = ? WHERE id = ?", (new_status, app_id))
    conn.commit()
    conn.close()

def delete_application(app_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()
    conn.close()

def analyze_job_posting(company: str, job_text: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "buraya_api_anahtarini_yapistir":
        return "⚠️ `.env` dosyasında geçerli bir `GEMINI_API_KEY` bulunamadı. Lütfen API anahtarını ekleyip uygulamayı yenile."

    client = genai.Client(api_key=api_key)
    user_context = get_memory_context_text()

    prompt = f"""
Sen deneyimli bir kariyer danışmanı ve Endüstri Mühendisliği mülakat koçusun.
Aşağıdaki aday profilini ve hedef iş/staj ilanını karşılaştırarak net, yapılandırılmış bir analiz sun:

ADAY PROFİLİ (Hafıza Sistemi):
{user_context}

HEDEF ŞİRKET: {company or "Belirtilmedi"}
İLAN METNİ:
{job_text}

Lütfen yanıtını şu 4 başlık altında ver:
1. **🎯 Uyum Skoru (100 üzerinden) & Kısa Değerlendirme**
2. **✅ Güçlü Eşleşen Yetkinliklerin** (Adayın mevcut projeleri ve araçlarıyla doğrudan örtüşenler)
3. **⚡ Öne Çıkarılması Gereken Anahtar Kelimeler & Eksikler** (CV'de veya mülakatta mutlaka vurgulanması gerekenler)
4. **🎙️ Bu İlana Özel 5 Olası Mülakat Sorusu ve Kısa Cevap Stratejisi**
"""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"❌ Gemini API hatası oluştu: {str(e)}"