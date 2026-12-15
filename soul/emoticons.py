"""Парсинг эмодзи и знаков препинания для определения настроения пользователя."""

import re
from dataclasses import dataclass


@dataclass
class EmoticonSignals:
    """Сигналы из эмодзи и знаков препинания."""
    joy: int = 0          # радостные знаки: )) :D 😊
    sadness: int = 0      # грустные знаки: (( :(😢
    intensity: int = 0    # капслок/!!!
    pensiveness: int = 0  # многоточие ...


def parse_emoticons(text: str) -> EmoticonSignals:
    """Парсит текст, возвращает найденные эмоциональные сигналы."""
    signals = EmoticonSignals()
    t = text

    # Радость: )) :D ]] (замена для Unicode)
    joy_patterns = [r'\)\)', r':D', r'\]\]']
    for pattern in joy_patterns:
        signals.joy += len(re.findall(pattern, t))

    # Грусть: (( :( [[ (замена для Unicode)
    sad_patterns = [r'\(\(', r'\[\[']
    for pattern in sad_patterns:
        signals.sadness += len(re.findall(pattern, t))

    # Интенсивность: капслок (2+ слова подряд в верхнем) или !!!
    caps_words = re.findall(r'\b[A-Z]{2,}\b', t, re.IGNORECASE)
    signals.intensity += max(0, len(caps_words) - 1)  # минимум 0
    signals.intensity += len(re.findall(r'!!!', t))

    # Многоточие
    signals.pensiveness += len(re.findall(r'\.{3,}', t))

    return signals


def emoticons_to_deltas(signals: EmoticonSignals) -> dict:
    """Конвертирует сигналы в deltas для EmotionalState.apply()."""
    deltas = {"mood": 0.0, "energy": 0.0, "trust": 0.0, "curiosity": 0.0}

    # Радость
    deltas["mood"] += signals.joy * 0.15
    deltas["energy"] += signals.joy * 0.10

    # Грусть
    deltas["mood"] -= signals.sadness * 0.10
    deltas["trust"] += signals.sadness * 0.03  # открылся — доверие растёт

    # Интенсивность
    deltas["energy"] += signals.intensity * 0.05
    deltas["curiosity"] += signals.intensity * 0.03

    # Многоточие
    deltas["mood"] -= signals.pensiveness * 0.05
    deltas["energy"] -= signals.pensiveness * 0.05

    # Ограничение диапазонов
    for key in deltas:
        if deltas[key] > 0.3:
            deltas[key] = 0.3
        if deltas[key] < -0.3:
            deltas[key] = -0.3

    return deltas


def emoticons_to_user_mood(signals: EmoticonSignals) -> float:
    """Оценивает настроение пользователя от -1 до 1."""
    # Базовая оценка из радости/грусти
    base = signals.joy * 0.3 - signals.sadness * 0.3

    # Интенсивность увеличивает эмоцию
    if signals.joy > signals.sadness:
        base += signals.intensity * 0.1
    elif signals.sadness > signals.joy:
        base -= signals.intensity * 0.1

    # Многоточие = грусть/усталость
    base -= signals.pensiveness * 0.1

    # Ограничение
    if base > 1.0:
        base = 1.0
    if base < -1.0:
        base = -1.0

    return round(base, 2)
