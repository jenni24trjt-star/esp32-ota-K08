import os
import time
import network
import urequests
import machine
from machine import Pin, PWM
from time import sleep

# ================= KONFIGURASI =================
NODE_ID = "NODE-01-K08"
SSID = "jennie"
PASSWORD = "hasugian22"

# Versi kode saat ini
CURRENT_VERSION = 5

# Link Raw GitHub
VERSION_URL = "https://raw.githubusercontent.com/jenni24trjt-star/esp32-ota-K08/main/version.txt"
CODE_URL = "https://raw.githubusercontent.com/jenni24trjt-star/esp32-ota-K08/main/main.py"

# Folder sementara (Staging) agar tidak menimpa main.py yang sedang berjalan
TEMP_DIR = "ota_update"
TEMP_FILE = TEMP_DIR + "/main_new.py"

# Konfigurasi Hardware
led = Pin(23, Pin.OUT)
buzzer = PWM(Pin(19))
buzzer.duty(0)
# ===============================================

def ensure_temp_dir():
    # Membuat folder 'ota_update' jika belum ada
    if TEMP_DIR not in os.listdir():
        os.mkdir(TEMP_DIR)

def connect_wifi():
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    if not wifi.isconnected():
        print("Menghubungkan ke WiFi...")
        wifi.connect(SSID, PASSWORD)
        timeout = 20
        while not wifi.isconnected() and timeout > 0:
            sleep(0.5)
            timeout -= 1
    return wifi.isconnected()

def check_ota_update():
    try:
        # Anti-cache agar perubahan di GitHub langsung terbaca detik itu juga
        anti_cache = "?t=" + str(time.ticks_ms())
        
        res_ver = urequests.get(VERSION_URL + anti_cache)
        if res_ver.status_code != 200:
            res_ver.close()
            return
        latest_version = int(res_ver.text.strip())
        res_ver.close()

        print(f"[OTA] Versi Lokal: {CURRENT_VERSION} | Versi Server: {latest_version}")

        if latest_version > CURRENT_VERSION:
            print("[OTA] Update ditemukan! Mengunduh ke folder sementara...")
            ensure_temp_dir()
            
            res_code = urequests.get(CODE_URL + anti_cache)
            if res_code.status_code == 200:
                new_code = res_code.text
                res_code.close()

                # 1. Simpan ke folder sementara dulu (aman dari korup)
                with open(TEMP_FILE, "w") as f:
                    f.write(new_code)
                print(f"[OTA] Berhasil disimpan di {TEMP_FILE}")

                # 2. Ganti main.py lama dengan file dari folder sementara
                if "main.py" in os.listdir():
                    os.remove("main.py")
                os.rename(TEMP_FILE, "main.py")
                print("[OTA] File utama diperbarui! Melakukan auto-reboot...")
                
                sleep(1)
                machine.reset()  # Otomatis restart & jalankan main.py baru tanpa Run manual
            else:
                res_code.close()
    except Exception as e:
        print("[OTA] Gagal mengecek update:", e)

def buzzer_on(freq=2000):
    buzzer.freq(freq)
    buzzer.duty(512)

def buzzer_off():
    buzzer.duty(0)

# ================= PROGRAM UTAMA =================
print("================================")
print("ESP32 REMOTE UPDATE SYSTEM")
print("Node:", NODE_ID)
print("================================")

if connect_wifi():
    print("WiFi Terhubung! IP:", network.WLAN(network.STA_IF).ifconfig()[0])
    check_ota_update()

counter = 0
while True:
    # --- BAGIAN PROGRAM YANG DIUBAH SAAT DEMO ---
    led.on()
   buzzer_on(2000)  # Ubah dari buzzer_off() menjadi buzzer_on(2000)
    print("LED ON - BUZZER ON (v5)")
    sleep(0.5)

    led.off()
    buzzer_off()
    print("LED OFF - BUZZER OFF")
    sleep(0.5)
    # --------------------------------------------

    # Cek update otomatis setiap 5 detik
    counter += 1
    if counter >= 5:
        counter = 0
        if connect_wifi():
            check_ota_update()
