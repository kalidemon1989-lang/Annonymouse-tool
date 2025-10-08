import subprocess
import psutil

def is_camera_active():
    # Sprawdzenie procesów związanych z kamerą (np. 'ffmpeg', 'vlc', 'gst-launch', 'scrcpy')
    for proc in psutil.process_iter(['name', 'cmdline']):
        try:
            if proc.info['name'] and any(x in proc.info['name'].lower() for x in ['ffmpeg', 'vlc', 'gst-launch', 'scrcpy']):
                return True
            # Można dodać więcej warunków, np. sprawdzenie argumentów
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False

def list_video_devices():
    # Wypisz dostępne urządzenia kamery (Linux)
    try:
        output = subprocess.check_output(['v4l2-ctl', '--list-devices'], text=True)
        return output
    except Exception as e:
        return f"Błąd: {e}"

def start_camera_stream(device='/dev/video0', output='output.mkv'):
    # Prosty start strumienia z kamery przez ffmpeg
    try:
        subprocess.Popen(['ffmpeg', '-f', 'v4l2', '-i', device, '-c:v', 'libx264', '-preset', 'ultrafast', output])
        return True
    except Exception as e:
        return f"Błąd: {e}"

def stop_camera_stream():
    # Zabij proces ffmpeg (lub inny używany)
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'] == 'ffmpeg':
                proc.kill()
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False
