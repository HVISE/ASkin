from dataclasses import dataclass

from senses.apps import ACTIVITY_RU


@dataclass
class Event:
    """Повод написать первым."""

    reason: str        # короткий код повода
    description: str   # описание для модели


class InitiativePolicy:
    """Решает, можно ли агенту заговорить первым. Чистая логика, без обращений к системе."""

    def __init__(
        self,
        min_gap: float = 900,         # минимум секунд между самостоятельными сообщениями
        away_after: float = 1200,     # после скольких секунд простоя считаем, что человек ушёл
        long_session: float = 5400,   # после скольких секунд одного занятия напомнить про паузу
        quiet_hours: tuple = (1, 8),  # тихие часы: [с, до)
    ):
        self.min_gap = min_gap
        self.away_after = away_after
        self.long_session = long_session
        self.quiet_hours = quiet_hours

        self.last_spoken = 0.0
        self.last_music = ""
        self._away = False
        self._activity = None
        self._activity_since = 0.0

    def _is_quiet(self, hour: int) -> bool:
        start, end = self.quiet_hours
        return start <= hour < end

    def mark_spoken(self, now: float):
        self.last_spoken = now

    def decide(self, snap, state, now: float):
        """Возвращает Event, если пора заговорить, иначе None."""
        # Следим, как долго длится одно и то же занятие
        if snap.activity != self._activity:
            self._activity = snap.activity
            self._activity_since = now

        # В игре не беспокоим
        if snap.activity == "game":
            return None

        # Ночью не беспокоим
        if self._is_quiet(snap.hour):
            return None

        # Человек ушёл от компьютера: запоминаем и молчим
        if snap.idle_seconds >= self.away_after:
            self._away = True
            return None

        # Не чаще, чем раз в min_gap секунд
        if now - self.last_spoken < self.min_gap:
            return None

        # Вернулся после долгого отсутствия
        if self._away and snap.idle_seconds < 60:
            self._away = False
            return Event("welcome_back", "Пользователь вернулся к компьютеру после долгого отсутствия.")

        # Заметила музыку (только если доверие не слишком низкое и трек новый)
        if (
            snap.activity == "music"
            and snap.detail
            and snap.detail != self.last_music
            and state.values["trust"] >= 0.25
        ):
            self.last_music = snap.detail
            return Event(
                "music",
                f"Пользователь слушает музыку: «{snap.detail}». Тебе любопытно, почему именно это.",
            )

        # Слишком долго одно и то же
        if snap.activity != "unknown" and now - self._activity_since >= self.long_session:
            minutes = int((now - self._activity_since) / 60)
            self._activity_since = now  # чтобы не повторять каждую минуту
            what = ACTIVITY_RU.get(snap.activity, "одно и то же")
            return Event(
                "long_session",
                f"Пользователь уже около {minutes} минут занят одним и тем же ({what}). "
                "Мягко предложи сделать паузу или спроси, как дела.",
            )

        return None