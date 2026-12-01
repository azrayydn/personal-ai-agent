import os
import sys
from pathlib import Path
from datetime import date
from dotenv import load_dotenv
import telebot

# Ana proje dizinini Python yoluna ekle
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR))

from database.db import init_db
from modules.tasks import get_all_tasks
from modules.career_manager import get_all_applications
from modules.ai_orchestrator import process_user_command

load_dotenv()
init_db()

TOKEN = os.getenv("TELEGRAM_TOKEN", "").strip()
if not TOKEN:
    raise ValueError("⚠️ .env dosyasında TELEGRAM_TOKEN bulunamadı!")

bot = telebot.TeleBot(TOKEN)
chat_histories = {}

@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    text = (
        "🤖 *Personal AI Agent — Telegram Bağlantısı Aktif!*\n\n"
        "Bana doğal dille yazarak tüm sistemini yönetebilirsin:\n"
        "• _Yarın için 2 saat Yöneylem tekrarı ekle_\n"
        "• _Toyota staj başvurumu mülakat yap_\n"
        "• `/ozet` — Bugünkü görevlerini ve başvuru durumunu gösterir"
    )
    bot.reply_to(message, text, parse_mode="Markdown")

@bot.message_handler(commands=["ozet"])
def send_daily_summary(message):
    today_str = date.today().strftime("%d.%m.%Y")
    tasks = get_all_tasks()
    pending = [t for t in tasks if t["done"] == 0]
    apps = get_all_applications()

    lines = [f"📅 *Günlük Ajanda Özeti ({today_str})*\n"]
    lines.append(f"⏳ *Bekleyen Görevler ({len(pending)}):*")
    if not pending:
        lines.append("• Harika, bekleyen görev yok!")
    else:
        for t in pending[:8]:
            lines.append(f"• {t['name']} ({t['category']} | Son: {t['due_date']})")

    lines.append(f"\n💼 *Aktif Başvurular ({len(apps)}):*")
    for a in apps[:5]:
        lines.append(f"• {a['company']} — {a['role']} [{a['status']}]")

    bot.reply_to(message, "\n".join(lines), parse_mode="Markdown")

@bot.message_handler(func=lambda m: True)
def handle_natural_message(message):
    uid = message.chat.id
    history = chat_histories.setdefault(uid, [])
    history.append({"role": "user", "content": message.text})

    reply, _ = process_user_command(message.text, history)
    history.append({"role": "assistant", "content": reply})
    bot.reply_to(message, reply)

if __name__ == "__main__":
    print("🤖 Telegram Bot dinlemede... Durdurmak için Ctrl+C")
    bot.infinity_polling()