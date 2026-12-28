# Video lirik dunia 3D

Kirim satu sound, dapat reel tegak 3D bergaya balok: konsep, kata, dunia, adegan, kamera, dan caption disiapkan AI. Gambarnya dirender Blender (paket `bpy`, mesin Cycles).

## Cara pakai

1. Berikan isi `PROMPT-MULAI.txt` ke AI yang bisa menjalankan perintah di komputer.
2. Lampirkan soundnya.

AI akan membaca `SKILL.md`, lalu menjalankan `buat.py`:

```
python buat.py siap      # pasang Blender, sekitar 430 MB, sekali saja
python buat.py dengar NAMA-SOUND.mp3
python buat.py periksa   # cek naskah.py yang ditulis AI
python buat.py coba      # pratinjau
python buat.py video     # render penuh, bisa satu jam atau lebih
```

## Isi

- `SKILL.md`: panduan lengkap untuk AI
- `PROMPT-MULAI.txt`: pesan siap tempel
- `buat.py`, `ide.py`: perintah utama
- `lirik3d/`: mesin dunia, huruf, tokoh, suara, dan render

Tidak ada lagu atau lirik di repo ini. Pakai sound milikmu sendiri atau pasang lagunya dari pustaka musik saat mengunggah.
