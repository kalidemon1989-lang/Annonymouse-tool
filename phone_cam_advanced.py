import cv2
import subprocess
import threading
import requests
from requests.auth import HTTPBasicAuth
import time
import os

LOG_FILE = 'logs/phone_cam.log'

# Większa lista portów i endpointów, HTTP i RTSP
CAMERA_ENDPOINTS = [
    # HTTP MJPEG / video feeds
    (8080, '/video'),
    (8080, '/video_feed'),
    (4747, '/video'),
    (8000, '/video'),
    (8888, '/video'),
    (81, '/video'),
    (82, '/video'),
    # RTSP standardowe ścieżki (m.in. Hikvision, Xiaomi)
    (554, 'rtsp://{ip}:554/stream1'),
    (8554, 'rtsp://{ip}:8554/unicast'),
    (8554, 'rtsp://{ip}:8554/live'),
    (8554, 'rtsp://{ip}:8554/cam/realmonitor?channel=1&subtype=0'),
]

def log_access(ip, port, endpoint):
    os.makedirs('logs', exist_ok=True)
    with open(LOG_FILE, 'a') as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - Podgląd {ip}:{port}{endpoint}\n")

def ping_host(ip):
    try:
        result = subprocess.run(['ping', '-c', '1', '-W', '1', ip], stdout=subprocess.DEVNULL)
        return result.returncode == 0
    except Exception:
        return False

def check_camera_http(ip, port, endpoint, auth=None):
    url = f"http://{ip}:{port}{endpoint}"
    try:
        resp = requests.get(url, auth=auth, timeout=2, stream=True)
        content_type = resp.headers.get('Content-Type', '')
        if resp.status_code == 200 and ('video' in content_type or 'multipart' in content_type):
            return True
    except Exception:
        pass
    return False

def check_camera_rtsp(ip, port, url_template, auth=None):
    url = url_template.format(ip=ip)
    if auth:
        # RTSP z auth to bardziej złożone, trzeba w URL dodać user:pass@
        user_pass = f"{auth.username}:{auth.password}@"
        url = url.replace(f"rtsp://{ip}", f"rtsp://{user_pass}{ip}")
    # Próba otwarcia strumienia przez OpenCV
    cap = cv2.VideoCapture(url)
    if cap.isOpened():
        cap.release()
        return True
    return False

def scan_network(base_ip, auth=None):
    print(f"[+] Skanuję sieć {base_ip}.0/24 w poszukiwaniu kamer...")
    live_hosts = []
    for i in range(1, 255):
        ip = f"{base_ip}.{i}"
        if ping_host(ip):
            live_hosts.append(ip)

    cams_found = []
    for ip in live_hosts:
        # HTTP check
        for port, endpoint in CAMERA_ENDPOINTS:
            if isinstance(endpoint, str) and endpoint.startswith('rtsp://'):
                if check_camera_rtsp(ip, port, endpoint, auth):
                    cams_found.append((ip, port, endpoint))
                    print(f"[+] RTSP kamera: {ip}:{port} {endpoint}")
                    break
            else:
                if check_camera_http(ip, port, endpoint, auth):
                    cams_found.append((ip, port, endpoint))
                    print(f"[+] HTTP kamera: {ip}:{port}{endpoint}")
                    break
    return cams_found

def show_camera_stream(ip, port, endpoint, auth=None):
    if endpoint.startswith('rtsp://'):
        url = endpoint.format(ip=ip)
        if auth:
            user_pass = f"{auth.username}:{auth.password}@"
            url = url.replace(f"rtsp://{ip}", f"rtsp://{user_pass}{ip}")
    else:
        url = f"http://{ip}:{port}{endpoint}"
        if auth:
            user_pass = f"{auth.username}:{auth.password}@"
            url = f"http://{user_pass}{ip}:{port}{endpoint}"

    print(f"Łączenie ze strumieniem: {url}")

    cap = cv2.VideoCapture(url)

    if not cap.isOpened():
        print("[!] Nie udało się połączyć ze strumieniem kamery.")
        return

    log_access(ip, port, endpoint)
    print("Naciśnij 'q', aby zakończyć podgląd.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[!] Utracono połączenie ze strumieniem.")
            break

        cv2.imshow(f'Podgląd kamery {ip}:{port}', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

def main():
    base_ip = input("Podaj pierwsze 3 oktety sieci (np. 192.168.1): ").strip()
    auth_required = input("Czy kamera wymaga uwierzytelniania? (t/n): ").strip().lower() == 't'

    auth = None
    if auth_required:
        user = input("Podaj nazwę użytkownika: ")
        password = input("Podaj hasło: ")
        auth = HTTPBasicAuth(user, password)

    cams = scan_network(base_ip, auth)
    if not cams:
        print("Nie znaleziono kamer w sieci.")
        return

    print("\nZnalezione kamery:")
    for idx, (ip, port, endpoint) in enumerate(cams):
        print(f"{idx + 1}. {ip}:{port} {endpoint}")

    choice = input("Wybierz kamerę do podglądu (numer): ").strip()
    if not choice.isdigit() or int(choice) < 1 or int(choice) > len(cams):
        print("[!] Nieprawidłowy wybór.")
        return

    ip, port, endpoint = cams[int(choice) - 1]
    show_camera_stream(ip, port, endpoint, auth)

if __name__ == "__main__":
    main()
