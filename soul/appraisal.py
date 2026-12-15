"""Восприятие: как сообщение пользователя влияет на состояние агента.

Сначала парсим эмодзи/знаки, потом keywords. Результаты объединяем.
"""

from .emoticons import parse_emoticons, emoticons_to_deltas, emoticons_to_user_mood

POSITIVE = ("спасибо", "круто", "отлично", "класс", "здорово", "люблю")
NEGATIVE = ("грустно", "плохо", "устал", "тяжело", "бесит", "страшно")
INSULTS = ("тупой", "тупая", "идиот", "заткнись", "бесполезн")


def appraise(text: str) -> tuple[dict, float]:
    """Возвращает пару: (изменения состояния агента, настроение пользователя от -1 до 1)."""
    t = text.lower()
    deltas = {"mood": 0.0, "energy": 0.0, "trust": 0.0, "curiosity": 0.0}
    user_mood = 0.0

    # 1. Парсим эмодзи/знаки
    signals = parse_emoticons(text)
    emoji_deltas = emoticons_to_deltas(signals)
    user_mood = emoticons_to_user_mood(signals)

    # Слияние deltas: эмодзи имеют приоритет
    for key in deltas:
        deltas[key] += emoji_deltas[key]

    # 2. Keywords (если эмодзи не дал явного сигнала)
    has_emotion = signals.joy > 0 or signals.sadness > 0 or signals.intensity > 0

    if not has_emotion:
        if any(word in t for word in POSITIVE):
            user_mood = max(user_mood, 0.6)
            deltas["mood"] += 0.20
            deltas["trust"] += 0.03

        if any(word in t for word in NEGATIVE):
            user_mood = min(user_mood, -0.6)
            deltas["mood"] -= 0.05
            deltas["trust"] += 0.04
            deltas["curiosity"] += 0.10

        if any(word in t for word in INSULTS):
            user_mood = -0.8
            deltas["mood"] -= 0.30
            deltas["trust"] -= 0.10

    if "?" in t:
        deltas["curiosity"] += 0.10

    if len(t) > 150:
        deltas["trust"] += 0.02
        deltas["energy"] += 0.05

    # Ограничение диапазонов
    for key in deltas:
        if deltas[key] > 0.3:
            deltas[key] = 0.3
        if deltas[key] < -0.3:
            deltas[key] = -0.3

    if user_mood > 1.0:
        user_mood = 1.0
    if user_mood < -1.0:
        user_mood = -1.0

    return deltas, user_mood