"""Web actions: search, open URLs. Uses the default browser."""
# Веб-действия: поиск и URL
import webbrowser
from urllib.parse import quote_plus


def youtube_search(query: str, lang: str = "en") -> str:
    # Собираем URL поиска и открываем в браузере
    url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
    webbrowser.open(url)
    if lang == "ru":
        return f"Ищу на YouTube: {query}"
    return f"Searching YouTube for {query}"


def google_search(query: str, lang: str = "en") -> str:
    # Поиск в Google
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    if lang == "ru":
        return f"Ищу в Google: {query}"
    return f"Searching Google for {query}"


def open_url(url: str, lang: str = "en") -> str:
    # Добавляем протокол если отсутствует
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    webbrowser.open(url)
    if lang == "ru":
        return f"Открываю {url}"
    return f"Opening {url}"
