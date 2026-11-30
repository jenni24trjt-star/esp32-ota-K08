import os
import network
import urequests
import machine
from machine import Pin, PWM
from time import sleep

# ================= KONFIGURASI =================
NODE_ID = "NODE-01-K08"
SSID = "jennie"
PASSWORD = "hasugian22"

# Naikkan angka ini SETIAP KALI mengubah kode di GitHub!
CURRENT_VERSION = 4

# Menggunakan GitHub API (Real-time tanpa delay cache Raw GitHub)
VERSION_URL = "https://api.github.com/repos/jenni24trjt-star/esp32-ota-K08/contents/version.txt"
CODE_URL = "https://api.github.com/repos/jenni24trjt-star/esp32-ota-K08/contents/main.py"

HEADERS = {
    "User-Agent": "ESP32-OTA-Client",
    "Accept": "application/vnd.github.v3.raw",
    "Cache-Control": "no-cache"
}

# Folder sementara (Staging)
TEMP_DIR = "ota_update"
TEMP_FILE = TEMP_DIR + "/main_new.py"

# Konfigurasi Hardware
led = Pin(23, Pin.OUT)
buzzer = PWM(Pin(19))
buzzer.duty(0)
# ===============================================

def ensure_temp_dir():
    if TEMP_DIR not in os.listdir():
        os.mkdir(TEMP_DIR)

def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    if not wifi.isconnected():
        wifi.connect(SSID, PASSWORD)
        timeout = 20
        while not wifi.isconnected() and timeout > 0:
            sleep(0.5)
            timeout -= 1
    return wifi.isconnected()

def check_ota_update():
    try:
        res_ver = urequests.get(VERSION_URL, headers=HEADERS)
        if res_ver.status_code != 200:
            print("[OTA] Gagal cek versi, status:", res_ver.status_code)
            res_ver.close()
            return
        latest_version = int(res_ver.text.strip())
        res_ver.close()

        print(f"[OTA] Lokal: v{CURRENT_VERSION} | GitHub: v{latest_version}")

        if latest_version > CURRENT_VERSION:
            print("[OTA] Versi baru ditemukan! Mengunduh ke folder sementara...")
            ensure_temp_dir()
            
            res_code = urequests.get(CODE_URL, headers=HEADERS)
            if res_code.status_code == 200:
                new_code = res_code.text
                res_code.close()

                # 1. Simpan ke folder sementara dulu
                with open(TEMP_FILE, "w") as f:
                    f.write(new_code)

                # 2. Pindahkan ke main.py utama
                if "main.py" in os.listdir():
                    os.remove("main.py")
                os.rename(TEMP_FILE, "main.py")
                
                print("[OTA] Sukses! Auto-reboot dalam 1 detik...")
                sleep(1)
                machine.reset()
            else:
                res_code.close()
    except Exception as e:
        print("[OTA] Error:", e)

def buzzer_on(freq=2000):
    buzzer.freq(freq)
    buzzer.duty(512)

def buzzer_off():
    buzzer.duty(0)

# ================= PROGRAM UTAMA =================
print("================================")
print("ESP32 OTA SYSTEM -", NODE_ID)
print("================================")

if connect_wifi():
    print("WiFi Terhubung! IP:", network.WLAN(network.STA_IF).ifconfig()[0])
    check_ota_update()

counter = 0
while True:
    # --- UBAH BAGIAN INI SAAT DEMO ---
    led.on()
    buzzer_off()  # v1: buzzer mati
    print("LED ON - BUZZER OFF (v1)")
    sleep(0.5)

    led.off()
    buzzer_off()
    print("LED OFF - BUZZER OFF")
    sleep(0.5)
    # ---------------------------------

    # Cek update tiap 5 siklus
    counter += 1
    if counter >= 5:
        counter = 0
        if connect_wifi():
            check_ota_update()
