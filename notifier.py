"""Bildirim gönderme. WhatsApp (CallMeBot) vb. için sadece send_notification()'ı değiştirmen yeterli."""
import os

import requests

from config import NTFY_MAX_CHARS, NTFY_SERVER


def split_message(text, limit=NTFY_MAX_CHARS):
    """Uzun metni, haber bloklarını (boş satırla ayrılmış) bölmeden parçalara ayırır."""
    chunks, current = [], ""
    for block in text.split("\n\n"):
        candidate = f"{current}\n\n{block}" if current else block
        if len(candidate) <= limit:
            current = candidate
        else:
            if current:
                chunks.append(current)
            while len(block) > limit:  # tek blok bile sığmıyorsa zorla kes
                chunks.append(block[:limit])
                block = block[limit:]
            current = block
    if current:
        chunks.append(current)
    return chunks


def send_notification(title, message):
    """Tek bir bildirim gönderir (ntfy.sh). Değiştirilebilir kısım burası."""
    topic = os.environ["NTFY_TOPIC"]
    r = requests.post(
        f"{NTFY_SERVER}/{topic}",
        data=message.encode("utf-8"),
        headers={"Title": title.encode("utf-8").decode("latin-1", "ignore") or "Haber"},
        timeout=30,
    )
    r.raise_for_status()


def send_long(title, text):
    chunks = split_message(text)
    for i, chunk in enumerate(chunks, 1):
        part = f"{title} ({i}/{len(chunks)})" if len(chunks) > 1 else title
        send_notification(part, chunk)
