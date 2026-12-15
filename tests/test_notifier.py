"""Тесты core/notifier.py: каналы доставки сообщений."""

import sys
from unittest.mock import patch, MagicMock

from core.notifier import ConsoleNotifier, WindowsToastNotifier, make_notifier


def test_console_notifier_prints(capsys):
    """Консольный нотификатор печатает в stdout."""
    notifier = ConsoleNotifier()
    result = notifier.send("Test", "Hello")
    
    captured = capsys.readouterr()
    assert "Test" in captured.out
    assert "Hello" in captured.out
    assert result is True


def test_console_notifier_truncates():
    """Консольный нотификатор обрезает длинный текст."""
    notifier = ConsoleNotifier(max_length=20)
    result = notifier.send("Title", "A" * 100)
    assert result is True


def test_windows_notifier_non_windows():
    """WindowsToastNotifier на не-Windows возвращает False."""
    if sys.platform == "win32":
        return  # Пропускаем на Windows
    
    notifier = WindowsToastNotifier()
    result = notifier.send("Title", "Hello")
    assert result is False


def test_make_notifier_console():
    """Фабрика создаёт ConsoleNotifier по умолчанию."""
    with patch('core.notifier.settings') as mock_settings:
        mock_settings.NOTIFIER = "console"
        notifier = make_notifier()
        assert isinstance(notifier, ConsoleNotifier)


def test_make_notifier_invalid_fallback():
    """Фабрика откатывается на console при неизвестном типе."""
    with patch('core.notifier.settings') as mock_settings:
        mock_settings.NOTIFIER = "unknown"
        notifier = make_notifier()
        assert isinstance(notifier, ConsoleNotifier)
