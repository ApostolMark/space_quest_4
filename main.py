import random
import ship

random.seed(67)
energy = 100
room_now = ""
visited = set()
reactor_fixed = False
have_tool = False
alarm_on = False
tool_room = ship.pick_tool_room()

print("Почините реактор и запустите спасательную капсулу ^*-*^")
print("Введите help для помощи")

while energy > 0:
    line = input("> ").lower()
    command = ship.get_first_word(line)
    arg = ship.get_second_word(line)

    if command == "start":
        if room_now:
            print("Игра уже началась.")
        else:
            room_now = "bridge"
            visited.add(room_now)
            print("вы вышли из шкафа")

    elif command == "transfer":
        parts = arg.split()
        if len(parts) != 2:
            print("Пример команды: transfer north 5")
            continue
        direction, value = parts
        try:
            amount = int(value)
        except ValueError:
            print("Укажите целое число единиц энергии.")
            continue
        try:
            energy = ship.transfer(room_now, direction, amount, energy)
        except ValueError as error:
            print(error)
        else:
            target = ship.move(room_now, direction)
            print(f"Вы передали {amount} ед. энергии в отсек {target.upper()}.")

    elif command == "help":
        ship.show_help()

    elif command == "go":
        if alarm_on:
            print("Все двери перекрыты!")
        else:
            new_room = ship.move(room_now, arg)
            if new_room == room_now:
                print("Невозможное действие!")
            elif ship.modules[new_room] < 5:
                print(f"Отсек {new_room.upper()} обесточен! Введите transfer {arg} 5")
            else:
                room_now = new_room
                visited.add(room_now)
                ship.spend_energy(room_now, 5)
                energy -= 5
                print(ship.enter_describe(room_now))
                event = ship.get_random_event()
                if event == "oxygen":
                    print("!! Утечка кислорода! Вы теряете 40 единиц энергии.")
                    energy -= 40
                elif event == "alarm":
                    alarm_on = True
                    print("!СРАБОТАЛА СИГНАЛИЗАЦИЯ! Все двери перекрыты.")

    elif command == "look":
        tool_here = (room_now == tool_room and not have_tool)
        print(ship.describe(room_now, tool_here))

    elif command == "take":
        if room_now == tool_room and not have_tool:
            have_tool = True
            print("Вы подобрали ремонтный комплект!")
        else:
            print("Тут нечего подбирать.")

    elif command == "use":
        if arg == "tool":
            if room_now == "reactor":
                if have_tool:
                    reactor_fixed = True
                    print("Вы починили реактор!")
                else:
                    print("У вас нет инструмента!")
            else:
                print("Тут нечего чинить.")

        elif arg == "capsule":
            if room_now == "capsule":
                if reactor_fixed and energy > 0:
                    print("Вы выбрались, но видимо только один...")
                    break
                else:
                    print("Капсула не открывается!")
            else:
                print("Тут нет капсулы!")

        elif arg == "tablet":
            if alarm_on:
                alarm_on = False
                print("Вы отключили сигнализацию. Двери разблокированы.")
            else:
                print("Сигнализация не активна.")

        else:
            print("Что использовать?")

    elif command == "energy":
        print(f"Оставшаяся энергия: {energy}")
        print("Энергия отсеков:")
        for room, level in ship.modules.items():
            print(f"{room.upper()} — {level}")

    elif command == "visited":
        names = ship.modules_upper(sorted(visited))
        print("Посещённые отсеки: " + (", ".join(names) or "нет"))

    elif command == "exit":
        break

    else:
        print("Неизвестная команда.")
else:
    print("Кислород на корабле кончился... Видимо, вы тут остались навсегда...")
