import json
import pathlib
import random

import ship

SAVE_FILE = pathlib.Path(__file__).with_name("aurora_save.json")


def save_game(state, path=SAVE_FILE):
    data = state.copy()
    data["random_state"] = random.getstate()
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def valid_energy(level):
    return type(level) == int and 0 <= level <= 100 and level % 5 == 0


def check_state(state):
    fields = ["room", "energy", "modules", "visited",
              "inventory", "tool_room", "systems", "random_state"]
    if type(state) != dict:
        raise ValueError("Ожидался словарь.")
    for key in fields:
        if key not in state:
            raise ValueError("Нет поля: " + key)

    modules = state["modules"]
    if type(modules) != dict or modules.keys() != ship.exits.keys():
        raise ValueError("Неверный список отсеков.")
    if type(state["room"]) != str or state["room"] not in modules:
        raise ValueError("Неизвестный отсек.")
    if not valid_energy(state["energy"]) or state["energy"] == 0:
        raise ValueError("Неверная энергия игрока.")
    for level in modules.values():
        if not valid_energy(level):
            raise ValueError("Неверная энергия отсека.")

    if type(state["visited"]) != list or type(state["inventory"]) != list:
        raise ValueError("Ожидались списки посещений и предметов.")
    for name in state["visited"] + state["inventory"]:
        if type(name) != str:
            raise ValueError("Ожидалось название отсека или предмета.")

    systems = dict(state["systems"])
    for name in ["reactor", "alarm", "capsule"]:
        if name not in systems or type(systems[name]) != bool:
            raise ValueError("Неверное состояние системы.")


def load_game(path=SAVE_FILE):
    with open(path, "r", encoding="utf-8") as file:
        state = json.load(file)

    try:
        check_state(state)
        version, numbers, last = state.pop("random_state")
        random.setstate((version, tuple(numbers), last))
    except (TypeError, OverflowError):
        raise ValueError("Неверные данные сохранения.")
    return state
