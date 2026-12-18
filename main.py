import random
import ship
import storage

random.seed(67)
energy = 100
room_now = ""
visited = set()
inventory = ["tablet"]
reactor_fixed = False
alarm_on = False
tool_room = ship.pick_tool_room()

print("Почините реактор и запустите спасательную капсулу ^*-*^")
print("start — новая игра, load — загрузить игру, help — список команд")

while energy > 0:
    line = input("> ").strip().lower()
    command = ship.get_first_word(line)
    arg = ship.get_second_word(line)

    tool_here = room_now == tool_room and "tool" not in inventory

    if command == "exit":
        break

    elif command == "help":
        ship.show_help()

    elif command == "start":
        if room_now != "":
            print("Игра уже началась.")
            continue
        room_now = "bridge"
        visited.add(room_now)
        print("Вы вышли из шкафа.")

    elif command == "load":
        try:
            state = storage.load_game()
        except FileNotFoundError:
            print("Сохранение не найдено.")
            continue
        except (ValueError, OSError, RecursionError):
            print("Не удалось прочитать сохранение. Проверьте файл.")
            continue

        room_now = state["room"]
        energy = state["energy"]
        ship.modules = state["modules"]
        visited = set(state["visited"])
        inventory = state["inventory"]
        tool_room = state["tool_room"]
        systems = dict(state["systems"])
        reactor_fixed = systems["reactor"]
        alarm_on = systems["alarm"]
        print("Игра загружена. Текущий отсек:", room_now.upper())

    elif command == "save":
        if room_now == "":
            print("Сначала начните игру.")
            continue
        state = {
            "room": room_now,
            "energy": energy,
            "modules": ship.modules,
            "visited": sorted(visited),
            "inventory": inventory,
            "tool_room": tool_room,
            "systems": ship.system_status(reactor_fixed, alarm_on),
        }
        try:
            storage.save_game(state)
            print("Игра сохранена.")
        except OSError:
            print("Не удалось записать сохранение.")

    elif command == "go":
        if alarm_on:
            print("Все двери перекрыты! Введите use tablet.")
            continue
        new_room = ship.move(room_now, arg)
        if new_room == room_now:
            print("Невозможное действие!")
            continue
        if ship.modules[new_room] < 5:
            print(f"Отсек {new_room.upper()} обесточен! Введите transfer {arg} 5")
            continue

        room_now = new_room
        visited.add(room_now)
        print(ship.enter_describe(room_now))
        if not reactor_fixed:
            ship.spend_energy(room_now, 5)
            energy -= 5

        event = ship.get_random_event()
        if event == "oxygen" and not reactor_fixed:
            print("Утечка кислорода! Вы теряете 40 единиц энергии.")
            energy -= 40
        elif event == "alarm":
            alarm_on = True
            print("Сработала сигнализация! Все двери перекрыты.")

    elif command == "transfer":
        if reactor_fixed:
            print("Все отсеки полностью заряжены.")
            continue
        try:
            direction, amount = ship.parse_transfer(arg)
            energy = ship.transfer(room_now, direction, amount, energy)
        except ValueError as error:
            print(error)
            continue
        target = ship.move(room_now, direction)
        print(f"Вы передали {amount} ед. энергии в отсек {target.upper()}.")

    elif command == "look":
        print(ship.describe(room_now, tool_here))

    elif command == "take":
        if arg != "tool":
            print("Введите take tool, чтобы взять комплект.")
        elif tool_here:
            inventory.append("tool")
            print("Вы подобрали ремонтный комплект!")
        else:
            print("Тут нечего подбирать.")

    elif command == "use" and arg == "tool":
        if reactor_fixed:
            print("Реактор уже починен.")
        elif room_now != "reactor":
            print("Тут нечего чинить.")
        elif "tool" not in inventory:
            print("У вас нет инструмента!")
        else:
            reactor_fixed = True
            energy = 100
            for room in ship.modules:
                ship.modules[room] = 100
            print("Вы починили реактор! Энергия восстановлена до 100.")

    elif command == "use" and arg == "capsule":
        if room_now != "capsule":
            print("Тут нет капсулы!")
        elif not reactor_fixed:
            print("Капсула не открывается!")
        else:
            print("Вы выбрались, но видимо только один...")
            break

    elif command == "use" and arg == "tablet":
        if alarm_on:
            alarm_on = False
            print("Вы отключили сигнализацию. Двери разблокированы.")
        else:
            print("Сигнализация не активна.")

    elif command == "use":
        print("Что использовать?")

    elif command == "inventory":
        items = ship.usable_items(inventory, room_now, reactor_fixed, alarm_on)
        print("Ваши предметы:", ship.list_text(inventory))
        print("Можно использовать:", ship.list_text(items))

    elif command == "systems":
        systems = ship.system_status(reactor_fixed, alarm_on)
        working = ship.working_systems(systems)
        inactive = ship.inactive_systems(systems)
        print("Включённые системы:", ship.list_text(working, uppercase=True))
        print("Выключенные системы:", ship.list_text(inactive, uppercase=True))

    elif command == "energy":
        print(f"Оставшаяся энергия: {energy}")
        print("Энергия отсеков:")
        for room, level in ship.modules.items():
            print(f"{room.upper()} — {level}")

    elif command == "visited":
        print("Посещённые отсеки:", ship.list_text(sorted(visited), uppercase=True))

    else:
        print("Неизвестная команда.")
else:
    print("Кислород на корабле кончился... Видимо, вы тут остались навсегда...")
