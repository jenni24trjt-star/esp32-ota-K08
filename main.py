import network
import urequests
import machine
from machine import Pin, PWM
from time import sleep

# ================= KONFIGURASI =================
NODE_ID = "NODE-01-KAMPAR"
SSID = "jennie"
PASSWORD = "hasugian22"

# Versi kode saat ini di ESP32
CURRENT_VERSION = 5

# Link Raw GitHub Anda
VERSION_URL = "https://raw.githubusercontent.com/jenni24trjt-star/esp32-ota-K08/main/version.txt"
CODE_URL = "https://raw.githubusercontent.com/jenni24trjt-star/esp32-ota-K08/main/main.py"

# Konfigurasi Hardware
led = Pin(23, Pin.OUT)

# Gunakan PWM agar Buzzer Aktif MAUPUN Pasif pasti berbunyi
buzzer = PWM(Pin(19))
buzzer.duty(0)  # Matikan buzzer di awal
# ===============================================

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
    if wifi.isconnected():
        print("WiFi Terhubung! IP:", wifi.ifconfig()[0])
        return True
    else:
        print("WiFi Gagal Terhubung!")
        return False

def check_ota_update():
    print("Mengecek pembaruan OTA dari server...")
    try:
        # 1. Cek nomor versi di server
        res_ver = urequests.get(VERSION_URL)
        latest_version = int(res_ver.text.strip())
        res_ver.close()

        print(f"Versi Lokal: {CURRENT_VERSION} | Versi Server: {latest_version}")

        # 2. Jika versi server lebih baru, unduh main.py baru
        if latest_version > CURRENT_VERSION:
            print("Update ditemukan! Mengunduh kode baru...")
            res_code = urequests.get(CODE_URL)
            if res_code.status_code == 200:
                with open("main.py", "w") as f:
                    f.write(res_code.text)
                res_code.close()
                print("Update berhasil! Restart ESP32 dalam 2 detik...")
                sleep(2)
                machine.reset()  # Restart otomatis menjalankan kode baru
            res_code.close()
        else:
            print("Firmware sudah versi terbaru.")
    except Exception as e:
        print("Gagal mengecek OTA:", e)

def buzzer_on(freq=2000):
    buzzer.freq(freq)
    buzzer.duty(512)  # Siklus kerja 50% (nyala)

def buzzer_off():
    buzzer.duty(0)    # Mati

# ================= PROGRAM UTAMA =================
print("================================")
print("ESP32 REMOTE UPDATE SYSTEM")
print("Node:", NODE_ID)
print("================================")

if connect_wifi():
    check_ota_update()

counter = 0
while True:
    # --- BAGIAN INI YANG NANTI DIUBAH SAAT DEMO OTA ---
    led.on()
    buzzer_on(2000)  # Buzzer dinyalakan pada Versi 2
    print("LED ON - BUZZER ON (Versi 2)")
    sleep(0.5)

    led.off()
    buzzer_off()
    print("LED OFF - BUZZER OFF")
    sleep(0.5)
    # -------------------------------------------------

    # Cek update OTA setiap 15 detik tanpa perlu restart manual
    counter += 1
    if counter >= 15:
        counter = 0
        if connect_wifi():
            check_ota_update()
