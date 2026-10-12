"""Ayarlar: kaynaklar ve sabitler. Gizli bilgiler burada YOK, ortam değişkenlerinden okunur."""

FEEDS = {
    "BleepingComputer": "https://www.bleepingcomputer.com/feed/",
    "The Hacker News": "https://feeds.feedburner.com/TheHackersNews",
    "SecurityWeek": "https://www.securityweek.com/feed/",
    "Dark Reading": "https://www.darkreading.com/rss.xml",
    "CISA Alerts": "https://www.cisa.gov/cybersecurity-advisories/all.xml",
    "Krebs on Security": "https://krebsonsecurity.com/feed/",
    "The Register Security": "https://www.theregister.com/security/headlines.atom",
}

HOURS_BACK = 24
MAX_ITEMS = 10
GEMINI_MODEL = "gemini-3.8-flash"  # güncel Flash modeli
# Ana model yoğunsa (503) veya kalktıysa (404) sırayla bunlar denenir
FALLBACK_MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-flash-lite-latest"]
NTFY_SERVER = "https://ntfy.sh"
NTFY_MAX_CHARS = 3500  # tek mesaj sınırı; aşılırsa parçalara bölünür
DELIVERY_HOUR = 9  # bildirim Türkiye saatiyle bu saatte telefona düşer (ntfy zamanlanmış gönderim)
