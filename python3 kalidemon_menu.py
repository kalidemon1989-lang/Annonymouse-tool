import curses
import os

def run_command(stdscr, command, wait_msg="Naciśnij ENTER, aby wrócić do menu..."):
    curses.endwin()  # wyłącz curses, żeby komenda działała poprawnie w terminalu
    os.system(command)
    input(wait_msg)
    stdscr.clear()
    curses.doupdate()

def main_menu(stdscr):
    curses.curs_set(0)
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
    current_row = 0
    menu = ['Uruchom scrcpy', 'Skanuj sieć Wi-Fi', 'Skanuj telefon przez ADB', 'Wyjście']

    while True:
        stdscr.clear()
        h, w = stdscr.getmaxyx()
        for idx, row in enumerate(menu):
            x = w//2 - len(row)//2
            y = h//2 - len(menu)//2 + idx
            if idx == current_row:
                stdscr.attron(curses.color_pair(1))
                stdscr.addstr(y, x, row)
                stdscr.attroff(curses.color_pair(1))
            else:
                stdscr.addstr(y, x, row)
        stdscr.refresh()

        key = stdscr.getch()

        if key == curses.KEY_UP and current_row > 0:
            current_row -= 1
        elif key == curses.KEY_DOWN and current_row < len(menu) - 1:
            current_row += 1
        elif key == curses.KEY_ENTER or key in [10, 13]:
            if current_row == 0:
                run_command(stdscr, "scrcpy")
            elif current_row == 1:
                run_command(stdscr, "sudo iwlist wlan0 scan")
            elif current_row == 2:
                run_command(stdscr, "adb devices")
            elif current_row == 3:
                break

if __name__ == "__main__":
    curses.wrapper(main_menu)

