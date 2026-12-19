import game
import ship


def test_spend_energy():
    room = ship.Room("bridge", 100)
    assert room.spend_energy(5) == 95
    assert room.charge == 95


def test_describe():
    room = ship.Room("bridge", 100)
    assert "Мостик капитана" in room.describe()


def test_entry_and_repair():
    quest = game.Game()
    quest.start()
    quest.go("south")
    quest.take("tool")
    before = quest.state()
    quest.go("south")
    assert quest.state() == before

    quest.transfer("south 5")
    quest.go("south")
    state = quest.state()
    assert state["room"] == "reactor"
    assert state["energy"] == 85
    assert state["modules"]["reactor"] == 0

    quest.repair()
    for step in range(5):
        quest.go("north")
    assert quest.use_capsule()
    state = quest.state()
    assert state["energy"] == 100
    for level in state["modules"].values():
        assert level == 100
