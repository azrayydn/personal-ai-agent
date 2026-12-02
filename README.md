<div align="center">

# 🧠 Personal AI Agent
### Akademik Hayatını, Staj Süreçlerini ve Günlük Planını Tek Yerden Yöneten Kişisel Yapay Zeka İşletim Sistemi

> *"Sadece sorulara cevap veren bir sohbet botu değil; telefonundan attığın mesajla ajandanı güncelleyen, gelen staj maillerini başvuruya dönüştüren ve seni tanıyan otonom bir dijital asistan."*

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web_Arayüzü-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io)
[![Google Gemini](https://img.shields.io/badge/Gemini_2.5_Flash-Yapay_Zeka_Beyni-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev)
[![SQLite](https://img.shields.io/badge/SQLite-Yerel_Veritabanı-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
[![Telegram](https://img.shields.io/badge/Telegram_Bot-Uzaktan_Kontrol-26A5E4?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots)
[![Gmail API](https://img.shields.io/badge/Gmail_API-Mail_Otomasyonu-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](https://developers.google.com/gmail/api)

</div>

---

## 💡 Bu Proje Neden Var?

Ders ve sınav tarihleri bir takvimde, staj başvuruları bir tabloda, önemli duyurular Gmail'de, araştırma notları ise farklı dosyalarda durduğunda süreç yönetimi zorlaşır.

**Personal AI Agent**, bu dağınıklığı ortadan kaldırmak için geliştirildi. Bilgisayarındaki **Web Paneli**, telefonundaki **Telegram Botu** ve **Gmail Gelen Kutun** tek bir yerel veritabanı (`SQLite`) ve **Google Gemini AI** beyni üzerinden birbirine bağlı çalışır.

---

## 🏗️ Nasıl Çalışıyor? (Sistem Mimarisi)

```text
  📱 Telegram (Mobil)           💻 Web Paneli (Streamlit)           📬 Gmail (OAuth 2.0)
          │                                │                                 │
          └────────────────┬───────────────┴─────────────────┬───────────────┘
                           ▼                                 ▼
              ┌─────────────────────────────────────────────────────────┐
              │       🧠 Gemini 2.5 Flash — Merkezi Karar Motoru        │
              │  (Doğal Dili Anlar • JSON Aksiyon Üretir • Hafıza Okur) │
              └────────────────────────────┬────────────────────────────┘
                                           ▼
              ┌─────────────────────────────────────────────────────────┐
              │         🗄️ SQLite Yerel Veritabanı (agent.db)           │
              │    Görevler • Başvurular • Dersler • Raporlar • Hafıza   │
              └─────────────────────────────────────────────────────────┘
Öne Çıkan Özellikler ve 6 Akıllı Modül
📅 30 Günlük Dinamik Ajanda & Akıllı Renk Kodlaması: Başlangıç ve bitiş tarihine göre gün bazlı kalan süreyi dinamik hesaplayan yatay kaydırmalı ajanda (Günlük işler, son 1–2 gün kritik uyarılar ve uzun vadeli planlar).

🤖 AI Orchestrator (Doğal Dil Yönlendirici): Doğal dildeki Türkçe komutları yapılandırılmış JSON aksiyonlarına dönüştürerek görev ekleme, başvuru aşaması güncelleme, çalışma konusu kaydetme ve modüller arası yönlendirme yapar.

📬 Gmail & Telegram Çift Yönlü Entegrasyonu: Önemli staj ve akademik mailleri tek tıkla ajandaya veya başvuru panosuna aktarır; Telegram botu üzerinden mobil komutlarla (@BotFather) uzaktan görev ekleme ve /ozet alma imkânı sunar.

💼 Career Manager & AI İlan Analizi: Başvuru aşamalarını takip eder, iş/staj ilanlarını kayıtlı profil ve teknik yetkinliklerle karşılaştırarak uyum skoru ve mülakat soruları üretir.

📚 Study Manager (Spaced Repetition): Ders, Python ve dil hedeflerini hakimiyet yüzdesine göre aralıklı tekrar takvimine bağlar ve günlük blok çalışma programı oluşturur.

🔬 Research Assistant & 🧠 Memory System: Araştırma konularını alt sorulara bölerek kaynaklı sentez raporları üretir ve kullanıcı bağlamını kalıcı hafıza kartlarında saklar.

🛠️ Teknoloji Yığını
Arayüz: Streamlit (Custom CSS Responsive UI)

Yapay Zeka & Orkestrasyon: Google Gemini API 
(gemini-3.5-flash-lite)

Veritabanı: SQLite3 (Modüler ilişkisel şema)

Entegrasyonlar: Gmail API (OAuth 2.0), Telegram Bot API (pyTelegramBotAPI)

Kurulum ve Çalıştırma
1. Depoyu Klonlayın ve Kütüphaneleri Kurun
Bash
git clone [https://github.com/azrayydn/personal-ai-agent.git](https://github.com/azrayydn/personal-ai-agent.git)
cd personal-ai-agent
pip install -r requirements.txt
2. Ortam Değişkenlerini (.env) Yapılandırın
Proje ana klasöründe .env adında bir dosya oluşturun ve API anahtarlarınızı tanımlayın:

Kod snippet'i
GEMINI_API_KEY=google_gemini_api_anahtarin
TELEGRAM_TOKEN=telegram_botfather_tokenin
(İsteğe bağlı: Gmail entegrasyonu için Google Cloud Console üzerinden aldığınız credentials.json dosyasını ana klasöre yerleştirebilirsiniz.)

3. Uygulamayı ve Telegram Servisini Başlatın
Bash
# 1. Web Arayüzü (Terminal 1)
python -m streamlit run app.py

# 2. Telegram Uzaktan Kontrol Botu (Terminal 2)
python integrations/telegram_bot.py
🔒 Güvenlik ve Veri Gizliliği
Tüm görevler, başvurular, çalışma notları ve hafıza kayıtları yerel agent.db (SQLite) veritabanında tutulur.

API anahtarları (.env), Google OAuth belirteçleri (credentials.json, token.json) ve veritabanı dosyası .gitignore ile sürüm kontrolü dışında bırakılmıştır.

Azra Nur Aydın tarafından Endüstri Mühendisliği, Veri Analitiği ve Yapay Zeka süreçlerini birleştirmek amacıyla geliştirilmiştir.
