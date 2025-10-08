import subprocess
import psutil
import os

def is_camera_active():
    """
    Sprawdza, czy w systemie działa proces wykorzystujący kamerę (np. ffmpeg, vlc, scrcpy).
    """
    for proc in psutil.process_iter(['name', 'cmdline']):
        try:
            name = proc.info['name'].lower() if proc.info['name'] else ''
            cmdline = ' '.join(proc.info['cmdline']).lower() if proc.info['cmdline'] else ''
            camera_procs = ['ffmpeg', 'vlc', 'gst-launch', 'scrcpy', 'cheese']
            if any(x in name for x in camera_procs):
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

def list_video_devices():
    """
    Zwraca listę dostępnych urządzeń video (kamery).
    """
    try:
        output = subprocess.check_output(['v4l2-ctl', '--list-devices'], text=True)
        return output
    except Exception as e:
        return f"Błąd podczas listowania urządzeń video: {e}"

def start_camera_stream(device='/dev/video0', output='/tmp/camera_stream.mkv'):
    """
    Uruchamia strumień z kamery za pomocą ffmpeg.
    """
    try:
        # Sprawdź czy urządzenie istnieje
        if not os.path.exists(device):
            return f"Urządzenie {device} nie istnieje."

        # Uruchom ffmpeg w tle - zapis do pliku output
        subprocess.Popen([
            'ffmpeg',
            '-f', 'v4l2',
            '-i', device,
            '-c:v', 'libx264',
            '-preset', 'ultrafast',
            '-tune', 'zerolatency',
            output
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as e:
        return f"Błąd podczas uruchamiania kamery: {e}"

def stop_camera_stream():
    """
    Zabija procesy ffmpeg, które mogą odpowiadać za strumień kamery.
    """
    killed = False
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'] == 'ffmpeg':
                proc.kill()
                killed = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return killed

def monitor_network_streams(interface='wlan0'):
    """
    (Prosty) przykład monitorowania ruchu sieciowego pod kątem aktywności strumieniowej RTSP, HTTP.
    Wymaga tshark (wireshark cli) i odpowiednich uprawnień.
    """
    try:
        cmd = ['tshark', '-i', interface, '-Y', 'rtsp or http', '-a', 'duration:10', '-T', 'fields', '-e', 'ip.src', '-e', 'ip.dst', '-e', 'http.host', '-e', 'rtsp.request.method']
        output = subprocess.check_output(cmd, text=True, timeout=12)
        if output.strip() == '':
            return "Brak aktywnych strumieni RTSP/HTTP."
        else:
            return output.strip()
    except subprocess.TimeoutExpired:
        return "Monitorowanie sieci zakończone."
    except Exception as e:
        return f"Błąd monitorowania sieci: {e}"

