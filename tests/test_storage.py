import json

import pytest

import ship
import storage


@pytest.mark.parametrize("charge, fixed, alarm", [
    (0, False, False),
    (20, False, True),
    (100, True, False),
])
def test_save_and_load(tmp_path, charge, fixed, alarm):
    path = tmp_path / "aurora_save.json"
    modules = ship.modules.copy()
    energy = 95 - charge
    if fixed:
        energy = 100
        for room in modules:
            modules[room] = 100
    modules["reactor"] = charge
    state = {
        "room": "mess",
        "energy": energy,
        "modules": modules,
        "visited": ["bridge", "mess"],
        "inventory": ["tablet", "tool"],
        "tool_room": "mess",
        "systems": ship.system_status(fixed, alarm),
    }
    storage.save_game(state, path)
    assert storage.load_game(path) == state


def test_invalid_json(tmp_path):
    path = tmp_path / "aurora_save.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        storage.load_game(path)


def test_missing_fields(tmp_path):
    path = tmp_path / "aurora_save.json"
    path.write_text('{"room": "bridge"}', encoding="utf-8")
    with pytest.raises(ValueError):
        storage.load_game(path)
