import random

import ship
import storage


class Game:
    def __init__(self, save_path=storage.SAVE_FILE):
        self._storage = storage.SaveManager(save_path)
        self._random = random.Random(67)
        self._rooms = self.create_rooms(ship.START_CHARGE)
        self._player = ship.Player()
        self._room_now = ""
        self._visited = set()
        self._tool_room = self._random.choice(ship.TOOL_ROOMS)
        self._systems = {
            "reactor": ship.System("reactor"),
            "alarm": ship.System("alarm"),
            "capsule": ship.System("capsule"),
        }

    def create_rooms(self, levels):
        rooms = {}
        for name, charge in levels.items():
            if name == "reactor":
                rooms[name] = ship.ReactorRoom(charge)
            else:
                rooms[name] = ship.Room(name, charge)
        return rooms

    @property
    def reactor_fixed(self):
        return self._systems["reactor"].is_on

    @property
    def alarm_on(self):
        return self._systems["alarm"].is_on

    @property
    def tool_here(self):
        return self._room_now == self._tool_room and "tool" not in self._player.inventory

    def state(self):
        modules = {}
        for name, room in self._rooms.items():
            modules[name] = room.charge
        return {
            "room": self._room_now,
            "energy": self._player.energy,
            "modules": modules,
            "visited": sorted(self._visited),
            "inventory": self._player.inventory,
            "tool_room": self._tool_room,
            "systems": [[str(system), system.is_on] for system in self._systems.values()],
            "random_state": self._random.getstate(),
        }

    def save(self):
        if self._room_now == "":
            print("Сначала начните игру.")
            return
        try:
            self._storage.save(self.state())
            print("Игра сохранена.")
        except OSError:
            print("Не удалось записать сохранение.")

    def load(self):
        try:
            state = self._storage.load()
            rooms = self.create_rooms(state["modules"])
            player = ship.Player(state["energy"], state["inventory"])
            systems = dict(state["systems"])
            self._random.setstate(state["random_state"])
        except FileNotFoundError:
            print("Сохранение не найдено.")
            return
        except (ValueError, TypeError, OverflowError, OSError, RecursionError):
            print("Не удалось прочитать сохранение. Проверьте файл.")
            return

        self._rooms = rooms
        self._player = player
        self._room_now = state["room"]
        self._visited = set(state["visited"])
        self._tool_room = state["tool_room"]
        for name, system in self._systems.items():
            system.set_status(systems[name])
        print("Игра загружена. Текущий отсек:", self._room_now.upper())

    def start(self):
        if self._room_now != "":
            print("Игра уже началась.")
            return
        self._room_now = "bridge"
        self._visited.add(self._room_now)
        print("Вы вышли из шкафа.")

    def neighbor(self, direction):
        if self._room_now == "":
            return None
        return self._rooms[self._room_now].next_room(direction)

    def go(self, direction):
        if self.alarm_on:
            print("Все двери перекрыты! Введите use tablet.")
            return
        name = self.neighbor(direction)
        if not name:
            print("Невозможное действие!")
            return

        room = self._rooms[name]
        allowed, message = room.enter(self._player)
        if not allowed:
            print(f"{message} Введите transfer {direction} 5")
            return

        self._room_now = name
        self._visited.add(name)
        print(message)
        if not self.reactor_fixed:
            room.spend_energy(5)
            self._player.spend_energy(5)
        self.random_event()

    def random_event(self):
        roll = self._random.random()
        if roll < 0.03:
            if not self.reactor_fixed:
                print("Утечка кислорода! Вы теряете 40 единиц энергии.")
                self._player.spend_energy(40)
        elif roll < 0.06:
            self._systems["alarm"].set_status(True)
            print("Сработала сигнализация! Все двери перекрыты.")

    def transfer(self, arg):
        if self.reactor_fixed:
            print("Все отсеки полностью заряжены.")
            return
        parts = arg.split()
        if len(parts) != 2:
            print("Пример команды: transfer north 5")
            return
        try:
            amount = int(parts[1])
        except ValueError:
            print("Укажите целое число единиц энергии.")
            return

        target = self.neighbor(parts[0])
        if not target:
            print("В этом направлении нет соседнего отсека.")
            return
        try:
            self._player.transfer(self._rooms[target], amount)
            print(f"Вы передали {amount} ед. энергии в отсек {target.upper()}.")
        except ValueError as error:
            print(error)

    def take(self, arg):
        if arg != "tool":
            print("Введите take tool, чтобы взять комплект.")
        elif self.tool_here:
            self._player.take("tool")
            print("Вы подобрали ремонтный комплект!")
        else:
            print("Тут нечего подбирать.")

    def repair(self):
        if self.reactor_fixed:
            print("Реактор уже починен.")
        elif self._room_now != "reactor":
            print("Тут нечего чинить.")
        elif "tool" not in self._player.inventory:
            print("У вас нет инструмента!")
        else:
            self._systems["reactor"].set_status(True)
            self._systems["capsule"].set_status(True)
            self._player.recharge()
            for room in self._rooms.values():
                room.recharge()
            print("Вы починили реактор! Энергия восстановлена до 100.")

    def use_tablet(self):
        if self.alarm_on:
            self._systems["alarm"].set_status(False)
            print("Вы отключили сигнализацию. Двери разблокированы.")
        else:
            print("Сигнализация не активна.")

    def use_capsule(self):
        if self._room_now != "capsule":
            print("Тут нет капсулы!")
        elif not self.reactor_fixed or not self._systems["capsule"].is_on:
            print("Капсула не открывается!")
        else:
            print("Вы выбрались, но видимо только один...")
            return True
        return False

    def list_text(self, names):
        if not names:
            return "нет"
        return ", ".join(names)

    def modules_upper(self, names):
        return [name.upper() for name in names]

    def low_energy(self, threshold=70):
        return [name for name, room in self._rooms.items() if room.charge < threshold]

    def working_systems(self):
        return [str(system) for system in self._systems.values() if system.is_on]

    def inactive_systems(self):
        return [str(system) for system in self._systems.values() if not system.is_on]

    def show_systems(self):
        working = self.modules_upper(self.working_systems())
        inactive = self.modules_upper(self.inactive_systems())
        print("Включённые системы:", self.list_text(working))
        print("Выключенные системы:", self.list_text(inactive))

    def show_inventory(self):
        items = self._player.usable_items(self._room_now, self.reactor_fixed, self.alarm_on)
        print("Ваши предметы:", self.list_text(self._player.inventory))
        print("Можно использовать:", self.list_text(items))

    def show_energy(self):
        print(f"Оставшаяся энергия: {self._player.energy}")
        print("Энергия отсеков:")
        for name, room in self._rooms.items():
            print(f"{name.upper()} — {room.charge}")

    def show_help(self):
        print("""start            - начать игру
save             - сохранить игру
load             - загрузить сохранение
look             - осмотреть текущий отсек
go <north/south> - перейти в соседний отсек
take tool        - подобрать ремонтный комплект
use tool         - починить реактор
use tablet       - отключить сигнализацию
use capsule      - запустить спасательную капсулу
inventory        - предметы и их доступность
systems          - состояние систем корабля
energy           - энергия игрока и всех отсеков
visited          - посещённые отсеки
transfer north 5 - передать энергию на север или юг (north/south), кратно 5
exit             - выйти без сохранения""")

    def run(self):
        print("Почините реактор и запустите спасательную капсулу ^*-*^")
        print("start — новая игра, load — загрузить игру, help — список команд")

        while self._player.energy > 0:
            parts = input("> ").strip().lower().split(maxsplit=1)
            if not parts:
                print("Неизвестная команда.")
                continue
            command = parts[0]
            arg = ""
            if len(parts) == 2:
                arg = parts[1]

            if command == "exit":
                break
            elif command == "help":
                self.show_help()
            elif command == "start":
                self.start()
            elif command == "load":
                self.load()
            elif command == "save":
                self.save()
            elif command == "go":
                self.go(arg)
            elif command == "transfer":
                self.transfer(arg)
            elif command == "look":
                if self._room_now == "":
                    print("Тут очень темно. Вы даже не помните где вы.")
                else:
                    print(self._rooms[self._room_now].describe(self.tool_here))
            elif command == "take":
                self.take(arg)
            elif command == "use" and arg == "tool":
                self.repair()
            elif command == "use" and arg == "capsule":
                if self.use_capsule():
                    break
            elif command == "use" and arg == "tablet":
                self.use_tablet()
            elif command == "use":
                print("Что использовать?")
            elif command == "inventory":
                self.show_inventory()
            elif command == "systems":
                self.show_systems()
            elif command == "energy":
                self.show_energy()
            elif command == "visited":
                names = self.modules_upper(sorted(self._visited))
                print("Посещённые отсеки:", self.list_text(names))
            else:
                print("Неизвестная команда.")
        else:
            print("Кислород на корабле кончился... Видимо, вы тут остались навсегда...")
