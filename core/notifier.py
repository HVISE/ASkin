"""Канал доставки сообщений агента: консоль и Windows Toast.

Выбор через NOTIFIER=console|toast в .env.
При ошибке откат на консоль.
"""

import sys
from abc import ABC, abstractmethod
from pathlib import Path

from config.settings import settings


class Notifier(ABC):
    """Абстрактный класс для каналов доставки."""

    @abstractmethod
    def send(self, title: str, text: str) -> bool:
        """Отправить уведомление. Возвращает True при успехе."""
        pass


class ConsoleNotifier(Notifier):
    """Консольный вывод — базовый вариант."""

    def __init__(self, max_length: int = 200):
        self.max_length = max_length

    def send(self, title: str, text: str) -> bool:
        """Печатает в консоль с обрезкой."""
        if len(text) > self.max_length:
            text = text[:self.max_length - 3] + "..."
        print(f"[{title}] {text}")
        return True


class WindowsToastNotifier(Notifier):
    """Windows Toast уведомление через PowerShell WinRT.

    Пытается использовать ctypes/winrt, при ошибке возвращает False.
    Обрезает длинный текст.
    На не-Windows тоже возвращает False.
    """

    def __init__(self, max_length: int = 200):
        self.max_length = max_length
        self._available = self._check_available()

    def _check_available(self) -> bool:
        """Проверяет, доступен ли Windows Toast."""
        if sys.platform != "win32":
            return False
        try:
            # Проверка через PowerShell
            import subprocess
            result = subprocess.run(
                ["powershell", "-Command", "Get-Command Start-ToastNotification"],
                capture_output=True,
                timeout=2
            )
            return result.returncode == 0
        except Exception:
            return False

    def send(self, title: str, text: str) -> bool:
        """Отправляет Toast через PowerShell."""
        if not self._available:
            return False

        if len(text) > self.max_length:
            text = text[:self.max_length - 3] + "..."

        # PowerShell скрипт для Toast
        script = f"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions]::AsAsyncAction(([Windows.Data.Xml.Dom.XmlDocument].GetMethod('LoadXml')))).GetAwaiter()
[Windows.Data.Xml.Dom.XmlDocument]::LoadXml(@'
<toast>
    <visual>
        <binding template="ToastText02">
            <text id="1">{title}</text>
            <text id="2">{text}</text>
        </binding>
    </visual>
</toast>
'@) | ForEach-Object {{
    $toast = New-Object Windows.UI.Notifications.ToastNotification $_
    [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("AIsoul").Show($toast)
}}
"""

        try:
            import subprocess
            result = subprocess.run(
                ["powershell", "-Command", script],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False


def make_notifier() -> Notifier:
    """Фабрика: создаёт notifier по настройке NOTIFIER."""
    notifier_type = getattr(settings, "NOTIFIER", "console")

    if notifier_type == "toast":
        # Пытаемся создать ToastNotifier
        toast = WindowsToastNotifier()
        if toast._available:
            return toast
        # Откат на консоль если Toast не работает
        return ConsoleNotifier()

    return ConsoleNotifier()
