# Haber Agent: Günlük Siber Güvenlik Haber Özeti

Her sabah 09:00'da (TR) siber güvenlik ve IT haber kaynaklarını tarayan, önemli olanları bir LLM (Google Gemini) ile seçip Türkçe özetleyen ve WhatsApp'a gönderen küçük bir otomasyon.

## Ne yapıyor?

```text
cron-job.org (09:00 TR)
      │  GitHub API: workflow_dispatch
      ▼
GitHub Actions ──► main.py
                     1. RSS kaynaklarını çek (sources.py)
                     2. Son 24 saat + tekrar eden haberleri ele
                     3. Gemini: en önemli ≤10 haberi seç, 2-3 cümle Türkçe özetle (summarizer.py)
                     4. WhatsApp'a gönder, uzunsa parçalara böl (notifier.py)
```

Kaynaklar: BleepingComputer, The Hacker News, SecurityWeek, Dark Reading, CISA Advisories, Krebs on Security, The Register Security (`config.py`).

## Öne çıkan tasarım kararları

- **Dayanıklılık:** Gemini'nin ücretsiz katmanı sık sık 503 (yoğunluk) ve 429 (kota) hatası veriyor. `summarizer.py` önce birkaç modeli sırayla deniyor, sonra artan bekleme süreleriyle (30, 60, 120 sn) yeni turlar başlatıyor. Hiçbiri cevap vermezse bildirim yine de gidiyor, ama özetsiz ham başlıklarla.
- **Prompt injection'a karşı:** Haber metinleri modele açıkça "veri" olarak veriliyor ve içlerindeki talimatların uygulanmaması isteniyor. Modelin döndürdüğü haber numaraları da gerçek listede var mı diye kontrol ediliyor, yani model uydurma bir haber ya da link ekleyemiyor.
- **Zamanlama:** GitHub Actions'ın kendi `schedule` tetikleyicisi saatlerce gecikebiliyordu (09:00 yerine ~15:00). Bu yüzden tetikleme dışarıdan, cron-job.org ile GitHub API üzerinden yapılıyor.
- **Gizli bilgiler:** API anahtarları ve telefon numarası koda yazılmıyor. Yerelde `.env` dosyasında (git'e girmez), GitHub'da Repository Secrets içinde tutuluyor.

## Çalıştırma

```bash
pip install -r requirements.txt
cp .env.example .env          # değerleri doldur
python main.py --dry          # bildirim göndermeden ekrana yazar
python main.py                # WhatsApp'a gönderir
```

Gerekli ortam değişkenleri: `GEMINI_API_KEY`, `WHATSAPP_PHONE`, `CALLMEBOT_APIKEY`.

## Dosyalar

| Dosya | Görevi |
|---|---|
| `main.py` | Ana akış, `--dry` modu |
| `config.py` | RSS kaynakları, model listesi, sabitler |
| `sources.py` | RSS çekme, 24 saat filtresi, URL/başlık tekilleştirme |
| `summarizer.py` | Gemini çağrısı, modeller arası yedekleme ve tekrar deneme |
| `notifier.py` | WhatsApp gönderimi (CallMeBot), uzun mesajı bölme |
| `.github/workflows/daily.yml` | GitHub Actions iş akışı |
