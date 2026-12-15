"""Тесты soul/emoticons.py: парсинг эмодзи и знаков."""

from soul.emoticons import parse_emoticons, emoticons_to_deltas, emoticons_to_user_mood, EmoticonSignals


def test_parse_joy_parentheses():
    """Парсинг радостных скобок: ))"""
    signals = parse_emoticons("Kruuto)) Polfza)))")
    assert signals.joy == 2
    assert signals.sadness == 0


def test_parse_joy_emoji():
    """Парсинг радостных эмодзи: ]] (замена для Unicode)"""
    signals = parse_emoticons("Klass! ]] Prosto supfer")
    assert signals.joy == 1
    assert signals.sadness == 0


def test_parse_sadness_parentheses():
    """Парсинг грустных скобок: (( """
    signals = parse_emoticons("Vsyo ploho (((")
    assert signals.sadness == 1


def test_parse_sadness_emoji():
    """Парсинг грустных эмодзи: [[ """
    signals = parse_emoticons("Grustno:[[ ")
    assert signals.sadness == 1


def test_parse_intensity_capslock():
    """Парсинг капслока: 2+ слова в верхнем."""
    signals = parse_emoticons("CHORT POMER")
    assert signals.intensity == 1


def test_parse_intensity_ellipsis():
    """Парсинг многоточия: ..."""
    signals = parse_emoticons("Ustal... ne znayu chto i skazat...")
    assert signals.pensiveness >= 2


def test_emoticons_to_deltas_joy():
    """Эмодзи радости дают позитивные deltas."""
    signals = EmoticonSignals(joy=2, sadness=0)
    deltas = emoticons_to_deltas(signals)
    assert deltas["mood"] > 0.1
    assert deltas["energy"] > 0


def test_emoticons_to_deltas_sadness():
    """Эмодзи грусти дают негативные deltas."""
    signals = EmoticonSignals(joy=0, sadness=2)
    deltas = emoticons_to_deltas(signals)
    assert deltas["mood"] < -0.05


def test_emoticons_to_user_mood_positive():
    """Много радости → положительное настроение."""
    signals = EmoticonSignals(joy=3, sadness=0)
    mood = emoticons_to_user_mood(signals)
    assert mood > 0.3


def test_emoticons_to_user_mood_negative():
    """Много грусти → отрицательное настроение."""
    signals = EmoticonSignals(joy=0, sadness=3)
    mood = emoticons_to_user_mood(signals)
    assert mood < -0.2


def test_combined_signals():
    """Комбинация сигналов."""
    signals = parse_emoticons("Kruuto)) Pravda?((")
    assert signals.joy >= 1
    assert signals.sadness >= 1
