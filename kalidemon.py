#!/usr/bin/env python3
import readline
import subprocess
import shlex
import os
import atexit

# Plik historii poleceń
histfile = os.path.expanduser("~/.kalidemon_history")
try:
    readline.read_history_file(histfile)
except FileNotFoundError:
    pass
atexit.register(readline.write_history_file, histfile)

# Lista dostępnych komend
commands = [
    'adb devices',
    'adb shell',
    'adb pull /sdcard/DCIM/ ./zdjecia',
    'adb logcat -d > logs.txt',
    'nmap -sV 192.168.1.1',
    'nmap -Pn -T4 -A 192.168.0.100',
    'nmap --script vuln 192.168.0.5',
    'iwlist wlan0 scan',
    'iwconfig wlan0',
    'iw wlan0 info',
    'scrcpy',
    'scrcpy --bit-rate 2M',
    'scrcpy --turn-screen-off',
    'exit',
    'help'
]

def completer(text, state):
    options = [cmd for cmd in commands if cmd.startswith(text)]
    if state < len(options):
        return options[state]
    else:
        return None

# Ustawienie funkcji autouzupełniania
readline.set_completer(completer)
readline.parse_and_bind('tab: complete')

def main():
    print("KALIDEMON - Terminalowe narzędzie z autouzupełnianiem komend.")
    print("Wpisz 'help' aby zobaczyć dostępne komendy. 'exit' aby zakończyć.\n")

    while True:
        try:
            user_input = input('> ').strip()
            if not user_input:
                continue
            if user_input == 'exit':
                print("Zakończono.")
                break
            elif user_input == 'help':
                print("\nDostępne komendy:")
                for cmd in commands:
                    print(f"  {cmd}")
                print()
                continue
            else:
                subprocess.run(shlex.split(user_input))
        except (EOFError, KeyboardInterrupt):
            print("\nZakończono.")
            break
        except Exception as e:
            print(f"Błąd podczas wykonywania komendy: {e}")

if __name__ == '__main__':
    main()

