"""Ana akış: haberleri çek -> Gemini ile seç/özetle -> bildirim gönder.

Kullanım:  python main.py          (gerçek gönderim)
           python main.py --dry    (bildirim göndermez, ekrana yazar)
"""
import sys
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv

load_dotenv()  # yerelde .env okur; GitHub'da dosya yoktur, Secrets ortam değişkeni olarak gelir

from notifier import send_long  # noqa: E402
from sources import fetch_recent_news  # noqa: E402
from config import DELIVERY_HOUR, MAX_ITEMS  # noqa: E402
from summarizer import GeminiUnavailable, select_and_summarize  # noqa: E402

TR = timezone(timedelta(hours=3))  # Türkiye 2016'dan beri sabit UTC+3 (yaz saati yok)


def delivery_time(now):
    """Bugünkü teslim saati (Unix zaman damgası). Saat geçmişse None -> hemen gönder."""
    target = now.replace(hour=DELIVERY_HOUR, minute=0, second=0, microsecond=0)
    if now >= target - timedelta(minutes=1):  # ntfy en az ~10 sn ileriyi kabul eder
        return None
    return target.timestamp()


def build_message(results):
    return "\n\n".join(f"{i}. {r['title']}\n{r['summary']}\n{r['link']}" for i, r in enumerate(results, 1))


def main():
    dry = "--dry" in sys.argv
    items = fetch_recent_news()
    print(f"Son 24 saatte {len(items)} haber bulundu.")

    now = datetime.now(TR)
    title = f"Siber Güvenlik Özeti {now:%d.%m.%Y}"
    try:
        results = select_and_summarize(items)
        print(f"Gemini {len(results)} önemli haber seçti.")
        text = build_message(results) if results else "Bugün öne çıkan haber yok."
    except GeminiUnavailable as e:
        # Gemini çalışmazsa bile bildirim gitsin: ham başlıklar (İngilizce) + linkler
        print(f"[uyarı] {e} Ham başlık listesi gönderilecek.")
        top = items[:MAX_ITEMS]
        text = "⚠️ Gemini şu an yanıt vermedi, özetsiz başlıklar:\n\n" + "\n\n".join(
            f"{i}. {it['title']}\n{it['link']}" for i, it in enumerate(top, 1)
        )

    at = delivery_time(now)
    when = f"{DELIVERY_HOUR:02d}:00'da teslim edilecek" if at else "hemen gönderilecek (teslim saati geçti)"
    if dry:
        print(f"[dry] Bildirim {when}.")
        print("\n" + title + "\n\n" + text)
    else:
        send_long(title, text, at=at)
        print(f"Bildirim ntfy'ye iletildi, {when}.")


if __name__ == "__main__":
    main()
