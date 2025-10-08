#!/bin/bash

MODULE_PATH="/root/kalidemon/modules/phone_scanner.py"
DEMON_PATH="/root/kalidemon/core/demon.py"

# Tworzymy katalog modules, jeśli nie istnieje
mkdir -p /root/kalidemon/modules

# Tworzymy plik phone_scanner.py
cat > "$MODULE_PATH" << 'EOF'
import os
import subprocess
import platform
from multiprocessing.dummy import Pool as ThreadPool

def ping_ip(ip):
    param = '-n' if platform.system().lower()=='windows' else '-c'
    command = ['ping', param, '1', ip]
    try:
        output = subprocess.check_output(command)
        return ip
    except subprocess.CalledProcessError:
        return None

def get_mac(ip):
    try:
        output = subprocess.check_output(['arp', '-n', ip]).decode()
        for line in output.split('\n'):
            if ip in line:
                parts = line.split()
                for p in parts:
                    if ':' in p and len(p) == 17:
                        return p.lower()
        return None
    except:
        return None

phone_ouis = [
    "00:1a:79",
    "ac:63:be",
    "f4:5c:89",
    "64:a0:34",
    "3c:5a:b4",
]

def is_phone_mac(mac):
    if mac is None:
        return False
    mac = mac.lower()
    for oui in phone_ouis:
        if mac.startswith(oui):
            return True
    return False

def scan_network(base_ip):
    ips = [f"{base_ip}.{i}" for i in range(1, 255)]
    pool = ThreadPool(50)
    alive_ips = pool.map(ping_ip, ips)
    pool.close()
    pool.join()

    phones = []
    for ip in filter(None, alive_ips):
        mac = get_mac(ip)
        if is_phone_mac(mac):
            phones.append((ip, mac))
    return phones

if __name__ == "__main__":
    base_ip = input("Podaj pierwsze 3 oktety sieci (np. 192.168.1): ").strip()
    print(f"Skanuję sieć {base_ip}.0/24 ...")
    phones = scan_network(base_ip)
    if phones:
        print("Znalezione telefony:")
        for ip, mac in phones:
            print(f"{ip} - {mac}")
    else:
        print("Nie znaleziono telefonów w sieci.")
EOF

# Dodajemy moduł do demon.py jeśli jeszcze nie ma
grep -q "'phone': 'modules/phone_scanner.py'" "$DEMON_PATH"
if [ $? -ne 0 ]; then
    sed -i "/^MODULES = {/a \    'phone': 'modules/phone_scanner.py'," "$DEMON_PATH"
    echo "[*] Dodano moduł 'phone' do core/demon.py"
else
    echo "[*] Moduł 'phone' już istnieje w core/demon.py"
fi

echo "[*] Instalacja zakończona. Uruchom: python3 core/demon.py i wpisz 'phone'"
