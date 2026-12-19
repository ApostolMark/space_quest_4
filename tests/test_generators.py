import pytest

import game
import ship


def test_low_energy():
    quest = game.Game()
    assert quest.low_energy(50) == ["reactor", "airlock", "capsule"]


def test_modules_upper():
    quest = game.Game()
    assert quest.modules_upper(["bridge", "mess"]) == ["BRIDGE", "MESS"]


@pytest.mark.parametrize("repair, working, inactive", [
    (False, [], ["reactor", "alarm", "capsule"]),
    (True, ["reactor", "capsule"], ["alarm"]),
])
def test_systems(repair, working, inactive):
    quest = game.Game()
    if repair:
        quest.start()
        quest.go("south")
        quest.take("tool")
        quest.transfer("south 5")
        quest.go("south")
        quest.repair()
    assert quest.working_systems() == working
    assert quest.inactive_systems() == inactive


@pytest.mark.parametrize("room, inventory, fixed, alarm, expected", [
    ("mess", ["tablet", "tool"], False, False, []),
    ("reactor", ["tablet"], False, False, []),
    ("reactor", ["tablet", "tool"], False, False, ["tool"]),
    ("reactor", ["tablet", "tool"], True, False, []),
    ("bridge", ["tablet"], False, True, ["tablet"]),
    ("reactor", ["tablet", "tool"], False, True, ["tablet", "tool"]),
])
def test_usable_items(room, inventory, fixed, alarm, expected):
    player = ship.Player(inventory=inventory)
    assert player.usable_items(room, fixed, alarm) == expected


def test_reactor_messages():
    reactor = ship.ReactorRoom()
    assert reactor.reactor_messages([0, 45, 50]) == ["Заряд: 0%", "Заряд: 45%"]
    assert reactor.reactor_messages([50, 80, 100]) == []
