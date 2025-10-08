import shutil

REQUIRED_BINARIES = [
    "nmap", "aircrack-ng", "masscan", "adb", "scrcpy",
    "macchanger", "tor", "ffmpeg", "tshark", "msfconsole"
]

REQUIRED_PY_PACKAGES = [
    "openai", "requests", "rich"
]

def check_binaries():
    missing = []
    for binary in REQUIRED_BINARIES:
        if shutil.which(binary) is None:
            missing.append(binary)
    return missing

def check_python_packages():
    missing = []
    for pkg in REQUIRED_PY_PACKAGES:
        try:
            __import__(pkg)
        except ImportError:
            missing.append(pkg)
    return missing

def print_status():
    print("[+] Sprawdzam binarki...")
    for b in REQUIRED_BINARIES:
        print(f"  - {b}: {'OK' if shutil.which(b) else 'BRAK'}")

    print("[+] Sprawdzam paczki Python...")
    for p in REQUIRED_PY_PACKAGES:
        try:
            __import__(p)
            print(f"  - {p}: OK")
        except ImportError:
            print(f"  - {p}: BRAK")

if __name__ == "__main__":
    print_status()
