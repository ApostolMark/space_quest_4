import json

import pytest

import game
import storage


@pytest.mark.parametrize("charge, fixed, alarm", [
    (0, False, False),
    (20, False, True),
    (100, True, False),
])
def test_save_and_load(tmp_path, charge, fixed, alarm):
    path = tmp_path / "aurora_save.json"
    manager = storage.SaveManager(path)
    quest = game.Game(path)
    quest.start()
    quest.go("south")
    quest.take("tool")
    state = quest.state()
    state["energy"] = 95 - charge
    if fixed:
        state["energy"] = 100
        for room in state["modules"]:
            state["modules"][room] = 100
    state["modules"]["reactor"] = charge
    state["systems"] = [["reactor", fixed], ["alarm", alarm], ["capsule", fixed]]

    manager.save(state)
    assert manager.load() == state
    restored = game.Game(path)
    restored.load()
    assert restored.state() == state


def test_continue_game(tmp_path):
    path = tmp_path / "aurora_save.json"
    first = game.Game(path)
    first.start()
    first.go("south")
    first.take("tool")
    first.save()

    second = game.Game(path)
    second.load()
    first.go("north")
    assert second.state()["room"] == "mess"
    second.go("north")
    assert first.state() == second.state()


def test_invalid_json(tmp_path):
    path = tmp_path / "aurora_save.json"
    path.write_text("{", encoding="utf-8")
    manager = storage.SaveManager(path)
    with pytest.raises(json.JSONDecodeError):
        manager.load()


def test_missing_fields(tmp_path):
    path = tmp_path / "aurora_save.json"
    path.write_text('{"room": "bridge"}', encoding="utf-8")
    manager = storage.SaveManager(path)
    with pytest.raises(ValueError):
        manager.load()


def test_broken_save_keeps_game(tmp_path):
    path = tmp_path / "aurora_save.json"
    quest = game.Game(path)
    quest.start()
    before = quest.state()
    path.write_text("{}", encoding="utf-8")
    quest.load()
    assert quest.state() == before
