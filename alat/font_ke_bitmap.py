"""Bakar fon TTF/OTF/WOFF2 jadi gaya huruf lirik3d.

python3 alat/font_ke_bitmap.py <berkas-fon> <nama-gaya> [berat]
Contoh: python3 alat/font_ke_bitmap.py ~/Poppins-ExtraBold.ttf poppins

Menambah/menimpa satu kunci di HURUF (lirik3d/huruf.py), tinggi huruf besar
tetap 20 piksel seperti gaya bawaan, jadi dipakai lewat huruf='<nama-gaya>'.
"""
import base64
import json
import re
import sys
import zlib

from PIL import Image, ImageDraw, ImageFont

CAP = 20        # tinggi huruf besar, sama dengan CAP bawaan dunia.py
TURUN = 6       # ruang untuk ekor g, y, p
H = CAP + TURUN
CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!&',-.?"
AMBANG = 110


def glif(fon, ch):
    """Satu huruf -> (lebar, y0, 'hex,hex,...') mengikuti format bawaan."""
    kanvas = Image.new("L", (int(fon.getlength(ch)) + 4, H), 0)
    ImageDraw.Draw(kanvas).text((0, CAP), ch, font=fon, fill=255, anchor="ls")
    kotak = kanvas.getbbox()
    if not kotak:
        return [int(fon.getlength(ch)), 20 - H, ""]
    kanvas = kanvas.crop((0, 0, max(kotak[2], 1), H))
    w, px = kanvas.size
    baris = []
    for y in range(px):
        bit = 0
        for x in range(w):
            if kanvas.getpixel((x, y)) >= AMBANG:
                bit |= 1 << (w - 1 - x)
        baris.append(format(bit, "x") if bit else "0")
    return [w, CAP - px, ",".join(baris)]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    berkas, nama = sys.argv[1], sys.argv[2]
    berat = sys.argv[3] if len(sys.argv) > 3 else None

    # ukuran 100 dulu, lalu perkecil sampai tinggi huruf besar = CAP
    fon = ImageFont.truetype(berkas, 100)
    if berat and hasattr(fon, "set_variation_by_name"):
        fon.set_variation_by_name(berat)
    atas, bawah = fon.getbbox("H")[1], fon.getbbox("H")[3]
    ukuran = round(100 * CAP / (bawah - atas))
    fon = ImageFont.truetype(berkas, ukuran)
    if berat and hasattr(fon, "set_variation_by_name"):
        fon.set_variation_by_name(berat)

    baru = {ch: glif(fon, ch) for ch in CHARS}

    jalan = "lirik3d/huruf.py"
    isi = open(jalan).read()
    blob = re.search(r'DATA="""(.*?)"""', isi, re.S).group(1)
    semua = json.loads(zlib.decompress(base64.b85decode(blob)))
    semua[nama] = baru
    baru_blob = base64.b85encode(zlib.compress(json.dumps(semua, separators=(",", ":")).encode(), 9)).decode()
    open(jalan, "w").write(isi.replace(blob, baru_blob))
    print(f"gaya '{nama}' ditambahkan: {len(baru)} huruf, ukuran fon {ukuran}px, "
          f"{len(semua)} gaya total")


if __name__ == "__main__":
    main()
