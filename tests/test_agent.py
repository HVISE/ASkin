from memory.store import Memory


def test_memory_keeps_system_and_limit():
    m = Memory(limit=2)
    m.add("system", "s")
    for i in range(5):
        m.add("user", str(i))
    msgs = m.get_all()
    assert msgs[0]["role"] == "system"
    assert len(msgs) == 3


def test_save_and_load(tmp_path):
    path = str(tmp_path / "mem.json")
    m = Memory()
    m.add("user", "привет")
    m.save(path)

    m2 = Memory()
    m2.load(path)
    assert m2.get_all() == [{"role": "user", "content": "привет"}]
