import json
import pathlib

import ship

SAVE_FILE = pathlib.Path(__file__).with_name("aurora_save.json")


class SaveManager:
    def __init__(self, path=SAVE_FILE):
        self._path = path

    def save(self, state):
        with open(self._path, "w", encoding="utf-8") as file:
            json.dump(state, file, ensure_ascii=False, indent=2)

    def check_state(self, state):
        fields = ["room", "energy", "modules", "visited",
                  "inventory", "tool_room", "systems", "random_state"]
        if type(state) != dict:
            raise ValueError("Ожидался словарь.")
        for key in fields:
            if key not in state:
                raise ValueError("Нет поля: " + key)

        modules = state["modules"]
        if type(modules) != dict or modules.keys() != ship.EXITS.keys():
            raise ValueError("Неверный список отсеков.")
        if type(state["room"]) != str or state["room"] not in modules:
            raise ValueError("Неизвестный отсек.")

        if type(state["visited"]) != list or type(state["inventory"]) != list:
            raise ValueError("Ожидались списки посещений и предметов.")
        for name in state["visited"] + state["inventory"]:
            if type(name) != str:
                raise ValueError("Ожидалось название отсека или предмета.")

        systems = dict(state["systems"])
        for name in ["reactor", "alarm", "capsule"]:
            if name not in systems or type(systems[name]) != bool:
                raise ValueError("Неверное состояние системы.")

    def load(self):
        with open(self._path, "r", encoding="utf-8") as file:
            state = json.load(file)

        try:
            self.check_state(state)
            version, numbers, last = state["random_state"]
            state["random_state"] = (version, tuple(numbers), last)
        except (TypeError, OverflowError):
            raise ValueError("Неверные данные сохранения.")
        return state
