# /root/kalidemon/integrations/scrcpy_integration.py

import subprocess

def start_scrcpy():
    """Uruchamia scrcpy i zwraca status."""
    try:
        subprocess.Popen(['scrcpy'])
        return "scrcpy uruchomione"
    except FileNotFoundError:
        return "scrcpy nie jest zainstalowane lub nie znalezione"
    except Exception as e:
        return f"Błąd start_scrcpy: {e}"

