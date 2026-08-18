"""Send messages via Telegram Desktop using the tg:// URL protocol."""
# Отправка сообщений в Telegram через deep link
import subprocess
import time
from urllib.parse import quote

import keyboard


def send_telegram(recipient: str, message: str, lang: str = "en") -> str:
    """Open a Telegram chat with the given @username, pre-fill the message,
    then press Enter to send. Requires Telegram Desktop installed and signed in.

    `recipient` is a Telegram @username (leading @ is stripped)."""
    username = recipient.lstrip("@").strip()
    # tg://resolve opens the chat with @username; text= pre-fills the composer
    url = f"tg://resolve?domain={username}&text={quote(message)}"
    subprocess.Popen(f'start "" "{url}"', shell=True)

    # Give Telegram time to bring the chat into focus, then hit Enter to send
    time.sleep(2.5)
    keyboard.press_and_release("enter")

    if lang == "ru":
        return f"Отправлено {recipient}: {message}"
    return f"Sent to {recipient}: {message}"


def open_telegram_chat(recipient: str, lang: str = "en") -> str:
    """Open a Telegram chat with @recipient without sending anything.
    Useful for browsing or when you want to type the message yourself."""
    username = recipient.lstrip("@").strip()
    url = f"tg://resolve?domain={username}"
    subprocess.Popen(f'start "" "{url}"', shell=True)
    if lang == "ru":
        return f"Открываю чат с {recipient}"
    return f"Opening chat with {recipient}"
