"""Нейро-визор Энграммы: 3-фазное моргание, эмоции, глитч."""

import threading
import time
from pathlib import Path
from textual.app import App
from textual.widgets import Static
from textual.reactive import reactive


class Neurovisor(Static):
    """Нейро-визор Энграммы с живыми анимациями глаз."""

    # Эмоции глаз
    EYES = {
        "idle": " [ ◈   ◈ ] ",
        "joy": " [ ◠   ◠ ] ",
        "joy_strong": " [ ★   ★ ] ",
        "sadness": " [ ◡   ◡ ] ",
        "surprise": " [ ○   ○ ] ",
        "sarcasm": " [ ⌐   ¬ ] ",
        "thinking": " [ ◉   ◉ ] ",
        "glitch": " [ ▓   ░ ] ",
    }

    def __init__(self, profile, app: App):
        super().__init__()
        self.profile = profile
        self.app = app
        self._current_emotion = "idle"
        self._blink_state = 0
        self._blink_timer = 0
        self._glitch_timer = 0
        self._thinking = False
        self._thinking_offset = 0

    def on_mount(self) -> None:
        """Запуск анимаций при монтировании."""
        self.set_interval(0.1, self._animate_blink)
        self.set_interval(0.05, self._animate_thinking)

    def _animate_blink(self) -> None:
        """3-фазное моргание: IDLE -> DOWN (80мс) -> CLOSED (100мс) -> IDLE."""
        if self._current_emotion == "idle" and not self._glitch_timer:
            self._blink_timer += 1
            if self._blink_timer >= 40:  # каждые ~4 секунды
                self._blink_state = 1  # DOWN
                self._blink_timer = 0
                self._blink_duration = 8
        elif self._blink_state == 1:
            self._blink_timer += 1
            if self._blink_timer >= self._blink_duration:
                self._blink_state = 2  # CLOSED
                self._blink_timer = 0
                self._blink_duration = 10
        elif self._blink_state == 2:
            self._blink_timer += 1
            if self._blink_timer >= self._blink_duration:
                self._blink_state = 0  # IDLE
                self._blink_timer = 0

    def _animate_thinking(self) -> None:
        """Сканирование при THINKING (вправо-влево)."""
        if self._thinking:
            self._thinking_offset = (self._thinking_offset + 1) % 4

    def trigger_glitch(self) -> None:
        """Запуск глитч-эффекта."""
        self._glitch_timer = 15  # ~1.5 секунды
        self._glitch_state = 0

    def update_emotion(self, mood_label: str, intensity: int = 0) -> None:
        """Обновляет эмоцию глаз на основе настроения."""
        if self._glitch_timer > 0:
            return  # Не менять во время глитча

        if mood_label == "подавленное":
            self._current_emotion = "sadness"
        elif mood_label == "приподнятое":
            self._current_emotion = "joy" if intensity < 3 else "joy_strong"
        elif intensity > 2:
            self._current_emotion = "surprise"
        else:
            self._current_emotion = "idle"

    def set_thinking(self, value: bool) -> None:
        """Установка режима мышления (пока LLM генерирует)."""
        self._thinking = value

    def render(self) -> str:
        """Рендер визуала нейро-визора."""
        lines = []

        # Глаза
        if self._glitch_timer > 0:
            if self._glitch_state % 2 == 0:
                eyes = self.EYES["glitch"]
            else:
                eyes = " [ ░   ▓ ] "
            self._glitch_timer -= 1
            self._glitch_state += 1
        elif self._thinking:
            eyes = " [ ◉   ◉ ] "
        else:
            eyes = self.EYES[self._current_emotion]
            if self._blink_state == 1:
                eyes = " [ ▾   ▾ ] "
            elif self._blink_state == 2:
                eyes = " [ ─   ─ ] "

        lines.append("  " + eyes)
        lines.append("  " + self.profile.name.upper() + "  ")

        # Индикаторы в покое
        if not self._thinking and self._glitch_timer == 0:
            lines.append("")
            lines.append("  ┌──┬──┬──┐")
            lines.append("  │M │E │T │")
            lines.append("  └──┴──┴──┘")

        return "\n".join(lines)


class MatrixEffect(Static):
    """Красная матрица hex-кодов во время мышления."""

    HEX_CHARS = "0123456789ABCDEF"

    def __init__(self):
        super().__init__()
        self._lines = []
        self._matrix_timer = 0
        self._update_matrix()

    def _update_matrix(self) -> None:
        """Обновление матрицы hex-кодов."""
        import random
        self._lines = []
        for i in range(5):
            line = "  " + "  ".join(random.choice(self.HEX_CHARS) + random.choice(self.HEX_CHARS) for _ in range(5))
            # Подсветка случайного байта
            pos = random.randint(0, 4)
            parts = line.split("  ")
            parts[pos] = f"[#ff0000]{parts[pos]}[/#ff0000]"
            self._lines.append("  ".join(parts))

    def on_mount(self) -> None:
        """Запуск анимации матрицы."""
        self.set_interval(0.2, self._update_matrix)

    def render(self) -> str:
        """Рендер матрицы."""
        if not self._lines:
            self._update_matrix()
        return "\n".join(self._lines)


class ProgressBar(Static):
    """Красная бегущая строка загрузки."""

    def __init__(self):
        super().__init__()
        self._progress = 0
        self._direction = 1

    def on_mount(self) -> None:
        """Запуск анимации прогресс-бара."""
        self.set_interval(0.1, self._animate)

    def _animate(self) -> None:
        """Анимация движения."""
        self._progress += self._direction * 5
        if self._progress >= 100:
            self._progress = 100
            self._direction = -1
        elif self._progress <= 0:
            self._progress = 0
            self._direction = 1

    def render(self) -> str:
        """Рендер прогресс-бара."""
        filled = int(self._progress / 10)
        empty = 10 - filled
        bar = "█" * filled + "░" * empty
        return f"  SEQUENCE UPLOAD: [{bar}] // DECRYPTING..."
