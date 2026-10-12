"""Bildirim gönderme (WhatsApp, CallMeBot). Başka servise geçmek için sadece send_notification()'ı değiştir."""
import os

import requests

from config import CALLMEBOT_URL, MSG_MAX_CHARS


def split_message(text, limit=MSG_MAX_CHARS):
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
    """Tek bir WhatsApp mesajı gönderir. Başlık kalın (*...*) yazılır."""
    r = requests.get(
        CALLMEBOT_URL,
        params={
            "phone": os.environ["WHATSAPP_PHONE"],
            "apikey": os.environ["CALLMEBOT_APIKEY"],
            "text": f"*{title}*\n\n{message}",
        },
        timeout=60,
    )
    r.raise_for_status()
    # CallMeBot hata durumunda da 200 döner (ör. yanlış apikey); başarıda yanıtta "queued" yazar
    if "queued" not in r.text.lower():
        raise RuntimeError("CallMeBot mesajı kabul etmedi (apikey/telefon numarasını kontrol et).")


def send_long(title, text):
    chunks = split_message(text)
    for i, chunk in enumerate(chunks, 1):
        part = f"{title} ({i}/{len(chunks)})" if len(chunks) > 1 else title
        send_notification(part, chunk)
