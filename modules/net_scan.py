#!/usr/bin/env python3

import subprocess
import platform
import socket

def ping(host):
    param = '-n' if platform.system().lower()=='windows' else '-c'
    command = ['ping', param, '1', host]
    try:
        output = subprocess.check_output(command, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def scan_network(network_prefix):
    print(f"Skanuję sieć {network_prefix}.0/24 ...")
    active_hosts = []
    for i in range(1, 255):
        ip = f"{network_prefix}.{i}"
        if ping(ip):
            try:
                hostname = socket.gethostbyaddr(ip)[0]
            except socket.herror:
                hostname = "Nieznany host"
            active_hosts.append((ip, hostname))
            print(f"Aktywny host: {ip} ({hostname})")
    if not active_hosts:
        print("Nie znaleziono aktywnych hostów w sieci.")
    else:
        print(f"Znaleziono {len(active_hosts)} aktywnych hostów.")

def main():
    network_prefix = input("Podaj pierwsze 3 oktety sieci (np. 192.168.1): ").strip()
    scan_network(network_prefix)
    input("Naciśnij Enter, aby zakończyć...")

if __name__ == "__main__":
    main()

