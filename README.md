# Haber Ajanı

TechCrunch yapay zeka akışındaki son 3 haberi Gemini ile Türkçe özetleyip e-posta olarak gönderen kişisel asistan. GitHub Actions üzerinde çalışır.

Bu repo projenin kod kopyasıdır: anahtar içermez ve zamanlanmış çalışma kapalıdır.

## Kurulum

1. Repoyu fork'la ya da kopyala.
2. **Settings → Secrets and variables → Actions** altında şu secret'ları ekle:

| Secret | Değer |
|---|---|
| `GMAIL_ADRESIM` | Özetin gönderileceği Gmail adresi |
| `GMAIL_SIFREM` | Gmail uygulama şifresi (normal hesap şifresi değil) |
| `GEMINI_API_KEY` | Google AI Studio API anahtarı |

3. **Actions** sekmesinden iş akışını **Run workflow** ile dene.

Her gün otomatik çalışsın istersen `.github/workflows/main.yml` içinde `on:` altına şunu ekle (15:00 UTC = Türkiye saatiyle 18:00):

```yaml
  schedule:
    - cron: '0 15 * * *'
```

Yerelde çalıştırmak için aynı adlarla ortam değişkeni tanımlayıp:

```bash
pip install -r requirements.txt
python main.py
```

## Güvenlik

Anahtarlar ve şifreler kodda tutulmaz. Bunları hiçbir dosyaya yazıp commit etme.
