import pytest

import ship


def test_system():
    alarm = ship.System("alarm")
    assert str(alarm) == "alarm"
    assert not alarm.is_on
    alarm.set_status(True)
    assert alarm.is_on
    alarm.set_status(False)
    assert not alarm.is_on


def test_inventory():
    player = ship.Player()
    player.take("tool")
    player.take("tool")
    items = player.inventory
    items.clear()
    assert player.inventory == ["tablet", "tool"]


@pytest.mark.parametrize("charge, expected", [
    (0, False),
    (5, True),
    (100, True),
])
def test_reactor_enter(charge, expected):
    room = ship.ReactorRoom(charge)
    allowed, message = room.enter(ship.Player())
    assert allowed == expected
    assert room.charge == charge


@pytest.mark.parametrize("room, repair_hint", [
    (ship.Room("airlock", 0), False),
    (ship.ReactorRoom(), True),
])
def test_polymorphism(room, repair_hint):
    assert isinstance(room, ship.Room)
    allowed, message = room.enter(ship.Player())
    assert not allowed
    assert "обесточен" in message
    assert ("Для ремонта понадобится комплект." in message) == repair_hint


def test_reactor_hint_with_tool():
    player = ship.Player()
    player.take("tool")
    allowed, message = ship.ReactorRoom().enter(player)
    assert not allowed
    assert "use tool" in message


def test_reactor_charge():
    reactor = ship.ReactorRoom(10)
    assert reactor.spend_energy(5) == 5
    with pytest.raises(ValueError):
        reactor.spend_energy(10)
    with pytest.raises(AttributeError):
        reactor.charge = 20
    assert reactor.charge == 5


def test_negative_charge():
    with pytest.raises(ValueError):
        ship.ReactorRoom(-5)


def test_failed_transfer():
    player = ship.Player(10)
    room = ship.ReactorRoom()
    with pytest.raises(ValueError):
        player.transfer(room, 10)
    assert player.energy == 10
    assert room.charge == 0
