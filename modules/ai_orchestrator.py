
import os
import json
from datetime import date, timedelta
from dotenv import load_dotenv
from google import genai
from modules.tasks import add_task, get_all_tasks
from modules.career_manager import add_application, get_all_applications, update_application_status
from modules.study_manager import add_study_topic
from modules.memory_system import add_memory, get_memory_context_text

load_dotenv()

def process_user_command(user_message: str, chat_history: list) -> tuple[str, str | None]:
    """
    Kullanıcının doğal dildeki mesajını anlar:
    - Görev ekleme / listeleme
    - Başvuru ekleme / durum güncelleme
    - Çalışma konusu ekleme
    - Hafızaya yeni tercih kaydetme
    - Modül yönlendirmesi veya genel asistan yanıtı üretme
    Dönüş: (asistan_yaniti, yonlendirilecek_sekme_veya_None)
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "buraya_api_anahtarini_yapistir":
        return "⚠️ `.env` dosyasında geçerli bir `GEMINI_API_KEY` bulunamadı.", None

    client = genai.Client(api_key=api_key)
    today_str = date.today().strftime("%d.%m.%Y")
    tomorrow_str = (date.today() + timedelta(days=1)).strftime("%d.%m.%Y")
    user_context = get_memory_context_text()
    tasks = get_all_tasks()
    apps = get_all_applications()

    tasks_text = "\n".join([f"- #{t['id']} {t['name']} ({t['category']}, {t['start_date']} -> {t['due_date']}, Durum: {'Bitti' if t['done'] else 'Bekliyor'})" for t in tasks[:10]]) or "Görev yok."
    apps_text = "\n".join([f"- #{a['id']} {a['company']} - {a['role']} ({a['status']})" for a in apps[:10]]) or "Başvuru yok."
    recent_chat = "\n".join([f"{m['role']}: {m['content']}" for m in chat_history[-6:]])

    system_prompt = f"""
Sen kullanıcının Personal AI Agent (Kişisel Yapay Zeka İşletim Sistemi) ana asistanısın.
Bugünün tarihi: {today_str} (Yarın: {tomorrow_str})

KULLANICI HAFIZASI:
{user_context}

MEVCUT GÖREVLER:
{tasks_text}

MEVCUT BAŞVURULAR:
{apps_text}

SON KONUŞMALAR:
{recent_chat}

Kullanıcının mesajını analiz et ve SADECE aşağıdaki JSON formatında yanıt ver (başka hiçbir metin veya markdown bloğu ekleme):
{{
  "action": "add_task | add_application | update_application | add_study | add_memory | navigate | chat",
  "target_tab": "🏠 Ana Panel | 📚 Study Manager | 💼 Career Manager | 🔬 Research Assistant | 🧠 Memory System | null",
  "params": {{
    "task_name": "...",
    "category": "📚 Eğitim | 💼 Kariyer | 🌿 Kişisel",
    "priority": "Yüksek | Orta | Düşük",
    "start_date": "GG.AA.YYYY",
    "due_date": "GG.AA.YYYY",
    "company": "...",
    "role": "...",
    "status": "📝 Hazırlanıyor | 📤 Başvuruldu | 🧪 Test / Case | 🎙️ Mülakat | 🎉 Teklif | ❌ Olumsuz",
    "subject": "...",
    "topic": "...",
    "mem_category": "⚙️ Kişisel Tercih",
    "mem_title": "...",
    "mem_content": "..."
  }},
  "reply": "Kullanıcıya vereceğin samimi, net ve yardımcı Türkçe yanıt"
}}

Kurallar:
- Kullanıcı bir görev/ödev/hatırlatma eklemek istiyorsa action="add_task" seç. Tarih belirtmediyse start_date="{today_str}", due_date="{today_str}" yap. "Yarın" dediyse "{tomorrow_str}" kullan.
- Kullanıcı bir staj/iş başvurusu kaydetmek istiyorsa action="add_application" seç.
- Mevcut bir şirketin başvuru durumunu değiştirmek istiyorsa (ör. mülakat oldu) action="update_application" seç ve company ile status alanlarını doldur.
- Çalışma konusu eklemek istiyorsa action="add_study" seç.
- "Bunu unutma / hafızana kaydet / tercihimi bil" derse action="add_memory" seç.
- "Araştırma modülüne geç / kariyer ekranını aç" derse action="navigate" seç ve target_tab'i doldur.
- Diğer tüm sohbet, özetleme, tavsiye ve soru-cevap durumlarında action="chat" seç.
"""

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"{system_prompt}\n\nKULLANICI MESAJI: {user_message}"
        )
        raw = response.text.strip()
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

        data = json.loads(raw)
        action = data.get("action", "chat")
        params = data.get("params", {})
        reply = data.get("reply", "Tamamdır!")
        target_tab = data.get("target_tab")
        if target_tab == "null":
            target_tab = None

        if action == "add_task" and params.get("task_name"):
            add_task(
                name=params["task_name"],
                category=params.get("category", "📚 Eğitim"),
                priority=params.get("priority", "Orta"),
                start_date=params.get("start_date", today_str),
                due_date=params.get("due_date", today_str)
            )
        elif action == "add_application" and params.get("company"):
            add_application(
                company=params["company"],
                role=params.get("role", "Stajyer"),
                status=params.get("status", "📤 Başvuruldu"),
                deadline=today_str,
                notes="AI Assistant üzerinden eklendi"
            )
        elif action == "update_application" and params.get("company"):
            comp_low = params["company"].lower()
            for a in apps:
                if comp_low in a["company"].lower():
                    update_application_status(a["id"], params.get("status", "🎙️ Mülakat"))
                    break
        elif action == "add_study" and params.get("topic"):
            add_study_topic(
                subject=params.get("subject", "📐 Yöneylem Araştırması"),
                topic=params["topic"],
                progress=0,
                next_review=tomorrow_str,
                notes="AI Assistant üzerinden eklendi"
            )
        elif action == "add_memory" and params.get("mem_content"):
            add_memory(
                category=params.get("mem_category", "⚙️ Kişisel Tercih"),
                title=params.get("mem_title", "Kullanıcı Notu"),
                content=params["mem_content"]
            )

        return reply, target_tab if action == "navigate" else None

    except Exception as e:
        return f"İsteğini işlerken küçük bir sorun oluştu: {str(e)}", None