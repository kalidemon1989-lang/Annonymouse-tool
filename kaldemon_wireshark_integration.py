#!/usr/bin/env python3
"""
KaliDemon — Wireshark integration (prototyp)
Uruchom z aktywowanym venv: source ~/kalidemon/venv/bin/activate
Potem: python3 kaldemon_wireshark_integration.py --watch
"""
import os, sys, subprocess, json, shutil
from pathlib import Path
from datetime import datetime
from threading import Thread

# optional imports (require venv)
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except Exception:
    Observer = None

try:
    import magic
except Exception:
    magic = None

HOME = Path.home()
CAP_DIR = HOME / 'kalidemon' / 'captures'
OUT_DIR = HOME / 'kalidemon' / 'extracted'
LOG_FILE = HOME / 'kalidemon' / 'kaldemon.log'
WORDLIST = HOME / 'kalidemon' / 'profiled_wifi_wordlist.txt'

CAP_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

def log(msg):
    ts = datetime.now().isoformat(sep=' ', timespec='seconds')
    line = f"[{ts}] {msg}"
    print(line)
    with open(LOG_FILE, 'a') as f:
        f.write(line + '\n')

def check_tool(name):
    return shutil.which(name) is not None

def check_tools():
    required = ['tshark','capinfos','file','git']
    missing = [t for t in required if not check_tool(t)]
    if missing:
        log(f"Brakuje narzędzi: {', '.join(missing)}. Zainstaluj je przed uruchomieniem.")
        return False
    return True

def analyze_capture(pcap: Path):
    meta = {'file': str(pcap), 'analyzed_at': datetime.now().isoformat()}
    try:
        out = subprocess.check_output(['capinfos','-A','-e','-u','-g','-y', str(pcap)], stderr=subprocess.DEVNULL, text=True)
        meta['capinfos'] = out
    except Exception as e:
        meta['capinfos_error'] = str(e)
    try:
        proto = subprocess.check_output(['tshark','-r',str(pcap),'-q','-z','io,phs'], text=True, stderr=subprocess.DEVNULL)
        meta['protocols'] = proto
    except Exception as e:
        meta['protocols_error'] = str(e)
    return meta

