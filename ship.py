import random

def get_first_word(line):
    line = line.strip()
    pos = line.find(" ")
    if pos == -1:
        return line
    return line[:pos]
#--------------------------------------------------
def get_second_word(line):
    line = line.strip()
    pos = line.find(" ")
    if pos == -1:
        return ""
    return line[pos + 1:].strip()
#--------------------------------------------------
def spend_energy(energy, amount=5):
    return energy - amount
#--------------------------------------------------
def get_random_event():
    roll = random.random()
    if roll < 0.03:
        return "oxygen"
    elif roll < 0.06:
        return "alarm"
    return "none"
#--------------------------------------------------
def pick_tool_room():
    n = random.randint(1, 5)
    if n == 1:
        return "mess"
    elif n == 2:
        return "reactor"
    elif n == 3:
        return "cargo"
    elif n == 4:
        return "airlock"
    else:
        return "capsule"
#--------------------------------------------------
def move(room, direction):
    if room == "reactor":
        if direction == "north": return "mess"
    elif room == "mess":
        if direction == "south":   return "reactor"
        elif direction == "north": return "bridge"
    elif room == "bridge":
        if direction == "north":   return "cargo"
        elif direction == "south": return "mess"
    elif room == "cargo":
        if direction == "south": return "bridge"
        elif direction == "north": return "airlock"
    elif room == "airlock":
        if direction == "south": return "cargo"
        elif direction == "north": return "capsule"
    elif room == "capsule":
        if direction == "south": return "airlock"
    return room
#--------------------------------------------------
def enter_describe(room):
    if room == "bridge":
        return "Вы зашли на мостик."
    elif room == "mess":
        return "Вы зашли в столовую."
    elif room == "reactor":
        return "Вы зашли в реакторный отсек."
    elif room == "cargo":
        return "Вы зашли в грузовой отсек."
    elif room == "airlock":
        return "Вы зашли в шлюз."
    elif room == "capsule":
        return "Вы зашли в спасательную капсулу."
    else:
        return "Вы сидите в шкафу. Звуки снаружи давно стихли..."
#--------------------------------------------------
def show_help():
    print("""start            - начать игру
look             - осмотреть текущий отсек
go <north/south> - перейти в соседний отсек
take tool        - подобрать ремонтный комплект
use tool         - починить реактор
use tablet       - отключить сигнализацию
use capsule      - запустить спасательную капсулу
energy           - узнать оставшийся запас энергии
exit             - выйти из игры""")

#--------------------------------------------------
def describe(room, tool_here):
    if room == "reactor":
        text = ("Реакторный отсек. Оборудование искрит, пахнет горелой "
                "изоляцией. На севере — проход в каюты.")
    elif room == "mess":
        text = ("Каюты. Длинный стол, мигающая лампа над ним. "
                "На севере — мостик, на юге — реакторный отсек.")
    elif room == "bridge":
        text = ("Мостик капитана. Пульт управления мигает красным, "
                "кресло пилота пустует. На севере — грузовой отсек, "
                "на юге — каюты.")
    elif room == "cargo":
        text = ("Грузовой отсек. Вдоль стен — контейнеры. "
                "На севере — шлюз, на юге — мостик.")
    elif room == "airlock":
        text = ("Шлюз. Герметичная дверь ведёт в спасательную капсулу. "
                "На севере — капсула, на юге — грузовой отсек.")
    elif room == "capsule":
        text = ("Спасательная капсула. Кресла, пульт запуска, "
                "аварийное освещение. На юге — шлюз.")
    else:
        text = "Тут очень темно. Вы даже не помните где вы."

    if tool_here:
        text = text + "\nРядом лежит ремонтный комплект."

    return text