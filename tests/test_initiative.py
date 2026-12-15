from core.agent import ASkinAgent
from core.heartbeat import Heartbeat
from llm.mock import MockLLM
from senses.apps import classify
from senses.snapshot import Snapshot
from soul.initiative import Event, InitiativePolicy
from soul.state import EmotionalState

NOW = 1_000_000.0  # условное «сейчас» в секундах


def snap(**kwargs):
    base = dict(activity="coding", detail="", idle_seconds=0.0, hour=15)
    base.update(kwargs)
    return Snapshot(**base)


def test_classify_valorant_is_game():
    assert classify("", "VALORANT")[0] == "game"


def test_classify_spotify_track():
    activity, detail = classify("spotify.exe", "Artist - Song")
    assert activity == "music"
    assert detail == "Artist - Song"


def test_classify_spotify_paused_has_no_detail():
    assert classify("spotify.exe", "Spotify Free") == ("music", "")


def test_no_interruption_in_game():
    p = InitiativePolicy()
    assert p.decide(snap(activity="game"), EmotionalState(), NOW) is None


def test_quiet_hours():
    p = InitiativePolicy()
    assert p.decide(snap(activity="music", detail="A - B", hour=3), EmotionalState(), NOW) is None


def test_music_noticed_once_per_track():
    p = InitiativePolicy()
    s = snap(activity="music", detail="A - B")
    event = p.decide(s, EmotionalState(), NOW)
    assert event is not None and event.reason == "music"
    p.mark_spoken(NOW)
    # через достаточное время тот же трек второй раз не упоминается
    assert p.decide(s, EmotionalState(), NOW + 5000) is None


def test_min_gap_between_messages():
    p = InitiativePolicy()
    p.mark_spoken(NOW)
    s = snap(activity="music", detail="A - B")
    assert p.decide(s, EmotionalState(), NOW + 10) is None


def test_welcome_back_after_being_away():
    p = InitiativePolicy()
    assert p.decide(snap(idle_seconds=1500), EmotionalState(), NOW) is None
    event = p.decide(snap(idle_seconds=5), EmotionalState(), NOW + 100)
    assert event is not None and event.reason == "welcome_back"


def test_heartbeat_delivers_event(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # файлы памяти создадутся во временной папке
    agent = ASkinAgent(brain=MockLLM())
    got = []
    s = snap(activity="music", detail="A - B")
    hb = Heartbeat(agent, InitiativePolicy(), deliver=got.append, reader=lambda: s)
    hb.tick()
    assert len(got) == 1
    assert got[0].startswith("[mock]")


def test_initiate_returns_none_on_skip(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    class SkipBrain(MockLLM):
        def complete(self, messages):
            return "SKIP"

    agent = ASkinAgent(brain=SkipBrain())
    assert agent.initiate(Event("test", "проверка")) is None