def export_http_objects(pcap: Path, dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    cmd = ['tshark','-r',str(pcap),'--export-objects','http,'+str(dest)]
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def classify_objects(dest: Path):
    results = []
    if not dest.exists():
        return results
    for f in sorted(dest.iterdir()):
        if f.is_file():
            mime = 'unknown'
            try:
                if magic:
                    mime = magic.from_file(str(f), mime=True)
                else:
                    mime = subprocess.check_output(['file','-b','--mime-type',str(f)], text=True).strip()
            except Exception:
                pass
            results.append({'path':str(f),'mime':mime,'size':f.stat().st_size})
    return results

def detect_wpa_handshake(pcap: Path):
    try:
        out = subprocess.check_output(['tshark','-r',str(pcap),'-Y','eapol','-T','fields','-e','frame.number'], text=True)
        frames = [l for l in out.splitlines() if l.strip()]
        if frames:
            return True, frames[:10]
    except Exception:
        pass
    return False, []

def convert_pcap_to_22000(pcap: Path, dest_dir: Path):
    dest_dir.mkdir(parents=True, exist_ok=True)
    if check_tool('hcxpcapngtool'):
        out_path = dest_dir / (pcap.stem + '.22000')
        cmd = ['hcxpcapngtool','-o',str(out_path),str(pcap)]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return out_path
        except Exception:
            pass
    if check_tool('cap2hccapx'):
        out_path = dest_dir / (pcap.stem + '.hccapx')
        cmd = ['cap2hccapx', str(pcap), str(out_path)]
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return out_path
        except Exception:
            pass
    return None

def run_hashcat_on_file(hashfile: Path, wordlist: Path):
    if not check_tool('hashcat'):
        log('hashcat nie jest zainstalowany.')
        return False
    if not wordlist.exists():
        log(f'Brak wordlisty: {wordlist}')
        return False
    mode = '22000' if str(hashfile).endswith('.22000') else '2500'
    cmd = ['hashcat','-m', '22000' if mode=='22000' else '2500','-a','0',str(hashfile),str(wordlist),'--force']
    log('Uruchamiam hashcat (polecenie): ' + ' '.join(cmd))
    subprocess.Popen(cmd)
    return True

def ensure_git_repo(path: Path):
    repo = path
    if not (repo / '.git').exists():
        subprocess.run(['git','init'], cwd=str(repo))
        log('Zainicjalizowano repozytorium git w ' + str(repo))
    return True

def git_add_commit_push(path: Path, message: str = 'kaldemon: update'):
    try:
        ensure_git_repo(path)
        subprocess.run(['git','add','.'], cwd=str(path))
        subprocess.run(['git','commit','-m',message], cwd=str(path))
        return True
    except Exception as e:
        log('Git error: ' + str(e))
        return False

def process_pcap(pcap: Path):
    log(f"Processing {pcap}")
    meta = analyze_capture(pcap)
    p_out = OUT_DIR / pcap.stem
    p_out.mkdir(parents=True, exist_ok=True)
    exported = export_http_objects(pcap, p_out)
    meta['exported_http'] = exported
    classified = classify_objects(p_out)
    meta['classified'] = classified
    has_handshake, frames = detect_wpa_handshake(pcap)
    meta['wpa_handshake'] = has_handshake
    if has_handshake:
        log('Wykryto EAPOL frames — możliwy handshake. Konwertuję...')
        hashfile = convert_pcap_to_22000(pcap, p_out)
        meta['hashfile'] = str(hashfile) if hashfile else None
        if hashfile and False:
            run_hashcat_on_file(hashfile, WORDLIST)
    with open(p_out / 'metadata.json', 'w') as f:
        json.dump(meta, f, indent=2)
    git_add_commit_push(OUT_DIR, message=f'Processed {pcap.name}')
    log(f'Zakończono: {pcap.name}')
    return meta

class CaptureHandler(FileSystemEventHandler):
    def on_created(self, event):
        p = Path(event.src_path)
        if p.suffix in ('.pcap', '.pcapng'):
    def _delayed(p):
        import time
        time.sleep(1)
        process_pcap(p)

    Thread(target=_delayed, args=(p,)).start()


def watch_loop():
    if Observer is None:
        log('watchdog nie jest zainstalowany. Uruchom bez --watch lub zainstaluj watchdog.')
        return
    ev = CaptureHandler()
    obs = Observer()
    obs.schedule(ev, str(CAP_DIR), recursive=False)
    obs.start()
    log('Watcher uruchomiony, obserwuję katalog: ' + str(CAP_DIR))
    try:
        while True:
            import time
            time.sleep(1)
    except KeyboardInterrupt:
        obs.stop()
    obs.join()

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', action='store_true', help='Monitoruj katalog captures i przetwarzaj nowe pliki')
    parser.add_argument('--once', metavar='PCAP', help='Przetwórz pojedynczy plik .pcap/.pcapng')
    parser.add_argument('--autohash', action='store_true', help='Włącz AUTO_RUN_HASHCAT')
    parser.add_argument('--autogit', action='store_true', help='Włącz AUTO_PUSH_GIT')
    args = parser.parse_args()
    global AUTO_RUN_HASHCAT, AUTO_PUSH_GIT
    if args.autohash:
        AUTO_RUN_HASHCAT = True
    if args.autogit:
        AUTO_PUSH_GIT = False
    if not check_tools():
        sys.exit(1)
    if args.once:
        p = Path(args.once)
        if not p.exists():
            log('Plik nie istnieje: ' + str(p))
            sys.exit(1)
        process_pcap(p)
        return
    if args.watch:
        watch_loop()
        return
    parser.print_help()

if __name__ == '__main__':
    main()
