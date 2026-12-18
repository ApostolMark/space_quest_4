import pytest

import ship


@pytest.mark.parametrize("systems, working, inactive", [
    ([], [], []),
    ([["reactor", False], ["alarm", True]], ["alarm"], ["reactor"]),
    ([["reactor", True], ["capsule", True]], ["reactor", "capsule"], []),
])
def test_systems(systems, working, inactive):
    assert ship.working_systems(systems) == working
    assert ship.inactive_systems(systems) == inactive


@pytest.mark.parametrize("room, inventory, fixed, alarm, expected", [
    ("mess", ["tablet", "tool"], False, False, []),
    ("reactor", ["tablet"], False, False, []),
    ("reactor", ["tablet", "tool"], False, False, ["tool"]),
    ("reactor", ["tablet", "tool"], True, False, []),
    ("bridge", ["tablet"], False, True, ["tablet"]),
    ("reactor", ["tablet", "tool"], False, True, ["tablet", "tool"]),
])
def test_usable_items(room, inventory, fixed, alarm, expected):
    assert ship.usable_items(inventory, room, fixed, alarm) == expected


def test_reactor_messages():
    assert ship.reactor_messages([0, 45, 50]) == ["Заряд: 0%", "Заряд: 45%"]
    assert ship.reactor_messages([50, 80, 100]) == []
