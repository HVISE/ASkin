import json
from pathlib import Path


def clamp(x: float, lo: float, hi: float) -> float:
    """Не даёт числу выйти за границы lo..hi."""
    return max(lo, min(hi, x))


class EmotionalState:
    """Внутреннее состояние агента: четыре числа, которые меняются по ходу разговора."""

    # «Характер по умолчанию»: к этим значениям состояние возвращается само
    BASELINE = {"mood": 0.1, "energy": 0.5, "trust": 0.3, "curiosity": 0.5}

    # Границы каждого параметра
    RANGES = {
        "mood": (-1.0, 1.0),
        "energy": (0.0, 1.0),
        "trust": (0.0, 1.0),
        "curiosity": (0.0, 1.0),
    }

    # Какую долю пути к норме параметр проходит за один ход.
    # Доверие почти не забывается, настроение быстро остывает.
    DECAY = {"mood": 0.15, "energy": 0.10, "trust": 0.01, "curiosity": 0.10}

    def __init__(self):
        # dict(...) делает КОПИЮ, чтобы не портить общий BASELINE
        self.values = dict(self.BASELINE)

    def apply(self, deltas: dict):
        """Сдвигает параметры на указанные величины, не выходя за границы."""
        for name, delta in deltas.items():
            lo, hi = self.RANGES[name]
            self.values[name] = clamp(self.values[name] + delta, lo, hi)

    def decay(self):
        """Один шаг «остывания»: каждый параметр чуть приближается к норме."""
        for name, base in self.BASELINE.items():
            self.values[name] += (base - self.values[name]) * self.DECAY[name]

    def mood_label(self) -> str:
        m = self.values["mood"]
        if m > 0.5:
            return "приподнятое"
        if m > 0.15:
            return "хорошее"
        if m > -0.15:
            return "ровное"
        if m > -0.5:
            return "хмурое"
        return "подавленное"

    def describe(self) -> str:
        v = self.values
        return (
            f"настроение: {self.mood_label()} ({v['mood']:+.2f}), "
            f"энергия: {v['energy']:.2f}, "
            f"доверие: {v['trust']:.2f}, "
            f"любопытство: {v['curiosity']:.2f}"
        )

    def save(self, path: str = "state.json"):
        Path(path).write_text(
            json.dumps(self.values, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def load(self, path: str = "state.json"):
        file = Path(path)
        if not file.exists():
            return
        try:
            saved = json.loads(file.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                for name in self.values:
                    if name in saved:
                        self.values[name] = float(saved[name])
        except (json.JSONDecodeError, ValueError):
            pass  # файл пустой или битый: остаёмся на значениях по умолчанию