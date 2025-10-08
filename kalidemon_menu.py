import curses
import subprocess
import threading
import queue
import time

def run_process(cmd, output_queue):
    """Uruchamia proces i wysyła output linia po linii do kolejki"""
    try:
        proc = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in proc.stdout:
            output_queue.put(line.rstrip())
        proc.wait()
    except Exception as e:
        output_queue.put(f"Error: {e}")

def main(stdscr):
    curses.curs_set(1)
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_CYAN)
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLACK)

    menu = ['scrcpy', 'iwlist wlan0 scan', 'adb devices', 'Clear terminal', 'Exit']
    current_row = 0
    input_str = ""
    output_lines = []
    output_queue = queue.Queue()
    process_thread = None

    # Podział ekranu
    height, width = stdscr.getmaxyx()
    menu_width = 30
    term_width = width - menu_width - 1
    term_height = height - 3  # zostawiamy 3 linie na input i info

    stdscr.nodelay(True)

    while True:
        stdscr.clear()

        # Rysowanie menu
        for idx, item in enumerate(menu):
            x = 1
            y = idx + 1
            if idx == current_row:
                stdscr.attron(curses.color_pair(1))
                stdscr.addstr(y, x, item.ljust(menu_width - 2))
                stdscr.attroff(curses.color_pair(1))
            else:
                stdscr.addstr(y, x, item.ljust(menu_width - 2))
        # Separator
        for y in range(height):
            stdscr.addch(y, menu_width, '|')

        # Rysowanie terminala (output)
        term_y = 1
        for line in output_lines[-term_height:]:
            stdscr.addstr(term_y, menu_width + 2, line[:term_width - 1])
            term_y += 1

        # Rysowanie input
        stdscr.attron(curses.color_pair(2))
        stdscr.addstr(height - 2, menu_width + 2, "> " + input_str)
        stdscr.attroff(curses.color_pair(2))

        stdscr.addstr(height - 1, menu_width + 2, "ENTER - wyślij komendę, strzałki - menu, q - wyjście")

        stdscr.refresh()

        # Pobierz znak
        try:
            key = stdscr.get_wch()
        except curses.error:
            key = None

        # Obsługa klawiszy menu
        if key in ['q', 'Q']:
            break
        elif key == curses.KEY_UP:
            current_row = (current_row - 1) % len(menu)
        elif key == curses.KEY_DOWN:
            current_row = (current_row + 1) % len(menu)
        elif key == '\n':
            # ENTER - wykonaj komendę z input_str albo z menu
            cmd = input_str.strip()
            if cmd == "":
                # jeśli pusty input, wpisz komendę z menu do inputa
                if menu[current_row] == "Exit":
                    break
                elif menu[current_row] == "Clear terminal":
                    output_lines = []
                else:
                    input_str = menu[current_row] + " "
            else:
                # Uruchom komendę w osobnym wątku, żeby nie blokować UI
                if process_thread and process_thread.is_alive():
                    output_lines.append("Trwa już proces, poczekaj...")
                else:
                    output_lines.append(f"$ {cmd}")
                    output_queue.queue.clear()
                    process_thread = threading.Thread(target=run_process, args=(cmd, output_queue))
                    process_thread.daemon = True
                    process_thread.start()
                input_str = ""
        elif key == curses.KEY_BACKSPACE or key == '\b' or key == '\x7f':
            input_str = input_str[:-1]
        elif isinstance(key, str) and len(key) == 1:
            input_str += key

        # Pobierz output z kolejki
        while not output_queue.empty():
            line = output_queue.get()
            output_lines.append(line)

        # Limit output do 1000 linii
        if len(output_lines) > 1000:
            output_lines = output_lines[-1000:]

        time.sleep(0.05)


if __name__ == "__main__":
    curses.wrapper(main)

