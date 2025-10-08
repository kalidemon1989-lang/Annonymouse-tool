# /root/kalidemon/integrations/adb_integration.py

import subprocess

def adb_devices():
    """Zwraca listę podłączonych urządzeń adb."""
    try:
        output = subprocess.check_output(['adb', 'devices'], encoding='utf-8')
        lines = output.strip().split('\n')[1:]  # pomiń nagłówek
        devices = [line.split()[0] for line in lines if 'device' in line]
        return devices
    except Exception as e:
        return f"Błąd adb_devices: {e}"

def adb_shell_command(device_id, command):
    """Wykonuje polecenie shell na urządzeniu adb."""
    try:
        output = subprocess.check_output(['adb', '-s', device_id, 'shell', command], encoding='utf-8')
        return output.strip()
    except Exception as e:
        return f"Błąd adb_shell_command: {e}"
)
