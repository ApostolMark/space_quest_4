import random

modules = {
    "bridge": 100,
    "mess": 80,
    "reactor": 0,
    "cargo": 50,
    "airlock": 0,
    "capsule": 10,
}

exits = {
    "bridge": {"north": "cargo", "south": "mess"},
    "mess": {"north": "bridge", "south": "reactor"},
    "reactor": {"north": "mess"},
    "cargo": {"north": "airlock", "south": "bridge"},
    "airlock": {"north": "capsule", "south": "cargo"},
    "capsule": {"south": "airlock"},
}

descriptions = {
    "bridge": "Мостик капитана. Пульт управления мигает красным, кресло пилота пустует. На севере — грузовой отсек, на юге — каюты.",
    "mess": "Каюты. Длинный стол, мигающая лампа над ним. На севере — мостик, на юге — реакторный отсек.",
    "reactor": "Реакторный отсек. Оборудование искрит, пахнет горелой изоляцией. На севере — проход в каюты.",
    "cargo": "Грузовой отсек. Вдоль стен — контейнеры. На севере — шлюз, на юге — мостик.",
    "airlock": "Шлюз. Герметичная дверь ведёт в спасательную капсулу. На севере — капсула, на юге — грузовой отсек.",
    "capsule": "Спасательная капсула. Кресла, пульт запуска, аварийное освещение. На юге — шлюз.",
}

entrances = {
    "bridge": "Вы зашли на мостик.",
    "mess": "Вы зашли в каюты.",
    "reactor": "Вы зашли в реакторный отсек.",
    "cargo": "Вы зашли в грузовой отсек.",
    "airlock": "Вы зашли в шлюз.",
    "capsule": "Вы зашли в спасательную капсулу.",
}

tool_rooms = ["mess", "reactor", "cargo", "airlock", "capsule"]


def get_first_word(line):
    words = line.split(maxsplit=1)
    if len(words) == 0:
        return ""
    return words[0]


def get_second_word(line):
    words = line.split(maxsplit=1)
    if len(words) < 2:
        return ""
    return words[1]


def low_energy(modules, threshold=70):
    return [room for room, energy in modules.items() if energy < threshold]


def modules_upper(modules):
    return [room.upper() for room in modules]


def list_text(names, uppercase=False):
    if len(names) == 0:
        return "нет"
    if uppercase:
        names = modules_upper(names)
    return ", ".join(names)


def spend_energy(room, energy):
    if energy < 0 or energy % 5 != 0 or energy > modules[room]:
        raise ValueError("Недопустимый расход энергии отсека.")
    modules[room] -= energy
    return modules[room]


def parse_transfer(arg):
    parts = arg.split()
    if len(parts) != 2:
        raise ValueError("Пример команды: transfer north 5")
    direction = parts[0]
    try:
        amount = int(parts[1])
    except ValueError:
        raise ValueError("Укажите целое число единиц энергии.")
    return direction, amount


def transfer(room, direction, amount, player_energy):
    target = move(room, direction)
    if target == room:
        raise ValueError("В этом направлении нет соседнего отсека.")
    if amount < 5 or amount % 5 != 0:
        raise ValueError("Передавайте энергию порциями по 5 единиц.")
    if modules[target] + amount > 100:
        raise ValueError("Отсек вмещает максимум 100 единиц энергии.")
    if player_energy - amount < 5:
        raise ValueError("У вас должно остаться хотя бы 5 единиц энергии.")

    modules[target] += amount
    return player_energy - amount


def get_random_event():
    roll = random.random()
    if roll < 0.03:
        return "oxygen"
    elif roll < 0.06:
        return "alarm"
    return "none"


def pick_tool_room():
    return random.choice(tool_rooms)


def move(room, direction):
    if room not in exits:
        return room
    if direction not in exits[room]:
        return room
    return exits[room][direction]


def enter_describe(room):
    return entrances.get(room, "Вы сидите в шкафу. Звуки снаружи давно стихли...")


def describe(room, tool_here=False):
    text = descriptions.get(room, "Тут очень темно. Вы даже не помните где вы.")
    if tool_here:
        text += "\nРядом лежит ремонтный комплект."
    return text


def system_status(reactor_fixed, alarm_on):
    return [
        ["reactor", reactor_fixed],
        ["alarm", alarm_on],
        ["capsule", reactor_fixed],
    ]


def working_systems(systems):
    return [name for name, is_on in systems if is_on]


def inactive_systems(systems):
    return [name for name, is_on in systems if not is_on]


def usable_items(inventory, room, reactor_fixed, alarm_on):
    can_repair = room == "reactor" and not reactor_fixed
    return [
        item for item in inventory
        if (alarm_on if item == "tablet" else item == "tool" and can_repair)
    ]


def reactor_messages(levels):
    return [f"Заряд: {level}%" for level in levels if level < 50]


def show_help():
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
