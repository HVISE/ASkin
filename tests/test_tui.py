"""Тесты core/tui.py: интерфейс AIsoul."""

from unittest.mock import Mock
from textual.app import App
from textual.widgets import Input

from core.tui import ASkinTUI, Neurovisor, CyberLog, Input_line, Status_bar
from core.profile import CharacterProfile
from core.agent import ASkinAgent
from llm.mock import MockLLM
from soul.state import EmotionalState


def test_cyber_portrait_initial_state():
 """Проверка начального состояния нейро-визора."""
 profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
 app = Mock()
 portrait = Neurovisor(profile, app)

 assert portrait._current_emotion == "idle"
 assert portrait._blink_timer == 0
 assert portrait._blink_state == 0


def test_cyber_portrait_update_mood():
 """Обновление нейро-визора по настроению."""
 profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
 app = Mock()
 portrait = Neurovisor(profile, app)

 portrait.update_emotion("приподнятое")
 assert portrait._current_emotion == "joy"

 portrait.update_emotion("подавленное")
 assert portrait._current_emotion == "sadness"

 portrait.update_emotion("хорошее")
 assert portrait._current_emotion == "idle"


def test_cyber_portrait_glitch():
 """Глитч-эффект нейро-визора."""
 profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
 app = Mock()
 portrait = Neurovisor(profile, app)

 portrait.trigger_glitch()
 assert portrait._glitch_timer > 0


def test_cyber_log_markup():
    """Проверка что RichLog включает markup."""
    log = CyberLog()
    assert log.markup is True


def test_input_line_container():
    """Проверка контейнера для поля ввода."""
    input_widget = Input()
    container = Input_line(input_widget)
    assert container.id == "input-line"


def test_tui_app_creation():
    """Создание TUI приложения."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    assert app.agent == agent
    assert app.profile == profile
    assert app._input is None
    assert app._paused is False


def test_tui_compose_yields_three_widgets():
    """compose() должен создать 3 виджета: top-container, status, input-line."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    result = list(app.compose())
    assert len(result) == 3
    assert result[0].id == "top-container"
    assert isinstance(result[1], Status_bar)
    assert result[2].id == "input-line"


def test_tui_start_heartbeat():
    """Запуск фонового пульса."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    app.start_heartbeat()
    
    assert app._heartbeat is not None
    assert app._heartbeat.interval == 15


def test_tui_on_input_submit_exit_command():
    """Выход через команду /exit."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    
    assert app._process_exit_command("exit") is True
    assert app._process_exit_command("quit") is True
    assert app._process_exit_command("выход") is True
    assert app._process_exit_command("/state") is False


def test_tui_update_status():
    """Обновление статус-бара."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=2)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    app._status = Mock()
    
    app.update_status()
    
    app._status.update.assert_called_once()


def test_tui_update_portrait():
 """Обновление нейро-визора по настроению."""
 profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
 agent = ASkinAgent(brain=MockLLM(), profile=profile)

 app = ASkinTUI(agent, profile)
 app._neurovisor = Mock()

 app.update_portrait()

 app._neurovisor.update_emotion.assert_called_once()


def test_tui_process_exit_command():
    """Проверка обработки команды выхода."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    app = ASkinTUI(agent, profile)
    
    assert app._process_exit_command("exit") is True
    assert app._process_exit_command("quit") is True
    assert app._process_exit_command("выход") is True
    assert app._process_exit_command("/state") is False
    assert app._process_exit_command("привет") is False


def test_tui_headless_on_mount_with_pilot():
    """Headless-тест с pilot: проверка отсутствия NoMatches и RuntimeError."""
    profile = CharacterProfile(name="Luxi", gender="female", pronouns={"subject": "она", "object": "её"}, access_level=0)
    agent = ASkinAgent(brain=MockLLM(), profile=profile)
    
    app = ASkinTUI(agent, profile)
    
    async def run_test():
        async with app.run_test() as pilot:
            assert app._input is not None
            assert app._status is not None
            assert app._input_container is not None
            
            # Проверка что отправка сообщения не вызывает RuntimeError
            # (должна успешно обработаться в отдельном потоке)
            app._process_user_message("тест")
    
    import asyncio
    asyncio.run(run_test())
