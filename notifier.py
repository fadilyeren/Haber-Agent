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


def send_notification(title, message, at=None):
    """Tek bir bildirim gönderir (ntfy.sh). Değiştirilebilir kısım burası.

    at: Unix zaman damgası verilirse ntfy mesajı sunucuda bekletir ve o anda teslim eder.
    """
    topic = os.environ["NTFY_TOPIC"]
    headers = {"Title": title.encode("utf-8").decode("latin-1", "ignore") or "Haber"}
    if at is not None:
        headers["At"] = str(int(at))
    r = requests.post(f"{NTFY_SERVER}/{topic}", data=message.encode("utf-8"), headers=headers, timeout=30)
    r.raise_for_status()


def send_long(title, text, at=None):
    chunks = split_message(text)
    for i, chunk in enumerate(chunks, 1):
        part = f"{title} ({i}/{len(chunks)})" if len(chunks) > 1 else title
        # parçalar sırayla düşsün diye her birine 1 sn ekle
        send_notification(part, chunk, at=None if at is None else at + i - 1)
