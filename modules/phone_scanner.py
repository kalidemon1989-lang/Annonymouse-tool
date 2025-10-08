import os
import subprocess
import platform
from multiprocessing.dummy import Pool as ThreadPool

def ping_ip(ip):
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', ip]
    try:
        subprocess.check_output(command, stderr=subprocess.DEVNULL)
        return ip
    except subprocess.CalledProcessError:
        return None

def get_mac(ip):
    try:
        output = subprocess.check_output(['arp', '-n', ip]).decode()
        for line in output.split('\n'):
            if ip in line:
                parts = line.split()
                return parts[2] if len(parts) >= 3 else "Brak MAC"
    except Exception:
        return "Brak MAC"

def scan():
    print("[*] Rozpoczynanie skanowania urządzeń w sieci...")

    base_ip = "192.168.0."  # Zmień na swoją podsieć, np. 192.168.1. lub 10.0.0.
    ip_list = [f"{base_ip}{i}" for i in range(1, 255)]

    pool = ThreadPool(100)
    alive_ips = pool.map(ping_ip, ip_list)
    pool.close()
    pool.join()

    alive_ips = [ip for ip in alive_ips if ip]
    print(f"[*] Wykryto {len(alive_ips)} aktywnych urządzeń:")
    
    for ip in alive_ips:
        mac = get_mac(ip)
        print(f" - IP: {ip} | MAC: {mac}")

    print("[*] Skanowanie zakończone.")
