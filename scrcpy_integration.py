import subprocess

def start_scrcpy():
    try:
        subprocess.Popen(["scrcpy"])
        return "scrcpy uruchomione"
    except Exception as e:
        return str(e)
