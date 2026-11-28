import feedparser
import os
import smtplib
import requests
from newspaper import Article
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time

# --- AYARLARIN ---
# Değerler koda yazılmaz; ortam değişkenlerinden (GitHub Secrets) okunur.
GMAIL_ADRESIM = os.environ["GMAIL_ADRESIM"]
GMAIL_SIFREM = os.environ["GMAIL_SIFREM"] # Uygulama şifren
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

def akilli_ozet(link, baslik):
    try:
        # Haberi internetten çek
        makale = Article(link)
        makale.download()
        makale.parse()
        metin = makale.text.strip()

        # Metin yoksa sadece başlığa göre özet yap
        girdi = metin[:3000] if len(metin) > 100 else f"Haber Başlığı: {baslik}"
        komut = f"Bu haberi teknolojiyle ilgisi olmayan birine samimi bir dille, maksimum 3 cümleyle Türkçe özetle:\n\n{girdi}"

        # --- YENİ SİSTEM: DOĞRUDAN GOOGLE SUNUCUSUNA BAĞLANTI ---
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
        headers = {'Content-Type': 'application/json', 'x-goog-api-key': GEMINI_API_KEY}
        data = {"contents": [{"parts": [{"text": komut}]}]}

        # Google yoğunken (503) veya istek sınırı aşılınca (429) bekleyip tekrar dene
        for deneme in range(1, 5):
            cevap = requests.post(url, headers=headers, json=data, timeout=60)
            if cevap.status_code not in (429, 500, 502, 503, 504) or deneme == 4:
                break
            print(f"Gemini {cevap.status_code} döndü, tekrar denenecek ({deneme}/3)")
            time.sleep(20 * deneme)
        sonuc = cevap.json()

        # Google'dan gelen cevabı ayıkla
        if "candidates" in sonuc:
            return sonuc["candidates"][0]["content"]["parts"][0]["text"].strip()
        else:
            # Eğer Google API hata verirse tam sebebini yazdır
            print(f"Gemini API hatası, durum kodu: {cevap.status_code}")
            hata_mesaji = sonuc.get('error', {}).get('message', 'Bilinmeyen API Hatası')
            return f"Google API Hatası: {hata_mesaji}"

    except Exception as e:
        return f"Sistem hatası: {e}"

# --- SİSTEMİ ÇALIŞTIR ---
haber_kaynagi = "https://techcrunch.com/category/artificial-intelligence/feed/"
print("🚀 Ajan Doğrudan Bağlantı ile operasyona başlıyor...")

akis = feedparser.parse(haber_kaynagi)
ebulten = "🤖 Teknoloji Ajanından Günün Özeti (Yeni Sistem!):\n\n"

for i, haber in enumerate(akis.entries[:3], start=1):
    print(f"[{i}/3] Yapay zeka okuyor ve özetliyor...")
    ozet = akilli_ozet(haber.link, haber.title)

    ebulten += f"{i}. {haber.title}\n"
    ebulten += f"💡 ÖZET: {ozet}\n"
    ebulten += f"🔗 LİNK: {haber.link}\n"
    ebulten += "-"*30 + "\n\n"
    time.sleep(2) # Sunucuyu yormayalım

# --- MAİL GÖNDER ---
try:
    mesaj = MIMEMultipart()
    mesaj['From'] = GMAIL_ADRESIM
    mesaj['To'] = GMAIL_ADRESIM
    mesaj['Subject'] = "🚀 Ajanın Akıllı Teknoloji Özeti Hazır!"
    mesaj.attach(MIMEText(ebulten, 'plain', 'utf-8'))

    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(GMAIL_ADRESIM, GMAIL_SIFREM)
    server.send_message(mesaj)
    server.quit()
    print("✅ BAŞARILI! Akıllı özetler mailine uçtu.")
except Exception as e:
    print(f"❌ Mail hatası: {type(e).__name__}")  # Loglar herkese açık: ayrıntı yazdırma