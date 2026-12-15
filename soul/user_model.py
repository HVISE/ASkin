"""Хранение наблюдений о пользователе и профиль взаимодействия."""

import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from datetime import datetime


@dataclass
class UserObservations:
    """Наблюдения о пользователе."""
    mood_history: list[float] = field(default_factory=list)  # последняя оценка настроения
    messages_count: int = 0
    average_message_length: float = 0.0
    topics: list[str] = field(default_factory=list)  # часто упоминаемые темы
    speech_patterns: dict = field(default_factory=dict)  # частота слов/фраз
    preferred_style: str = "neutral"  # neutral/formal/casual
    trust_level: float = 0.3  # доверие к агенту
    user_type: str = "guest"  # guest/regular/frequent
    first_seen: str = ""
    last_seen: str = ""


class UserProfile:
    """Профиль пользователя: что агент знает и помнит."""

    def __init__(self):
        self.observations = UserObservations()
        self.favorites: dict = {}  # любимые темы, жанры музыки, игрушки
        self.preferences: dict = {}  # предпочитаемый стиль общения
        self.memory: list[dict] = []  # ключевые моменты диалогов
        self._path = Path("user_profile.json")
        self.load()

    def update(self, text: str, observed_mood: float):
        """Обновляет профиль на основе нового сообщения."""
        self.observations.messages_count += 1
        self.observations.mood_history.append(observed_mood)

        # обновление средней длины сообщения
        if self.observations.messages_count == 1:
            self.observations.average_message_length = len(text)
        else:
            self.observations.average_message_length = (
                self.observations.average_message_length * 0.9 + len(text) * 0.1
            )

        # определение стиля общения
        if self.observations.messages_count == 1:
            self.observations.preferred_style = "casual" if len(text.split()) < 20 else "formal"
        else:
            # адаптация через 10 сообщений
            if self.observations.messages_count % 10 == 0:
                self._adjust_style(text)

        self.observations.last_seen = datetime.now().isoformat()
        self.save()

    def _adjust_style(self, text: str):
        """Адаптация стиля общения на основе поведения пользователя."""
        t = text.lower()

        # Частые слова/фразы
        for word in ["хорошо", "круто", "класс", "спасибо"]:
            if word in t:
                self.observations.speech_patterns[word] = self.observations.speech_patterns.get(word, 0) + 1

        # Определение типа пользователя
        if self.observations.messages_count >= 20 and self.observations.trust_level > 0.5:
            self.observations.user_type = "regular"
        elif self.observations.messages_count >= 50 and self.observations.trust_level > 0.7:
            self.observations.user_type = "frequent"

        # Адаптация стиля общения агента
        if self.observations.speech_patterns.get("хорошо", 0) > 5:
            self.observations.preferred_style = "casual"

    def add_memory(self, key: str, value: str, context: str = ""):
        """Добавляет важную информацию в долговременную память."""
        self.memory.append({
            "key": key,
            "value": value,
            "context": context,
            "timestamp": datetime.now().isoformat()
        })
        # ограничение памяти последними 20 записями
        if len(self.memory) > 20:
            self.memory = self.memory[-20:]
        self.save()

    def get_trust_level(self) -> float:
        """Возвращает текущий уровень доверия."""
        return self.observations.trust_level

    def adjust_trust(self, delta: float):
        """Корректирует уровень доверия (от -0.1 до 0.1 за один раз)."""
        self.observations.trust_level += delta
        if self.observations.trust_level < 0.0:
            self.observations.trust_level = 0.0
        if self.observations.trust_level > 1.0:
            self.observations.trust_level = 1.0
        self.save()

    def describe(self) -> str:
        """Описание пользователя для промпта."""
        m = self.observations
        base = f"общение: {m.messages_count} сообщений, стиль: {m.preferred_style}"

        if m.trust_level > 0.7:
            base += ", доверяет агенту"
        elif m.trust_level < 0.3:
            base += ", настороженно"

        if m.user_type == "frequent":
            base += ", частый собеседник"
        elif m.user_type == "regular":
            base += ", регулярный пользователь"

        return base

    def save(self, path: str = "user_profile.json"):
        """Сохраняет профиль в JSON."""
        data = {
            "observations": asdict(self.observations),
            "favorites": self.favorites,
            "preferences": self.preferences,
            "memory": self.memory
        }
        self._path = Path(path)
        self._path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load(self, path: str = "user_profile.json"):
        """Загружает профиль из JSON."""
        file = Path(path)
        if not file.exists():
            self.observations.first_seen = datetime.now().isoformat()
            self.save(path)
            return
        try:
            raw = json.loads(file.read_text(encoding="utf-8"))
            self.observations = UserObservations(**raw.get("observations", {}))
            self.favorites = raw.get("favorites", {})
            self.preferences = raw.get("preferences", {})
            self.memory = raw.get("memory", [])
            self._path = file
        except (json.JSONDecodeError, TypeError):
            self.observations.first_seen = datetime.now().isoformat()
            self.save(path)
