import pydirectinput
import time

# Waktu 5 detik untuk beralih ke jendela browser dan klik layar game
print("Klik layar game di menu Jeda dalam 5 detik...")
time.sleep(5)

# Ubah range(5) jika ingin mengulang cheat beberapa kali
for i in range(20):
    pydirectinput.write('uangkaget', interval=0)
    print(f"Cheat ke-{i+1} dikirim")
    time.sleep(0)
