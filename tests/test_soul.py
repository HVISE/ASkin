from core.agent import ASkinAgent
from llm.mock import MockLLM
from memory.store import Memory
from soul.appraisal import appraise
from soul.state import EmotionalState


def test_state_stays_within_bounds():
    s = EmotionalState()
    s.apply({"mood": 5.0})
    assert s.values["mood"] == 1.0


def test_decay_moves_toward_baseline():
    s = EmotionalState()
    s.apply({"mood": 0.8})
    before = s.values["mood"]
    s.decay()
    assert s.values["mood"] < before


def test_insult_lowers_mood_and_trust():
    deltas, user_mood = appraise("ты тупой")
    assert deltas["mood"] < 0
    assert deltas["trust"] < 0
    assert user_mood < 0


def test_set_system_replaces_first_message():
    m = Memory()
    m.add("system", "old")
    m.add("user", "hi")
    m.set_system("new")
    assert m.get_all()[0]["content"] == "new"
    assert len(m.get_all()) == 2


def test_agent_reacts_to_user(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # файлы памяти создадутся во временной папке
    agent = ASkinAgent(brain=MockLLM())
    before = agent.state.values["mood"]
    agent.respond("спасибо, это круто")
    assert agent.state.values["mood"] > before