import curses
import subprocess

MENU = ['Uruchom scrcpy', 'Skanuj sieć Wi-Fi', 'Skanuj telefon przez ADB', 'Wyjście']

def run_command(command):
    """Uruchamia polecenie i zwraca jego output jako listę linii"""
    try:
        result = subprocess.run(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=15)
        output = result.stdout.splitlines()
    except Exception as e:
        output = [f'Błąd podczas wykonywania komendy: {e}']
    return output

def main(stdscr):
    curses.curs_set(0)
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)

    k = 0
    current_row = 0
    output_lines = ["Wybierz opcję z menu po lewej stronie."]

    while True:
        stdscr.clear()
        height, width = stdscr.getmaxyx()

        # Ustawiamy szerokość panelu menu
        menu_width = 30

        # Panel menu - lewy
        for idx, row in enumerate(MENU):
            x = 1
            y = idx + 1
            if idx == current_row:
                stdscr.attron(curses.color_pair(1))
                stdscr.addstr(y, x, row.ljust(menu_width - 2))
                stdscr.attroff(curses.color_pair(1))
            else:
                stdscr.addstr(y, x, row.ljust(menu_width - 2))

        # Rysujemy pionową linię oddzielającą panele
        for y in range(height):
            stdscr.addch(y, menu_width - 1, '|')

        # Panel output - prawy
        output_x = menu_width + 1
        output_width = width - menu_width - 2
        output_height = height - 2

        # Wyświetlamy output po prawej stronie, z ograniczeniem do wielkości okna
        for idx, line in enumerate(output_lines[:output_height]):
            stdscr.addstr(idx + 1, output_x, line[:output_width])

        # Instrukcja na dole
        stdscr.addstr(height - 1, 1, "Strzałki UP/DOWN - wybierz, ENTER - uruchom, q - wyjście")

        stdscr.refresh()

        k = stdscr.getch()

        if k == curses.KEY_UP and current_row > 0:
            current_row -= 1
        elif k == curses.KEY_DOWN and current_row < len(MENU) - 1:
            current_row += 1
        elif k == curses.KEY_ENTER or k in [10, 13]:
            if current_row == 0:
                # Uruchom scrcpy - tutaj musimy "wyjść" z curses żeby scrcpy działał
                curses.endwin()
                subprocess.run("scrcpy", shell=True)
                output_lines = ["scrcpy zakończone."]
                curses.doupdate()
            elif current_row == 1:
                output_lines = run_command("sudo iwlist wlan0 scan")
            elif current_row == 2:
                output_lines = run_command("adb devices")
            elif current_row == 3:
                break
        elif k in [ord('q'), ord('Q')]:
            break

if __name__ == "__main__":
    curses.wrapper(main)

