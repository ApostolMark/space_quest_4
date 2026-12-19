START_CHARGE = {
    "bridge": 100,
    "mess": 80,
    "reactor": 0,
    "cargo": 50,
    "airlock": 0,
    "capsule": 10,
}

EXITS = {
    "bridge": {"north": "cargo", "south": "mess"},
    "mess": {"north": "bridge", "south": "reactor"},
    "reactor": {"north": "mess"},
    "cargo": {"north": "airlock", "south": "bridge"},
    "airlock": {"north": "capsule", "south": "cargo"},
    "capsule": {"south": "airlock"},
}

DESCRIPTIONS = {
    "bridge": "Мостик капитана. Пульт управления мигает красным, кресло пилота пустует. На севере — грузовой отсек, на юге — каюты.",
    "mess": "Каюты. Длинный стол, мигающая лампа над ним. На севере — мостик, на юге — реакторный отсек.",
    "reactor": "Реакторный отсек. Оборудование искрит, пахнет горелой изоляцией. На севере — проход в каюты.",
    "cargo": "Грузовой отсек. Вдоль стен — контейнеры. На севере — шлюз, на юге — мостик.",
    "airlock": "Шлюз. Герметичная дверь ведёт в спасательную капсулу. На севере — капсула, на юге — грузовой отсек.",
    "capsule": "Спасательная капсула. Кресла, пульт запуска, аварийное освещение. На юге — шлюз.",
}

ENTRANCES = {
    "bridge": "Вы зашли на мостик.",
    "mess": "Вы зашли в каюты.",
    "reactor": "Вы зашли в реакторный отсек.",
    "cargo": "Вы зашли в грузовой отсек.",
    "airlock": "Вы зашли в шлюз.",
    "capsule": "Вы зашли в спасательную капсулу.",
}

TOOL_ROOMS = ["mess", "reactor", "cargo", "airlock", "capsule"]


class Item:
    def __init__(self, name):
        self._name = name

    def __str__(self):
        return self._name


class System:
    def __init__(self, name, is_on=False):
        self._name = name
        self._is_on = is_on

    def __str__(self):
        return self._name

    @property
    def is_on(self):
        return self._is_on

    def set_status(self, is_on):
        self._is_on = is_on


class Room:
    def __init__(self, name, charge):
        self._name = name
        if type(charge) != int or charge < 0 or charge > 100 or charge % 5 != 0:
            raise ValueError("Недопустимый заряд отсека.")
        self._charge = charge

    @property
    def charge(self):
        return self._charge

    def spend_energy(self, amount):
        if amount < 0 or amount % 5 != 0 or amount > self._charge:
            raise ValueError("Недопустимый расход энергии отсека.")
        self._charge -= amount
        return self._charge

    def add_energy(self, amount):
        if amount < 5 or amount % 5 != 0:
            raise ValueError("Передавайте энергию порциями по 5 единиц.")
        if self._charge + amount > 100:
            raise ValueError("Отсек вмещает максимум 100 единиц энергии.")
        self._charge += amount

    def recharge(self):
        self._charge = 100

    def next_room(self, direction):
        return EXITS[self._name].get(direction)

    def describe(self, tool_here=False):
        text = DESCRIPTIONS[self._name]
        if tool_here:
            text += "\nРядом лежит ремонтный комплект."
        return text

    def enter(self, player):
        if self._charge < 5:
            return False, f"Отсек {self._name.upper()} обесточен!"
        return True, ENTRANCES[self._name]


class ReactorRoom(Room):
    def __init__(self, charge=0):
        super().__init__("reactor", charge)

    def reactor_messages(self, levels):
        return [f"Заряд: {level}%" for level in levels if level < 50]

    def enter(self, player):
        allowed, message = super().enter(player)
        if not allowed:
            for warning in self.reactor_messages([self.charge]):
                message += f" {warning}."
            if "tool" in player.inventory:
                message += " После входа почините реактор командой use tool."
            else:
                message += " Для ремонта понадобится комплект."
        return allowed, message


class Player:
    def __init__(self, energy=100, inventory=None):
        if type(energy) != int or energy < 5 or energy > 100 or energy % 5 != 0:
            raise ValueError("Неверная энергия игрока.")
        self._energy = energy
        if inventory is None:
            inventory = ["tablet"]
        self._inventory = [Item(name) for name in inventory]

    @property
    def energy(self):
        return self._energy

    @property
    def inventory(self):
        return [str(item) for item in self._inventory]

    def take(self, name):
        if name not in self.inventory:
            self._inventory.append(Item(name))

    def spend_energy(self, amount):
        if amount < 0 or amount % 5 != 0:
            raise ValueError("Недопустимый расход энергии игрока.")
        self._energy = max(0, self._energy - amount)

    def recharge(self):
        self._energy = 100

    def transfer(self, room, amount):
        if self._energy - amount < 5:
            raise ValueError("У вас должно остаться хотя бы 5 единиц энергии.")
        room.add_energy(amount)
        self.spend_energy(amount)

    def usable_items(self, room, reactor_fixed, alarm_on):
        can_repair = room == "reactor" and not reactor_fixed
        return [
            item for item in self.inventory
            if (alarm_on if item == "tablet" else item == "tool" and can_repair)
        ]
