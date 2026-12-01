
from pathlib import Path
from email.utils import parsedate_to_datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

BASE_DIR = Path(__file__).resolve().parent.parent
CREDENTIALS_PATH = BASE_DIR / "credentials.json"
TOKEN_PATH = BASE_DIR / "token.json"

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

IMPORTANT_KEYWORDS = [
    "staj", "intern", "internship", "mülakat", "interview", "değerlendirme",
    "davet", "invitation", "etkinlik", "sempozyum", "zirve", "webinar",
    "başvuru", "application", "teklif", "kabul", "tübitak", "kariyer",
    "hr", "ik", "insan kaynakları", "talent", "recruitment", "assessment",
    "toyota", "baykar", "ford", "tofaş", "pepsico", "coca-cola", "şişecam", "aselsan", "thy"
]

IGNORE_SENDERS = [
    "noreply", "no-reply", "newsletter", "bülten", "kampanya",
    "indirim", "marketing", "promo", "info@", "bildirim"
]

def get_gmail_service():
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                return None
            flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_PATH), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PATH, "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)

def format_email_date(raw_date: str) -> str:
    if not raw_date:
        return ""
    try:
        dt = parsedate_to_datetime(raw_date)
        return dt.strftime("%d.%m.%Y • %H:%M")
    except Exception:
        return raw_date[:16]

def is_important_email(sender: str, subject: str, snippet: str) -> tuple[bool, str]:
    sender_low = sender.lower()
    text_all = f"{subject} {snippet}".lower()

    has_keyword = any(kw in text_all for kw in IMPORTANT_KEYWORDS)
    is_automated = any(ig in sender_low for ig in IGNORE_SENDERS)

    if has_keyword:
        if any(w in text_all for w in ["staj", "intern", "mülakat", "interview", "başvuru", "talent"]):
            return True, "💼 Staj / Kariyer"
        if any(w in text_all for w in ["davet", "invitation", "etkinlik", "sempozyum", "zirve"]):
            return True, "🎟️ Davet / Etkinlik"
        return True, "📌 Önemli"

    if not is_automated and "@" in sender_low:
        return True, "👤 Bireysel"

    return False, ""

def fetch_daily_important_emails(max_results: int = 15):
    service = get_gmail_service()
    if not service:
        return {"error": "credentials_missing", "emails": []}

    query = "category:primary newer_than:1d"
    results = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    messages = results.get("messages", [])

    important_list = []
    for msg in messages:
        msg_data = service.users().messages().get(
            userId="me",
            id=msg["id"],
            format="metadata",
            metadataHeaders=["From", "Subject", "Date"]
        ).execute()

        headers = {h["name"]: h["value"] for h in msg_data.get("payload", {}).get("headers", [])}
        sender = headers.get("From", "Bilinmeyen Gönderici")
        subject = headers.get("Subject", "(Konu Yok)")
        raw_date = headers.get("Date", "")
        snippet = msg_data.get("snippet", "")

        important, tag = is_important_email(sender, subject, snippet)
        if important:
            clean_sender = sender.split("<")[0].strip().strip('"') or sender
            important_list.append({
                "id": msg["id"],
                "sender": clean_sender,
                "subject": subject,
                "date": format_email_date(raw_date),
                "snippet": snippet[:110] + "..." if len(snippet) > 110 else snippet,
                "tag": tag
            })

    return {"error": None, "emails": important_list}