"""Превращает «имя процесса + заголовок окна» в простую категорию занятия.

Список можно дополнять: добавь строку в PROCESS_CATEGORIES.
Сырые заголовки окон наружу не уходят: только категория, а для музыки ещё «исполнитель - трек».
"""

PROCESS_CATEGORIES = {
    "valorant-win64-shipping.exe": "game",
    "valorant.exe": "game",
    "spotify.exe": "music",
    "pycharm64.exe": "coding",
    "code.exe": "coding",
    "chrome.exe": "browser",
    "msedge.exe": "browser",
    "firefox.exe": "browser",
}

ACTIVITY_RU = {
    "game": "игра",
    "music": "музыка",
    "coding": "работа в среде разработки",
    "browser": "браузер",
    "other": "одно и то же приложение",
}


def classify(process: str, title: str) -> tuple[str, str]:
    """Возвращает (категория, подробность). Подробность есть только у музыки."""
    process = (process or "").lower()
    title = title or ""

    if "valorant" in process or "valorant" in title.lower():
        return "game", ""

    if not process:
        return "unknown", ""

    category = PROCESS_CATEGORIES.get(process, "other")
    detail = ""
    if category == "music":
        t = title.strip()
        # Spotify во время воспроизведения показывает «Исполнитель - Трек»
        if " - " in t and not t.lower().startswith("spotify"):
            detail = t
    return category, detail