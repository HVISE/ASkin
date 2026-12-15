from dataclasses import dataclass


@dataclass
class Snapshot:
    """Один «снимок» того, что агент сейчас ощущает."""

    activity: str = "unknown"    # game / music / coding / browser / other / unknown
    detail: str = ""             # только для музыки: «исполнитель - трек»
    idle_seconds: float = 0.0    # сколько секунд нет ввода с клавиатуры и мыши
    hour: int = 12               # час суток, 0..23

    def describe(self) -> str:
        parts = [f"занятие: {self.activity}"]
        if self.detail:
            parts.append(f"трек: {self.detail}")
        parts.append(f"простой: {int(self.idle_seconds)} сек")
        parts.append(f"час: {self.hour}")
        return ", ".join(parts)