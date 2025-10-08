import os
import sys
import importlib.util

# Ustalona ścieżka bazowa do katalogu kalidemon
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Mapowanie nazw komend na ścieżki do modułów
MODULES = {
    'phone': 'modules/phone_scanner.py',
    'wifi': 'modules/wifi_buster.py',
    'scan': 'modules/net_scan.py',
    'shells': 'modules/reverse_shells.py',
    'stealth': 'modules/stealth.py',
    'ai': 'modules/ai_assist.py',
    'phone_cam': 'modules/phone_cam_advanced.py',
}

# Funkcja do ładowania modułu z pliku .py
def load_module(path):
    if not os.path.exists(path):
        print(f"❌ Plik modułu nie istnieje: {path}")
        return None
    try:
        spec = importlib.util.spec_from_file_location("mod", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception as e:
        print(f"❌ Błąd przy ładowaniu modułu: {e}")
        return None

# Główna funkcja CLI
def main():
    print("🧠 kalidemon - Pentesting Intelligence Core")
    print("------------------endy: help, exit")
        elif cmd in MODULES:
            mod_path = os.path.join(BASE_DIR, MODULES[cmd])
            mod = load_module(mod_path)
            if mod:
                if hasattr(mod, "main"):
                    try:
                        mod.main()
                    except Exception as e:
                        print(f"❌ Błąd w module '{cmd}': {e}")
                else:
                    print(f"❌ Moduł '{cmd}' nie ma funkcji main()")
        else:
            print(f"❓ Nieznana komenda lub moduł: '{cmd}'")
--------------------------")
    print("Type 'help' to list available modules.")
    print("Type 'exit' to quit.")
    while True:
        cmd = input("kalidemon> ").strip().lower()
        if cmd == 'exit':
            print("Do widzenia!")
            break
        elif cmd == 'help':
            print("Dostępne moduły:", ", ".join(MODULES.keys()))
            print("Dostępne kom
if __name__ == "__main__":
    main()

