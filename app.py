import streamlit as st
from modules.study_manager import (
    add_study_topic, get_all_study_topics,
    update_study_progress, delete_study_topic, generate_daily_study_plan
)
from modules.research_assistant import (
    save_research_report, get_all_research_reports,
    delete_research_report, run_structured_research
)
from modules.ai_orchestrator import process_user_command
from modules.memory_system import add_memory, get_all_memories, delete_memory
from modules.career_manager import (
    add_application, get_all_applications,
    update_application_status, delete_application, analyze_job_posting
)
from datetime import date, datetime, timedelta
from database.db import init_db
import importlib
import modules.tasks as tasks_module
importlib.reload(tasks_module)
from modules.tasks import add_task, get_all_tasks, toggle_task_status, delete_task
from integrations.gmail_service import fetch_daily_important_emails

# Veritabanını başlat
init_db()

# Sayfa yapılandırması
st.set_page_config(
    page_title="Personal AI Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "active_tab" not in st.session_state:
    st.session_state.active_tab = "🏠 Ana Panel"

def parse_tr_date(date_str: str) -> date:
    try:
        return datetime.strptime(date_str, "%d.%m.%Y").date()
    except Exception:
        return date.today()

def get_task_color_theme(start_date_str: str, due_date_str: str, ref_date: date = None):
    """
    - Tek günlük iş (start_date == due_date): Mor
    - Çok günlük iş ve ref_date itibarıyla bitişe <= 2 gün kaldıysa: Kırmızı
    - Çok günlük iş ve ref_date itibarıyla bitişe >= 3 gün varsa: Yeşil
    """
    if ref_date is None:
        ref_date = date.today()

    start_dt = parse_tr_date(start_date_str or due_date_str)
    due_dt = parse_tr_date(due_date_str)
    days_left = (due_dt - ref_date).days

    if start_dt == due_dt:
        return ("#8B5CF6", "#F3E8FF", "#6D28D9", "Günlük İş")
    elif days_left <= 2:
        lbl = "Son Gün!" if days_left == 0 else ("Süresi Doldu" if days_left < 0 else f"Son {days_left} Gün")
        return ("#EF4444", "#FEE2E2", "#B91C1C", lbl)
    else:
        return ("#10B981", "#D1FAE5", "#047857", f"{days_left} Gün Var")

# Canlı Bebek Mavisi & Modern Beyaz Kart Tasarımı (CSS)
st.markdown("""
<style>
    header[data-testid="stHeader"] {
        background-color: transparent !important;
    }

    .stApp {
        background: linear-gradient(135deg, #D6ECFF 0%, #E6F4FF 50%, #CFE8FF 100%) !important;
        color: #0F172A !important;
    }

    .block-container {
        max-width: 1420px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3, h4, p, label, span,
    [data-testid="stMarkdownContainer"] {
        color: #0F172A !important;
    }

    .hero-banner {
        background: linear-gradient(120deg, #FFFFFF 0%, #F0F8FF 100%);
        border: 1px solid #BAE0FF;
        border-radius: 20px;
        padding: 18px 26px;
        margin-bottom: 14px;
        box-shadow: 0 8px 24px rgba(14, 116, 144, 0.08);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .hero-title {
        font-size: 1.7rem;
        font-weight: 800;
        color: #0369A1 !important;
        margin: 0;
        letter-spacing: -0.5px;
    }

    .hero-subtitle {
        font-size: 0.9rem;
        color: #475569 !important;
        margin-top: 3px;
        margin-bottom: 0;
    }

    .status-pill {
        background: #E0F2FE;
        color: #0369A1 !important;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 700;
        border: 1px solid #BAE0FF;
    }

    /* 1 Aylık Yatay Kaydırmalı Ajanda (Ekranda Aynı Anda 3 Gün Görünür) */
    .agenda-scroll-wrapper {
        display: flex;
        flex-direction: row;
        gap: 18px;
        overflow-x: auto;
        scroll-snap-type: x mandatory;
        padding: 6px 4px 16px 4px;
        scrollbar-width: thin;
        scrollbar-color: #7DD3FC #E0F2FE;
    }

    .agenda-scroll-wrapper::-webkit-scrollbar {
        height: 9px;
    }

    .agenda-scroll-wrapper::-webkit-scrollbar-track {
        background: #E0F2FE;
        border-radius: 10px;
    }

    .agenda-scroll-wrapper::-webkit-scrollbar-thumb {
        background: #38BDF8;
        border-radius: 10px;
    }

    .agenda-day-card {
        flex: 0 0 calc(33.333% - 12px);
        min-width: 310px;
        scroll-snap-align: start;
        background-color: #FFFFFF;
        border: 1px solid #BAE0FF;
        border-radius: 18px;
        padding: 16px 18px;
        min-height: 210px;
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.06);
    }

    .agenda-day-today {
        background: linear-gradient(180deg, #F0F9FF 0%, #FFFFFF 100%);
        border: 2px solid #0284C7 !important;
        box-shadow: 0 8px 20px rgba(2, 132, 199, 0.14) !important;
    }

    .agenda-week-divider {
        flex: 0 0 12px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .agenda-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1.5px solid #E2E8F0;
        padding-bottom: 10px;
        margin-bottom: 12px;
    }

    .agenda-day-name {
        font-size: 0.95rem;
        font-weight: 800;
        color: #0369A1 !important;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }

    .agenda-day-date {
        font-size: 0.84rem;
        font-weight: 700;
        color: #475569 !important;
        background: #F1F5F9;
        padding: 3px 10px;
        border-radius: 12px;
    }

    .agenda-task-chip {
        border-radius: 12px;
        padding: 9px 12px;
        margin-bottom: 8px;
        font-size: 0.85rem;
        font-weight: 700;
        line-height: 1.3;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }

    /* Form ve Modül Kartları */
    [data-testid="stForm"] {
        background-color: #FFFFFF !important;
        border: 1px solid #BAE0FF !important;
        border-radius: 20px !important;
        padding: 20px !important;
        box-shadow: 0 10px 25px rgba(2, 132, 199, 0.07) !important;
    }

    .module-card {
        background-color: #FFFFFF;
        border: 1px solid #BAE0FF;
        border-radius: 20px;
        padding: 22px;
        margin-bottom: 16px;
        box-shadow: 0 8px 20px rgba(2, 132, 199, 0.06);
    }

    .stTextInput input,
    .stDateInput input,
    .stNumberInput input,
    .stTextArea textarea,
    [data-baseweb="input"],
    [data-baseweb="base-input"],
    [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1.5px solid #CBD5E1 !important;
        border-radius: 12px !important;
        min-height: 42px !important;
    }

    .stTextInput input:focus,
    .stDateInput input:focus,
    .stTextArea textarea:focus,
    [data-baseweb="select"] > div:focus-within {
        border-color: #0284C7 !important;
        box-shadow: 0 0 0 3px rgba(2, 132, 199, 0.15) !important;
    }

    [data-baseweb="select"] span,
    [data-baseweb="select"] div,
    [data-baseweb="select"] svg {
        color: #0F172A !important;
        fill: #0F172A !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="menu"],
    [data-baseweb="calendar"],
    ul[role="listbox"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #BAE0FF !important;
        border-radius: 12px !important;
    }

    ul[role="listbox"] li:hover {
        background-color: #E0F2FE !important;
    }

    [data-testid="stFormSubmitButton"] > button,
    div[data-testid="stButton"] > button[kind="primary"] {
        background: linear-gradient(90deg, #0284C7 0%, #38BDF8 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.25) !important;
        transition: all 0.2s ease !important;
    }

    [data-testid="stFormSubmitButton"] > button p,
    div[data-testid="stButton"] > button[kind="primary"] p {
        color: #FFFFFF !important;
    }

    div[data-testid="stButton"] > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #0369A1 !important;
        border: 1px solid #BAE0FF !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.15s ease !important;
    }

    div[data-testid="stButton"] > button[kind="secondary"]:hover {
        background-color: #E0F2FE !important;
        border-color: #0284C7 !important;
        transform: translateY(-1px);
    }

    .stat-card {
        background-color: #FFFFFF;
        border: 1px solid #BAE0FF;
        border-radius: 16px;
        padding: 12px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(2, 132, 199, 0.06);
    }

    .stat-number {
        font-size: 1.45rem;
        font-weight: 800;
        color: #0284C7 !important;
        margin: 0;
    }

    .stat-label {
        font-size: 0.8rem;
        color: #64748B !important;
        margin: 0;
    }

    .task-card {
        background-color: #FFFFFF;
        border: 1px solid #BAE0FF;
        border-left: 6px solid #0284C7;
        border-radius: 16px;
        padding: 13px 16px;
        margin-bottom: 10px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }

    .empty-box {
        background-color: #FFFFFF;
        border: 1.5px dashed #7DD3FC;
        border-radius: 16px;
        padding: 24px 18px;
        text-align: center;
        color: #475569 !important;
    }

    .badge-pill {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.74rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# Üst Banner
st.markdown("""
<div class="hero-banner">
    <div>
        <div class="hero-title">🤖 Personal AI Agent</div>
        <p class="hero-subtitle">Yaşam, Eğitim, Kariyer, Araştırma ve Hafıza Yönetim Merkezi</p>
    </div>
    <div class="status-pill">🟢 Gmail Bağlı &nbsp;•&nbsp; 📅 30 Günlük Ajanda Aktif</div>
</div>
""", unsafe_allow_html=True)

# Üst Modül Navigasyon Barı
nav_items = [
    "🏠 Ana Panel",
    "🤖 AI Assistant",
    "📚 Study Manager",
    "💼 Career Manager",
    "🔬 Research Assistant",
    "🧠 Memory System"
]

nav_cols = st.columns(len(nav_items), gap="small")
for idx, item in enumerate(nav_items):
    with nav_cols[idx]:
        btn_type = "primary" if st.session_state.active_tab == item else "secondary"
        if st.button(item, key=f"nav_{idx}", use_container_width=True, type=btn_type):
            st.session_state.active_tab = item
            st.rerun()

st.markdown("<div style='margin-bottom: 12px;'></div>", unsafe_allow_html=True)

# ==============================================================================
# SEKME 1: ANA PANEL
# ==============================================================================
if st.session_state.active_tab == "🏠 Ana Panel":
    tasks = get_all_tasks()
    today = date.today()
    end_month = today + timedelta(days=29)

    # Başlık ve Renk Açıklamaları
    st.markdown(f"""
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:8px;">
        <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
            <h3 style="margin:0;">📅 Aylık Ajanda ({today.strftime('%d.%m')} – {end_month.strftime('%d.%m.%Y')})</h3>
            <span class="badge-pill" style="background:#F3E8FF; color:#6D28D9 !important; border:1px solid #C4B5FD;">🟣 Günlük İşler</span>
            <span class="badge-pill" style="background:#FEE2E2; color:#B91C1C !important; border:1px solid #FCA5A5;">🔴 Süresi Az (1-2 Gün)</span>
            <span class="badge-pill" style="background:#D1FAE5; color:#047857 !important; border:1px solid #6EE7B7;">🟢 Süresi Bol (3+ Gün)</span>
        </div>
        <span style="font-size:0.82rem; font-weight:600; color:#0369A1 !important;">👉 Diğer günler ve haftalar için sağa kaydırın</span>
    </div>
    """, unsafe_allow_html=True)

    # 30 Günlük Yatay Kaydırmalı Ajanda Oluşturma (Girintisiz Tek Satır HTML)
    day_names_tr = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    months_tr = ["", "Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]

    cards_html_list = []
    for i in range(30):
        current_day = today + timedelta(days=i)
        is_today = (i == 0)
        week_num = (i // 7) + 1
        today_class = "agenda-day-today" if is_today else ""
        day_label = f"{day_names_tr[current_day.weekday()]} • BUGÜN" if is_today else f"{day_names_tr[current_day.weekday()]} (H{week_num})"
        date_badge = f"{current_day.day:02d} {months_tr[current_day.month]}"

        # Başlangıç <= current_day <= Bitiş aralığındaki görevleri bul
        day_tasks = []
        for t in tasks:
            s_dt = parse_tr_date(t.get("start_date") or t["due_date"])
            d_dt = parse_tr_date(t["due_date"])
            if s_dt <= current_day <= d_dt:
                day_tasks.append(t)

        if not day_tasks:
            inner_tasks_html = '<div style="text-align:center; color:#94A3B8 !important; font-size:0.82rem; margin-top:42px;">Bu gün için plan yok</div>'
        else:
            chips = []
            for t in day_tasks:
                border_c, bg_c, text_c, status_lbl = get_task_color_theme(t.get("start_date"), t["due_date"], current_day)
                done_style = "text-decoration: line-through; opacity: 0.55;" if t["done"] == 1 else ""
                check_icon = "✅ " if t["done"] == 1 else ""
                chip = f'<div class="agenda-task-chip" style="background:{bg_c}; border-left: 5px solid {border_c}; color:{text_c} !important; {done_style}"><div>{check_icon}{t["name"]}</div><div style="font-size:0.72rem; opacity:0.85; margin-top:3px;">{t["category"]} • {status_lbl}</div></div>'
                chips.append(chip)
            inner_tasks_html = "".join(chips)

        card_html = f'<div class="agenda-day-card {today_class}"><div class="agenda-header"><span class="agenda-day-name">{day_label}</span><span class="agenda-day-date">{date_badge}</span></div>{inner_tasks_html}</div>'
        cards_html_list.append(card_html)

    full_agenda_html = f'<div class="agenda-scroll-wrapper">{"".join(cards_html_list)}</div>'
    st.markdown(full_agenda_html, unsafe_allow_html=True)

    st.markdown("<hr style='border: none; border-top: 1px solid #BAE0FF; margin: 16px 0 20px 0;'>", unsafe_allow_html=True)

    # --- ALT 3 SÜTUN (GÖREV EKLE | GÖREV LİSTESİ | ÖNEMLİ MAİLLER) ---
    left_col, mid_col, mail_col = st.columns([1.0, 1.35, 1.05], gap="large")

    # 1. SÜTUN: YENİ GÖREV (BAŞLANGIÇ VE BİTİŞ TARİHLİ)
    with left_col:
        st.markdown("### ✨ Yeni Görev")
        with st.form("task_form", clear_on_submit=True):
            task_name = st.text_input("Görev adı", placeholder="Örn: Makale taraması...")
            c1, c2 = st.columns(2)
            with c1:
                category = st.selectbox("Kategori", ["📚 Eğitim", "💼 Kariyer", "🌿 Kişisel"])
            with c2:
                priority = st.selectbox("Öncelik", ["Yüksek", "Orta", "Düşük"])

            d1, d2 = st.columns(2)
            with d1:
                start_date_val = st.date_input("Başlangıç tarihi", value=date.today())
            with d2:
                due_date_val = st.date_input("Bitiş tarihi", value=date.today())

            submitted = st.form_submit_button("➕ Ajandaya Ekle", use_container_width=True)

            if submitted:
                if not task_name.strip():
                    st.warning("Lütfen bir görev adı yaz.")
                elif due_date_val < start_date_val:
                    st.error("Bitiş tarihi başlangıç tarihinden önce olamaz.")
                else:
                    add_task(
                        name=task_name.strip(),
                        category=category,
                        priority=priority,
                        start_date=start_date_val.strftime("%d.%m.%Y"),
                        due_date=due_date_val.strftime("%d.%m.%Y")
                    )
                    st.rerun()

    # 2. SÜTUN: GÖREV LİSTESİ
    with mid_col:
        total_tasks = len(tasks)
        done_tasks = sum(1 for t in tasks if t["done"] == 1)
        pending_tasks = total_tasks - done_tasks

        m1, m2, m3 = st.columns(3)
        with m1:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{total_tasks}</p><p class="stat-label">Toplam</p></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{pending_tasks}</p><p class="stat-label">Bekleyen</p></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{done_tasks}</p><p class="stat-label">Tamamlanan</p></div>', unsafe_allow_html=True)

        st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)
        st.markdown("### 📋 Tüm Görevlerim")

        if not tasks:
            st.markdown('<div class="empty-box"><h4 style="margin:0; color:#0284C7 !important;">Henüz bir görevin bulunmuyor ✨</h4><p style="margin-top:8px; margin-bottom:0; font-size:0.9rem; color:#64748B !important;">Sol taraftan başlangıç ve bitiş tarihi seçerek ilk görevini ekleyebilirsin.</p></div>', unsafe_allow_html=True)
        else:
            with st.container(height=420, border=False):
                for task in tasks:
                    s_str = task.get("start_date") or task["due_date"]
                    d_str = task["due_date"]
                    border_color, badge_bg, badge_text, time_label = get_task_color_theme(s_str, d_str)
                    is_done = task["done"] == 1
                    title_style = "text-decoration: line-through; opacity: 0.55;" if is_done else ""
                    status_icon = "✅" if is_done else "⏳"
                    date_range_text = f"📅 {d_str}" if s_str == d_str else f"📅 {s_str} ➔ {d_str}"

                    card_col, btn1_col, btn2_col = st.columns([4.6, 0.7, 0.7], vertical_alignment="center")
                    with card_col:
                        st.markdown(f'<div class="task-card" style="border-left-color: {border_color};"><div style="display:flex; justify-content:space-between; align-items:center;"><span style="font-weight:700; font-size:0.96rem; {title_style}">{status_icon} {task["name"]}</span><span class="badge-pill" style="background:{badge_bg}; color:{badge_text} !important;">{time_label}</span></div><div style="margin-top:5px; font-size:0.8rem; color:#64748B !important;">{task["category"]} &nbsp;•&nbsp; {date_range_text} &nbsp;•&nbsp; Öncelik: {task["priority"]}</div></div>', unsafe_allow_html=True)
                    with btn1_col:
                        if st.button("✔", key=f"done_{task['id']}", help="Tamamlandı"):
                            toggle_task_status(task["id"], task["done"])
                            st.rerun()
                    with btn2_col:
                        if st.button("🗑", key=f"del_{task['id']}", help="Sil"):
                            delete_task(task["id"])
                            st.rerun()

    # 3. SÜTUN: ÖNEMLİ MAİLLER
    with mail_col:
        col_title, col_refresh = st.columns([3.5, 1], vertical_alignment="center")
        with col_title:
            st.markdown("### 📬 Önemli Mailler")
        with col_refresh:
            if st.button("🔄", key="refresh_mail", help="Mailleri yenile"):
                st.rerun()

        mail_result = fetch_daily_important_emails()

        if mail_result["error"] == "credentials_missing":
            st.markdown('<div class="empty-box"><p style="font-weight:700; color:#0369A1 !important; margin-bottom:6px;">Gmail Bağlantısı Bekleniyor</p><p style="font-size:0.85rem; color:#64748B !important; margin:0;"><b>credentials.json</b> dosyası bekleniyor.</p></div>', unsafe_allow_html=True)
        elif not mail_result["emails"]:
            st.markdown('<div class="empty-box"><p style="font-weight:700; color:#0284C7 !important; margin:0;">Bugün önemli mail yok ✨</p><p style="font-size:0.85rem; color:#64748B !important; margin-top:6px; margin-bottom:0;">Son 24 saatte staj, davet veya bireysel ileti gelmedi.</p></div>', unsafe_allow_html=True)
        else:
          with st.container(height=500, border=False):
                for idx_m, mail in enumerate(mail_result["emails"]):
                    st.markdown(f'<div class="task-card" style="border-left-color: #38BDF8; margin-bottom: 4px;"><div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;"><span class="badge-pill" style="background:#E0F2FE; color:#0369A1 !important;">{mail["tag"]}</span><span style="font-size:0.74rem; font-weight:600; color:#64748B !important;">🕒 {mail.get("date", "")}</span></div><div style="font-weight:700; font-size:0.93rem; color:#0F172A !important;">{mail["subject"]}</div><div style="font-size:0.79rem; font-weight:600; color:#0284C7 !important; margin-top:2px;">👤 {mail["sender"]}</div><div style="font-size:0.79rem; color:#64748B !important; margin-top:6px; line-height:1.35;">{mail["snippet"]}</div></div>', unsafe_allow_html=True)

                    m_btn1, m_btn2 = st.columns(2, gap="small")
                    with m_btn1:
                        if st.button("📅 Göreve Ekle", key=f"mail_task_{idx_m}", use_container_width=True):
                            today_s = date.today().strftime("%d.%m.%Y")
                            cat = "💼 Kariyer" if "Staj" in mail["tag"] or "Kariyer" in mail["tag"] else "📚 Eğitim"
                            add_task(
                                name=f"Mail: {mail['subject'][:45]}",
                                category=cat,
                                priority="Yüksek",
                                start_date=today_s,
                                due_date=today_s
                            )
                            st.toast("Mail ajandaya günlük görev olarak eklendi!", icon="📅")
                            st.rerun()
                    with m_btn2:
                        if st.button("💼 Başvuruya Aktar", key=f"mail_app_{idx_m}", use_container_width=True):
                            today_s = date.today().strftime("%d.%m.%Y")
                            sender_clean = mail["sender"].split("<")[0].strip() or "Şirket"
                            add_application(
                                company=sender_clean[:35],
                                role=mail["subject"][:45],
                                status="📤 Başvuruldu",
                                deadline=today_s,
                                notes="Gmail akışından tek tıkla aktarıldı"
                            )
                            st.toast("Başvuru Career Manager'a eklendi!", icon="💼")
                    st.markdown("<div style='margin-bottom: 8px;'></div>", unsafe_allow_html=True)
                    

# ==============================================================================
# SEKME 2: AI ASSISTANT (MERKEZİ ASİSTAN & DOĞAL DİL YÖNLENDİRİCİ)
# ==============================================================================
elif st.session_state.active_tab == "🤖 AI Assistant":
    if "ai_messages" not in st.session_state:
        st.session_state.ai_messages = [
            {"role": "assistant", "content": "Merhaba Azra! Ben senin Personal AI Agent asistanınım. Doğal dille görev ekleyebilir, çalışma konusu kaydedebilir, staj başvurularını güncelleyebilir veya hafızama yeni tercihler ekleyebilirsin."}
        ]

    chat_col, info_col = st.columns([2.2, 1], gap="large")
    with chat_col:
        st.markdown('<div class="module-card" style="padding:16px 22px;"><h3 style="margin:0; color:#0369A1 !important;">🤖 AI Assistant — Merkezi Yönlendirici</h3><p style="color:#475569 !important; font-size:0.88rem; margin:4px 0 0 0;">Hafızana bağlı doğal dil anlama, görev oluşturma ve modüller arası yönlendirme</p></div>', unsafe_allow_html=True)

        with st.container(height=400, border=False):
            for msg in st.session_state.ai_messages:
                is_user = msg["role"] == "user"
                bg = "#E0F2FE" if is_user else "#FFFFFF"
                border_c = "#0284C7" if is_user else "#8B5CF6"
                sender_lbl = "👤 Sen" if is_user else "🤖 AI Agent"
                st.markdown(f'<div class="task-card" style="background:{bg}; border-left-color:{border_c};"><div style="font-size:0.78rem; font-weight:800; color:#0369A1 !important; margin-bottom:4px;">{sender_lbl}</div><div style="font-size:0.92rem; line-height:1.45;">{msg["content"]}</div></div>', unsafe_allow_html=True)

        with st.form("ai_chat_form", clear_on_submit=True):
            user_cmd = st.text_input("Komut veya mesaj yaz...", placeholder="Örn: Yarın için Yüksek öncelikli Yöneylem Simpleks tekrarı görevi ekle")
            if st.form_submit_button("Gönder ✨", use_container_width=True):
                if user_cmd.strip():
                    st.session_state.ai_messages.append({"role": "user", "content": user_cmd.strip()})
                    with st.spinner("Düşünüyorum ve ilgili modüle işliyorum..."):
                        reply_text, nav_target = process_user_command(user_cmd.strip(), st.session_state.ai_messages)
                    st.session_state.ai_messages.append({"role": "assistant", "content": reply_text})
                    if nav_target:
                        st.session_state.active_tab = nav_target
                    st.rerun()

    with info_col:
        st.markdown('<div class="module-card"><h4 style="margin-top:0; color:#0284C7 !important;">⚡ Neler Söyleyebilirsin?</h4><p style="font-size:0.84rem; color:#475569 !important;">• <b>Görev:</b> "Yarın için 2 saat YDS kelime çalışması görevi ekle"</p><p style="font-size:0.84rem; color:#475569 !important;">• <b>Kariyer:</b> "Ford Otosan Veri Analitiği stajına başvurdum, kaydet"</p><p style="font-size:0.84rem; color:#475569 !important;">• <b>Güncelleme:</b> "Toyota başvurumu mülakat aşamasına çek"</p><p style="font-size:0.84rem; color:#475569 !important;">• <b>Hafıza:</b> "Hafızana kaydet: Akşam 21:00 sonrası ağır ders çalışmıyorum"</p><p style="font-size:0.84rem; color:#475569 !important; margin-bottom:0;">• <b>Yönlendirme:</b> "Araştırma asistanını aç"</p></div>', unsafe_allow_html=True)
        if st.button("🧹 Sohbeti Temizle", use_container_width=True):
            st.session_state.ai_messages = [st.session_state.ai_messages[0]]
            st.rerun()

# ==============================================================================
# SEKME 3: STUDY MANAGER (EĞİTİM YÖNETİMİ & TEKRAR PLANLAMA)
# ==============================================================================
elif st.session_state.active_tab == "📚 Study Manager":
    topics = get_all_study_topics()
    st_left, st_right = st.columns([1.25, 1.15], gap="large")

    with st_left:
        st.markdown("### 📚 Ders, Python & YDS Konu Takibi")
        with st.form("study_form", clear_on_submit=True):
            sc1, sc2 = st.columns(2)
            with sc1:
                subj = st.selectbox("Ders / Alan", [
                    "📐 Yöneylem Araştırması",
                    "📊 İstatistiksel Kalite Kontrol",
                    "⚙️ Sistem Simülasyonu",
                    "💻 Python & Veri Analitiği",
                    "🇬🇧 YDS / YÖKDİL (Hedef 70+)",
                    "🗄️ SQL & Power BI"
                ])
            with sc2:
                topic_name = st.text_input("Konu Başlığı", placeholder="Örn: Dualite & Duyarlılık Analizi")

            sc3, sc4 = st.columns(2)
            with sc3:
                prog_val = st.slider("Mevcut Hakimiyet (%)", 0, 100, 20, step=10)
            with sc4:
                rev_date = st.date_input("Sonraki Tekrar Tarihi", value=date.today() + timedelta(days=1))

            st_notes = st.text_input("Çalışma / Test Notu", placeholder="Örn: 20 soru çözülecek, özet çıkarılacak")
            if st.form_submit_button("➕ Çalışma Konusu Ekle", use_container_width=True):
                if topic_name.strip():
                    add_study_topic(subj, topic_name.strip(), prog_val, rev_date.strftime("%d.%m.%Y"), st_notes.strip())
                    st.rerun()
                else:
                    st.warning("Lütfen bir konu başlığı gir.")

        st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)

        if not topics:
            st.markdown('<div class="empty-box"><p style="font-weight:700; color:#0284C7 !important; margin:0;">Henüz eklenmiş çalışma konusu yok 📚</p><p style="font-size:0.85rem; color:#64748B !important; margin-top:6px; margin-bottom:0;">Yukarıdan derslerini, Python konularını veya YDS hedeflerini ekleyebilirsin.</p></div>', unsafe_allow_html=True)
        else:
            for tp in topics:
                tc1, tc2, tc3 = st.columns([3.5, 1.5, 0.6], vertical_alignment="center")
                with tc1:
                    bar_color = "#10B981" if tp["progress"] >= 70 else ("#F59E0B" if tp["progress"] >= 40 else "#0284C7")
                    st.markdown(f'<div class="task-card" style="border-left-color:{bar_color};"><div style="display:flex; justify-content:space-between; align-items:center;"><span style="font-weight:800; font-size:0.95rem;">{tp["topic"]}</span><span class="badge-pill" style="background:#E0F2FE; color:#0369A1 !important;">%{tp["progress"]}</span></div><div style="font-size:0.79rem; color:#64748B !important; margin-top:4px;">{tp["subject"]} &nbsp;•&nbsp; 🔁 Tekrar: {tp["next_review"]} &nbsp;•&nbsp; {tp["notes"] or ""}</div></div>', unsafe_allow_html=True)
                with tc2:
                    if st.button("➕ %20 İlerle", key=f"prog_{tp['id']}", use_container_width=True):
                        new_p = min(100, tp["progress"] + 20)
                        update_study_progress(tp["id"], new_p)
                        st.rerun()
                with tc3:
                    if st.button("🗑", key=f"del_tp_{tp['id']}", help="Sil"):
                        delete_study_topic(tp["id"])
                        st.rerun()

    with st_right:
        st.markdown("### 🗓️ AI Günlük Çalışma & Tekrar Planlayıcı")
        st.markdown('<div class="module-card" style="padding:16px;"><p style="font-size:0.86rem; color:#475569 !important; margin:0;">Bugün ayırabileceğin saati ve öncelikli alanını seç; kayıtlı konularına ve tekrar tarihlerine göre blok program hazırlayayım.</p></div>', unsafe_allow_html=True)
        avail_hours = st.number_input("Bugünkü Müsait Süre (Saat)", min_value=0.5, max_value=14.0, value=3.0, step=0.5)
        focus_choice = st.selectbox("Günün Ana Odağı", [
            "Dengeli (Ders + Python + YDS)",
            "Yöneylem & Mühendislik Dersleri",
            "Python & Veri Analitiği Projesi",
            "YDS / YÖKDİL Kelime & Okuma"
        ])
        if st.button("✨ Bugünün Çalışma Programını Oluştur", type="primary", use_container_width=True):
            with st.spinner("Kişiselleştirilmiş çalışma programın hazırlanıyor..."):
                st.session_state["study_plan_md"] = generate_daily_study_plan(avail_hours, focus_choice)

        if "study_plan_md" in st.session_state:
            st.markdown('<div class="module-card" style="margin-top:14px;">', unsafe_allow_html=True)
            st.markdown(st.session_state["study_plan_md"])
            st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# SEKME 5: RESEARCH ASSISTANT (ARAŞTIRMA ASİSTANI & KAYNAKLI RAPOR)
# ==============================================================================
elif st.session_state.active_tab == "🔬 Research Assistant":
    reports = get_all_research_reports()
    r_left, r_right = st.columns([1.35, 1.0], gap="large")

    with r_left:
        st.markdown("### 🔬 Yeni Araştırma Başlat")
        res_topic = st.text_input("Araştırma Konusu veya Sorusu", placeholder="Örn: Otomotiv üretim hatlarında makine öğrenmesi tabanlı kestirimci bakım yöntemleri")
        res_depth = st.selectbox("Rapor Kapsamı", [
            "Akademik Literatür Özeti & Kaynak Karşılaştırması (TÜBİTAK Formatı)",
            "Endüstriyel Uygulamalar & Yöntem Karşılaştırması",
            "Hızlı Teknik Kavram Analizi"
        ])
        if st.button("🔍 Alt Sorulara Böl & Kaynaklı Rapor Üret", type="primary", use_container_width=True):
            if res_topic.strip():
                with st.spinner("Konu alt sorulara bölünüyor, güncel kaynaklar taranıyor ve rapor sentezleniyor..."):
                    sub_q, rep_md = run_structured_research(res_topic.strip(), res_depth)
                    if rep_md and not rep_md.startswith("⚠️") and not rep_md.startswith("❌"):
                        save_research_report(res_topic.strip(), sub_q, rep_md)
                    st.session_state["latest_research_report"] = rep_md
            else:
                st.warning("Lütfen araştırmak istediğin konuyu yaz.")

        if "latest_research_report" in st.session_state:
            st.markdown('<div class="module-card" style="margin-top:16px;">', unsafe_allow_html=True)
            st.markdown(st.session_state["latest_research_report"])
            st.markdown('</div>', unsafe_allow_html=True)

    with r_right:
        st.markdown(f"### 📑 Kayıtlı Araştırma Raporları ({len(reports)})")
        if not reports:
            st.markdown('<div class="empty-box"><p style="font-weight:700; color:#0284C7 !important; margin:0;">Henüz kayıtlı raporun yok 🔬</p><p style="font-size:0.85rem; color:#64748B !important; margin-top:6px; margin-bottom:0;">Soldan bir araştırma başlattığında raporların otomatik olarak burada arşivlenir.</p></div>', unsafe_allow_html=True)
        else:
            for rep in reports:
                rc1, rc2 = st.columns([4.8, 0.7], vertical_alignment="center")
                with rc1:
                    with st.expander(f"📄 {rep['topic']} ({rep['created_at'][:10]})"):
                        st.markdown(rep["report_md"])
                with rc2:
                    if st.button("🗑", key=f"del_rep_{rep['id']}", help="Raporu sil"):
                        delete_research_report(rep["id"])
                        st.rerun()
# ==============================================================================
# SEKME 4: CAREER MANAGER (TAM İŞLEVSEL)
# ==============================================================================
elif st.session_state.active_tab == "💼 Career Manager":
    apps = get_all_applications()
    c_left, c_right = st.columns([1.25, 1.15], gap="large")

    with c_left:
        st.markdown("### 💼 Staj & İş Başvuru Takibi")
        # Üst İstatistikler
        total_apps = len(apps)
        interview_apps = sum(1 for a in apps if "Mülakat" in a["status"] or "Test" in a["status"])
        offer_apps = sum(1 for a in apps if "Teklif" in a["status"])

        s1, s2, s3 = st.columns(3)
        with s1:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{total_apps}</p><p class="stat-label">Toplam Başvuru</p></div>', unsafe_allow_html=True)
        with s2:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{interview_apps}</p><p class="stat-label">Test / Mülakat</p></div>', unsafe_allow_html=True)
        with s3:
            st.markdown(f'<div class="stat-card"><p class="stat-number">{offer_apps}</p><p class="stat-label">Teklif</p></div>', unsafe_allow_html=True)

        st.markdown("<div style='margin-top: 12px;'></div>", unsafe_allow_html=True)

        # Yeni Başvuru Formu
        with st.form("career_form", clear_on_submit=True):
            fc1, fc2 = st.columns(2)
            with fc1:
                comp_name = st.text_input("Şirket Adı", placeholder="Örn: Toyota, Ford Otosan, P&G...")
            with fc2:
                role_name = st.text_input("Pozisyon / Departman", placeholder="Örn: Veri Analitiği Stajyeri")

            fc3, fc4 = st.columns(2)
            status_options = ["📝 Hazırlanıyor", "📤 Başvuruldu", "🧪 Test / Case", "🎙️ Mülakat", "🎉 Teklif", "❌ Olumsuz"]
            with fc3:
                app_status = st.selectbox("Başvuru Durumu", status_options)
            with fc4:
                app_deadline = st.date_input("Son Başvuru / Takip Tarihi", value=date.today())

            app_notes = st.text_input("Notlar", placeholder="Örn: Workday üzerinden gönderildi, referans eklendi...")
            if st.form_submit_button("➕ Başvuruyu Kaydet", use_container_width=True):
                if comp_name.strip() and role_name.strip():
                    add_application(
                        company=comp_name.strip(),
                        role=role_name.strip(),
                        status=app_status,
                        deadline=app_deadline.strftime("%d.%m.%Y"),
                        notes=app_notes.strip()
                    )
                    st.rerun()
                else:
                    st.warning("Lütfen şirket adı ve pozisyon bilgilerini gir.")

        st.markdown("<div style='margin-top: 14px;'></div>", unsafe_allow_html=True)

        # Başvuru Listesi
        if not apps:
            st.markdown('<div class="empty-box"><p style="font-weight:700; color:#0284C7 !important; margin:0;">Henüz kayıtlı başvurun yok 💼</p><p style="font-size:0.85rem; color:#64748B !important; margin-top:6px; margin-bottom:0;">Yukarıdaki formdan staj başvurularını ekleyip aşamalarını takip edebilirsin.</p></div>', unsafe_allow_html=True)
        else:
            status_options = ["📝 Hazırlanıyor", "📤 Başvuruldu", "🧪 Test / Case", "🎙️ Mülakat", "🎉 Teklif", "❌ Olumsuz"]
            for ap in apps:
                card_c, sel_c, del_c = st.columns([3.2, 1.8, 0.6], vertical_alignment="center")
                with card_c:
                    st.markdown(f'<div class="task-card" style="border-left-color:#0284C7;"><div style="font-weight:800; font-size:0.98rem;">🏢 {ap["company"]} — {ap["role"]}</div><div style="font-size:0.8rem; color:#64748B !important; margin-top:4px;">📅 {ap["deadline"]} &nbsp;•&nbsp; {ap["notes"] or "Not yok"}</div></div>', unsafe_allow_html=True)
                with sel_c:
                    curr_idx = status_options.index(ap["status"]) if ap["status"] in status_options else 0
                    new_st = st.selectbox("Durum", status_options, index=curr_idx, key=f"st_{ap['id']}", label_visibility="collapsed")
                    if new_st != ap["status"]:
                        update_application_status(ap["id"], new_st)
                        st.rerun()
                with del_c:
                    if st.button("🗑", key=f"del_app_{ap['id']}", help="Başvuruyu sil"):
                        delete_application(ap["id"])
                        st.rerun()

    # Sağ Sütun: AI CV & İlan Karşılaştırma
    with c_right:
        st.markdown("### 🎯 AI CV & İlan Karşılaştırma")
        with st.container(border=False):
            st.markdown('<div class="module-card" style="padding:18px;"><p style="font-size:0.88rem; color:#475569 !important; margin:0;">İlan metnini yapıştır; asistan <b>Hafıza Sistemindeki</b> yetkinliklerinle (Python, SQL, Power BI, Yöneylem, TÜBİTAK 2209-A) karşılaştırıp uyum skoru ve mülakat soruları çıkarsın.</p></div>', unsafe_allow_html=True)
            target_comp = st.text_input("Hedef Şirket (Opsiyonel)", placeholder="Örn: Baykar / Ford Otosan")
            job_desc = st.text_area("İlan Metni", height=180, placeholder="İş veya staj ilanının gereksinimlerini buraya yapıştır...")
            if st.button("✨ İlanı Analiz Et & Mülakat Soruları Üret", type="primary", use_container_width=True):
                if job_desc.strip():
                    with st.spinner("Profilinle ilan karşılaştırılıyor..."):
                        st.session_state["career_analysis_result"] = analyze_job_posting(target_comp, job_desc)
                else:
                    st.warning("Lütfen analiz için bir ilan metni yapıştır.")

            if "career_analysis_result" in st.session_state:
                st.markdown('<div class="module-card" style="margin-top:14px;">', unsafe_allow_html=True)
                st.markdown(st.session_state["career_analysis_result"])
                st.markdown('</div>', unsafe_allow_html=True)

# ==============================================================================
# SEKME 6: MEMORY SYSTEM (TAM İŞLEVSEL)
# ==============================================================================
elif st.session_state.active_tab == "🧠 Memory System":
    memories = get_all_memories()
    m_left, m_right = st.columns([1.0, 1.6], gap="large")

    with m_left:
        st.markdown("### ➕ Hafızaya Bilgi Ekle")
        with st.form("memory_form", clear_on_submit=True):
            mem_cat = st.selectbox("Kategori", ["🎓 Akademik", "💻 Teknik Stack", "🎯 Kariyer Hedefi", "🔬 Araştırma", "🇬🇧 Dil Hedefi", "⚙️ Kişisel Tercih"])
            mem_title = st.text_input("Başlık", placeholder="Örn: Çalışma Saati Tercihi")
            mem_content = st.text_area("Detay / Bağlam", height=110, placeholder="Örn: Sabah 09:00-12:00 arası analitik derslere çalışmayı tercih ediyorum.")
            if st.form_submit_button("💾 Hafızaya Kaydet", use_container_width=True):
                if mem_title.strip() and mem_content.strip():
                    add_memory(mem_cat, mem_title.strip(), mem_content.strip())
                    st.rerun()
                else:
                    st.warning("Başlık ve detay alanlarını doldurmalısın.")

    with m_right:
        st.markdown(f"### 🧠 Kayıtlı Hafıza Kartları ({len(memories)})")
        for mem in memories:
            mc1, mc2 = st.columns([5.2, 0.6], vertical_alignment="center")
            with mc1:
                st.markdown(f'<div class="task-card" style="border-left-color:#8B5CF6;"><div style="display:flex; justify-content:space-between; align-items:center;"><span style="font-weight:800; font-size:0.95rem;">{mem["title"]}</span><span class="badge-pill" style="background:#F3E8FF; color:#6D28D9 !important;">{mem["category"]}</span></div><div style="font-size:0.84rem; color:#475569 !important; margin-top:6px; line-height:1.4;">{mem["content"]}</div></div>', unsafe_allow_html=True)
            with mc2:
                if st.button("🗑", key=f"del_mem_{mem['id']}", help="Hafızadan sil"):
                    delete_memory(mem["id"])
                    st.rerun()