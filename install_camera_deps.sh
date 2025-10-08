#!/bin/bash
echo "[*] Aktualizacja pakietów i instalacja bibliotek..."

apt-get update && apt-get upgrade -y

echo "[*] Instalacja pip i zależności Pythona..."
apt-get install -y python3-pip ffmpeg libsm6 libxext6 libxrender-dev

echo "[*] Instalacja OpenCV i ONVIF..."
pip3 install opencv-python onvif-zeep requests numpy

echo "[*] Instalacja zakończona. Możesz teraz uruchomić moduł kamer."

