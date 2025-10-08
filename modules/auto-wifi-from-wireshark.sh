t#!/bin/bash

WATCH_DIR="$HOME/captures"
WORDLIST="/usr/share/wordlists/rockyou.txt"

mkdir -p "$WATCH_DIR"

echo "[*] 🔍 Nasłuchuję katalogu: $WATCH_DIR"
echo "[*] 📥 Oczekuję na nowe pliki *.pcapng (z Wiresharka)..."

inotifywait -m -e close_write --format "%w%f" "$WATCH_DIR" | while read FILE
do
    if [[ "$FILE" == *.pcapng ]]; then
        echo -e "\n[+] 📡 Wykryto nowy plik: $FILE"

        BASENAME=$(basename "$FILE" .pcapng)
        OUT22000="$WATCH_DIR/$BASENAME.22000"
        LOGFILE="$WATCH_DIR/${BASENAME}_log.txt"

        echo "[*] 🔧 Konwertuję do .22000 przez hcxpcapngtool..."
        hcxpcapngtool -o "$OUT22000" -T "$LOGFILE" "$FILE"

        if [[ ! -s "$OUT22000" ]]; then
            echo "[!] ❌ Brak handshake w pliku. Log: $LOGFILE"
            continue
        fi

        echo "[✓] ✅ Handshake wykryty. Uruchamiam hashcat..."
        hashcat -m 22000 "$OUT22000" "$WORDLIST" --force --status

        echo "[*] 🔍 Sprawdzam wynik..."
        hashcat --show -m 22000 "$OUT22000"
        echo "[✓] 🎉 Gotowe! Plik: $BASENAME"
    fi
done

