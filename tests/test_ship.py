import ship

def test_low_energy():
    modules = {"bridge": 100, "mess": 70, "reactor": 0}
    assert ship.low_energy(modules, 70) == ["reactor"]


def test_spend_energy():
    energy = ship.modules["bridge"]
    remaining = ship.spend_energy("bridge", 5)
    ship.modules["bridge"] = energy
    assert remaining == energy - 5


def test_describe():
    assert "Мостик капитана" in ship.describe("bridge")


def test_modules_upper():
    assert ship.modules_upper(["bridge", "mess"]) == ["BRIDGE", "MESS"]
