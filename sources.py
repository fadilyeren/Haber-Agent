"""RSS kaynaklarından son 24 saatin haberlerini çeker ve tekilleştirir."""
import calendar
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, urlunsplit

import feedparser

from config import FEEDS, HOURS_BACK


def _published(entry):
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    if not t:
        return None
    return datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc)


def _norm_url(url):
    p = urlsplit(url)
    return urlunsplit((p.scheme, p.netloc.lower(), p.path.rstrip("/"), "", ""))


def _norm_title(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def _clean(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def fetch_recent_news():
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_BACK)
    items, seen_urls, seen_titles = [], set(), set()

    for source, url in FEEDS.items():
        try:
            feed = feedparser.parse(url, agent="Mozilla/5.0 HaberBot")
        except Exception as e:
            print(f"[uyarı] {source} okunamadı: {e}")
            continue
        if not feed.entries:
            print(f"[uyarı] {source}: haber alınamadı")
            continue
        for e in feed.entries:
            pub = _published(e)
            link = e.get("link", "")
            title = _clean(e.get("title", ""))
            if not pub or pub < cutoff or not link or not title:
                continue
            nu, nt = _norm_url(link), _norm_title(title)
            if nu in seen_urls or nt in seen_titles:
                continue
            seen_urls.add(nu)
            seen_titles.add(nt)
            items.append({
                "source": source,
                "title": title,
                "link": link,
                "summary": _clean(e.get("summary", ""))[:400],
                "published": pub.isoformat(),
            })

    items.sort(key=lambda x: x["published"], reverse=True)
    return items
