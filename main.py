import random
import ship

random.seed(67)
energy = 100
room_now = ""
reactor_fixed = False
have_tool = False
alarm_on = False
tool_room = ship.pick_tool_room()

print("Почините реактор и запустите спасательную капсулу ^*-*^")
print("Введите help для помощи")

while True:
    line = input("> ").lower()
    command = ship.get_first_word(line)
    arg = ship.get_second_word(line)

    if energy <= 0:
        print("Кислород на корабле кончился... Видимо, вы тут остались навсегда...")
        break

    if command == "start":
        room_now = "bridge"
        print("вы вышли из шкафа")

    elif command == "help":
        ship.show_help()

    elif command == "go":
        if alarm_on:
            print("Все двери перекрыты!")
        else:
            new_room = ship.move(room_now, arg)
            if new_room == room_now:
                print("Невозможное действие!")
            else:
                room_now = new_room
                energy = ship.spend_energy(energy)
                print(ship.enter_describe(room_now))
                event = ship.get_random_event()
                if event == "oxygen":
                    print("!! Утечка кислорода! Вы теряете 40 единиц энергии.")
                    energy = ship.spend_energy(energy, 40)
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

    elif command == "exit":
        exit(0)

    else:
        print("Неизвестная команда.")