---
name: video-lirik-dunia-3d
description: Kirim satu sound, jadi reel 3D dunia balok yang pas dengan ketukannya, konsep, kata, adegan, caption disiapkan. Pakai saat diminta video dari sound, video lirik, lyric edit, atau reel gaya balok ala Blender.
---

# Video lirik dunia 3D

Pengguna cukup mengirim satu sound. Kamu yang menyiapkan semuanya: konsep, kata, dunia, adegan, kamera, caption. Hasilnya satu video tegak 15 sampai 30 detik dengan 6 sampai 10 tempat berbeda, dan kata, potongan adegan, cahaya, serta kameranya bergerak bersama sound itu. Dunianya padat, kameranya terbang, menukik, dan berputar, potongan adegan jatuh di ketukan, dunia tersusun atau rontok balok demi balok, dan akhirnya membuka kejutan besar yang menyambung ke awal. Gambarnya dirender Blender sungguhan (paket `bpy`, mesin Cycles), bukan gambar datar.

## Mesinnya di mana

Panduan ini butuh berkas `buat.py`, `ide.py`, dan folder `lirik3d` di folder yang sama. Kalau ketiganya tidak ada di samping berkas ini, ambil dari repo: `git clone https://github.com/SkyScrapperR/MinecraftEdits`. Kalau tidak bisa diambil, minta pengguna mengirim foldernya. Jangan menulis mesin pengganti sendiri.

## Standar gambar, baca sebelum menulis

Ini yang membedakan reel ratusan ribu suka dari animasi balok biasa. `periksa` tidak menghitung semuanya, jadi cocokkan sendiri satu per satu di `kerja/lembar.png`.

1. **Tempat baru tiap 2 sampai 3 detik.** Dua puluh detik berarti 7 sampai 9 tempat, bukan 3 atau 4. Tiap tempat punya langit, warna, dan sudut kamera sendiri: dari atas, dari permukaan air, bawah laut, malam, gang sempit, padang.
2. **Dunia penuh.** Tidak boleh ada bidang kosong lebih dari sepertiga layar selain langit atau air. Tanah selalu ditumbuhi `rumput(...)` ratusan sampai ribuan rumpun dan bunga. Kampung berisi 10 rumah atau lebih, lampu gantung, warung, pohon, asap.
3. **Tiga lapis kedalaman.** Depan dekat dan kabur (bunga, lentera, tepi atap), tengah tajam (kata dan tokoh), belakang berkabut (rumah, bukit, matahari). Pakai `d.fokus(...)` di hampir semua adegan.
4. **Kamera bersudut.** Mulai jauh, rendah, atau tepat di atas, lalu terbang ke posisi baca dengan `miring` berubah 5 sampai 25 derajat. Jangan berdiri lurus di depan kata. Masuk dan keluar adegan dengan `d.sabet`.
5. **Teks DIBANGUN jadi bagian dunia, bukan papan melayang.** Ini pembeda terbesar dari animasi balok biasa. Jangan taruh kata mengambang di udara menghadap kamera. Bangun huruf sebagai benda di dunia: berdiri di permukaan (tanah, air, dermaga) seperti papan, rebah di tanah dengan `dongak=-90` (bagus untuk adegan dari atas), berdiri besar sebagai siluet di depan matahari, atau menempel di bangunan. Pakai `muncul='ada'` atau `'rakit'` supaya huruf tampak sudah terpasang lalu disingkap gerak kamera, bukan mengetik di udara. Beri huruf BAHAN dunia lewat `blok`: `'batu_gelap'` (siluet di depan cahaya terang), `'emas'`, `'papan'`/`'kayu'`, `'es'`, `'bata'`, atau `'cahaya'` dan warna menyala untuk malam, bukan warna polos. GANTI bahan dan `huruf` tiap adegan (padat, gempal, tebal, serif, dan satu kata `'miring'` seperti tulisan tangan), supaya terasa seperti tipografi lirik yang digarap. Kata kunci mengisi kira-kira 35 sampai 55% lebar layar dan harus terbaca utuh sekilas di layar ponsel: jangan tertutup tokoh atau kata lain, dan beri `tepi` atau warna kontras kalau latarnya seramai atau seterang hurufnya (huruf gelap di depan matahari putih, huruf terang di malam). Kata kecil di atasnya memakai `huruf='piksel'`.
6. **Cahaya berani.** Matahari rendah di belakang kata, atau malam gelap dengan lampu hangat. Terang dan gelap harus jauh berbeda antar adegan.
7. **Satu perubahan balok demi balok** dengan `rontok`: dunia tersusun dari langit atau runtuh tepat di ledakan sound.
8. **Kejutan ukuran di adegan terakhir.** Kamera mundur jauh dan dunia tadi ternyata bagian dari sesuatu yang jauh lebih besar.

## Aturan yang tidak boleh dilanggar

1. **Jangan mengganti mesin.** Kalau render terasa lama, itu wajar dan berjalan di latar belakang. Jangan pernah menggantinya dengan Pillow, matplotlib, HTML, atau gambar 2D. Kalau `siap` gagal, laporkan pesan galatnya apa adanya lalu berhenti.
2. **Idenya harus baru.** Folder ini sengaja tidak berisi naskah jadi untuk ditiru. Potongan di bawah hanya menunjukkan cara menulis perintah, bukan ide. Jangan memakai isi potongan itu (kata, tempat, tokoh, urutannya).
3. **Teksnya ditentukan pengguna.** Kalau pengguna mengirim teks, atau memintanya disalin utuh, salin persis kata demi kata dan beri kredit lagu di caption seperti di PROMPT-MULAI. Jangan membuang kata sambung (does, the, it's, 'cause, you), jangan memparafrase, jangan mengubah angka waktu. Kalau pengguna belum mengirim teks, baru pakai kalimat pengguna, puisi yang kamu tulis untuk mereka, pantun, atau karya lama yang bebas hak cipta — dan untuk lagu berhak cipta tulis kalimat baru dengan rasa yang sama.
4. **Jangan meniru tokoh atau gim yang ada.** Semua blok, tokoh, dan huruf di sini rancangan sendiri. Jangan menulis nama atau logo gim di video.
5. **Jangan melempar pekerjaan balik.** Pengguna sudah mengirim sound, jadi jangan bertanya konsep, warna, atau kata. Putuskan sendiri, ceritakan dalam dua kalimat, kirim pratinjau, lalu teruskan ke render penuh kecuali mereka minta berubah. Bertanya hanya kalau sound tidak terbaca, atau kalau itu suara mereka sendiri dan kata-katanya tidak bisa dikenali.

## Urutan kerja

```
python buat.py siap                 # sekali saja, memasang Blender sekitar 430 MB
python buat.py dengar sound.mp3     # peta sound, rangka naskah, 5 kartu ide
#   tulis naskah.py
python buat.py periksa              # ulangi sampai LULUS, lalu LIHAT kerja/lembar.png
python buat.py coba                 # pratinjau bergerak dengan sound, beberapa menit
python buat.py status               # pantau
python buat.py video                # video jadi 1080x1920, bisa dilanjutkan kalau terputus
```

Sound boleh mp3, wav, m4a, ogg, atau video mp4 dan mov. Tanpa sound: pakai `python buat.py ide "tema"`, tulis lama adegan sendiri `@film.adegan(5)`, musiknya dibuat otomatis.

`periksa pagi` hanya memeriksa adegan bernama pagi. `lihat pagi 2.5` membuat satu gambar mutu penuh. `blend pagi` menyimpan berkas yang bisa dibuka di Blender. Hanya adegan yang berubah yang dirender ulang. Simpan episode lama sebagai `naskah-judul.py`, lalu jalankan dengan `--naskah naskah-judul.py`.

## Langkah 0: dengarkan sound

`dengar` menghitung dan mencetak:
- **Bagian yang dipakai.** Sound sampai 35 detik dipakai utuh. Yang lebih panjang dipilihkan sekitar 22 detik yang memuat kenaikan terbesar. Ganti dengan `--dari 42 --lama 20`.
- **Ketukan dan potongan adegan.** Batas adegan jatuh di awal birama. Ganti jumlahnya dengan `--adegan 5`.
- **Hentakan** tiap adegan: detik tempat kata mendarat.
- **Bentuk:** di detik berapa sound naik paling besar. Perubahan dunia terbesar WAJIB jatuh di sana.
- **Ucapan:** di detik mana terdengar suara orang, dan kata-katanya bila pengenal kata terpasang.

**Lagunya hanya ada di reel atau pustaka musik?** Jangan mengunduh atau merekamnya. Tonton videonya, catat detik tiap kata jatuh dan tiap tempat berganti (ulangi dua kali, pakai rata-ratanya), lalu buat petanya: `python buat.py ketuk lagu --lama 30 --potong 3.1,5.4,9.9 --kata .35,1.75,2.15 --ledakan 13.4`. Videonya jadi tanpa suara dengan panjang yang sama, dan pengguna memasang lagunya lewat "Gunakan audio" di reel itu. Ambil waktunya saja: tempat, kata, dan ceritanya harus baru.

Yang tidak bisa diketahui: judul lagu, arti lagu, alat musik satu per satu, dan suasana hati yang pasti. Mayor atau minor hanya kira-kira. Tempo kadang terbaca dua kali atau setengahnya, potongannya tetap pas. Jangan mengaku mendengar lebih dari ini.

**Kata di layar.** Kalau pengguna sudah mengirim teks, tulis persis apa adanya dan taruh tepat saat kata itu diucapkan — jangan diganti kata lain. Kalau belum, tulis kalimat baru yang serasa; jangan menyalin kata-kata lagu berhak cipta.

## Langkah 1: ide

Mulai dari soundnya, bukan dari pemandangan. Jawab empat hal ini dulu:
1. Bunyi ini mirip suara benda apa? Benda itu bisa jadi dunianya.
2. Apa yang ditahan sebelum ledakan, dan apa yang lepas sesudahnya? Dunia sebelum dan sesudah harus berlawanan: beku lalu hidup, gelap lalu terang, kosong lalu penuh, kecil lalu raksasa.
3. Siapa yang mengalaminya, dan benda apa yang ia bawa dari awal sampai akhir?
4. Bagaimana detik terakhir kembali ke detik pertama?

Lalu tulis 6 ide pendek dengan bantuan kartu. Tiga di antaranya harus memakai benda sehari-hari dengan ukuran yang salah. Buang ide yang tempatnya, bendanya, atau kejutannya pernah dipakai di `naskah-*.py`. Beri nilai 1 sampai 5 untuk empat hal, pilih yang tertinggi, dan ceritakan pilihanmu ke pengguna dalam dua kalimat:

- **Satu detik pertama:** apakah gambarnya aneh atau indah sampai orang berhenti menggulir?
- **Kata menyatu:** apakah tempat kata itu punya arti? Kata "dalam" di dasar laut lebih kuat daripada "dalam" yang melayang.
- **Perubahan besar:** apakah ada satu momen dunia berubah di depan mata, tepat di ledakan sound (atau sekitar dua pertiga video kalau soundnya rata)?
- **Penutup:** apakah akhirnya membuat awal terasa berbeda ketika video berulang?

Ide biasa: empat pemandangan bagus berjajar. Ide kuat: satu benda atau satu tokoh dibawa dari awal sampai akhir, dan artinya berubah.

**Kalau soundnya lagu yang dinyanyikan, ceritanya WAJIB mengikuti isi lagu itu,** bukan cerita lain yang hanya pas ketukannya. Bagi lagu per kalimat nyanyian. Untuk tiap kalimat tulis: kejadian apa yang diceritakan, gambarnya apa di dunia balok, lalu kata yang dipakai — kalau pengguna mengirim teksnya, tulis persis; kalau tidak, tulis kata barumu sendiri yang rasanya sama. Kata muncul satu per satu tepat saat vokal masuk, seperti tipografi lirik. Jangan menerjemahkannya kata demi kata. Kalau arti lagunya tidak kamu ketahui, tanya pengguna satu kalimat: lagu ini tentang apa?

## Langkah 2: susunan

- Teks 10 sampai 18 kata (lagu yang padat boleh sampai 30), dibagi ke 6 sampai 10 adegan, tiap adegan 2 sampai 3,5 detik dan paling banyak 3 kata. Kalau pengguna mengirim teks, teks itu yang memimpin: satu baris lirik dipecah mengikuti tarikan vokal di sound, potong di jeda napas, bukan di hitungan kata. Batas 3 kata per adegan tidak berlaku kalau barisnya lebih panjang. Yang wajib: tidak ada satu kata pun yang hilang, dibuang, atau diganti, dan tiap kata mendarat tepat saat diucapkan.
- Satu kata kunci per adegan dibuat besar (`huruf='padat'`). Kata pengantar (lewat, selalu, di) kecil di atasnya (`huruf='piksel'`), mendarat satu ketuk lebih dulu.
- Jumlah dan lama adegan ikut peta sound. Tiap kata mendarat di salah satu `d.hentakan`, beri jarak sedikitnya satu ketuk antar kata, dan sisakan 1 detik untuk membaca kata terakhir.
- Tiap adegan memakai langit dan warna yang berbeda jauh dari adegan sebelumnya.
- Ada benda bergerak di setiap adegan selain kamera: perahu melaju, burung lewat, tokoh berjalan, asap naik.
- Buat satu fungsi tempat utama (misalnya `def kampung(d): ...`) di atas naskah lalu pakai lagi di 2 sampai 4 adegan dengan jam, cuaca, dan sudut kamera berbeda. Ini cara termurah untuk dunia yang padat.

## Langkah 3: menulis naskah.py

```python
from lirik3d import *
film = Film('Judul', suara='sound.mp3')      # peta dari `dengar` dibaca sendiri

@film.adegan()             # kosong = lama ikut sound
def nama_adegan(d):
    d.langit('siang')
    d.tanah(lambda x, y: round(2 * d.bising(x, y, 20)), (-20, 20), (-10, 40), atas='rumput')
    d.kata('KATA', (0, 8, 3), blok='bata_putih', tepi='#3a2413', muncul='naik', tepat=d.hentakan[0])
    d.kamera((0, (0, -14, 5), (0, 8, 4)), (d.detik, (3, -11, 4), (0, 8, 5)))
```

Sumbu: x ke kanan, y menjauh dari kamera, z ke atas. Satu satuan satu balok. `hadap=0` berarti menghadap kamera (arah -y). `math` sudah tersedia. `d.rng` adalah pengacak yang tetap, misalnya `d.rng.uniform(-9, 9)`.

**Film:** `rasio` 9:16, 4:5, 1:1, 16:9. `hentak` 0 sampai 1 = kuatnya sentakan kamera di tiap ketukan, bawaan 0.6. Tanpa sound: `Film('Judul', nada=dict(kunci='D', suasana='hangat', tempo=80, ramai=.6))`, `suasana` sendu, hangat, tegang, ajaib, riang.

**Bergerak bersama sound:**
- `d.hentakan` daftar detik terkuat di adegan ini, `d.ketuk` semua ketukan. `tepat=d.hentakan[1]` membuat kata mendarat persis di sana.
- `d.denyut(dasar, puncak, apa)` angka yang mengikuti sound. `apa`: 'bas' (berdenyut di bas), 'energi' (keras pelannya), 'ketuk'. Pasang di mana saja: `rumah(d).gerak('nyala', d.denyut(.3, 1.7))`, `.gerak('besar', d.denyut(1, 1.08))`, `d.lampu(0, 0, 5, kunci=d.denyut(.4, 2))`.
- Tokoh melompat mengikuti ketukan: `for q in d.ketuk[::2]: t.lompat(q)`.
- `d.ledakan` detik ledakan dihitung dari awal adegan ini (bisa negatif atau lebih dari `d.detik`).
- Pakai denyut di sedikitnya dua benda per adegan, dan jauh lebih kuat sesudah ledakan daripada sebelumnya.

**Langit:** `d.langit('senja')`. Pilihan: emas (sore keemasan), cerah, senja, fajar, siang, malam, biru, badai, laut (bawah air), angkasa. Berganti waktu: `d.langit('siang', ke='malam', dari=1, sampai=3)`. Ubah bagian: `matahari=(tinggi, arah)`, `awan=(banyak 0..1, warna terang, warna gelap)`, `bintang`, `kuat`, `kabut=(warna, padat)`.

**Tanah dan air:** `d.tanah(fungsi_tinggi, (x0, x1), (y0, y1), atas, isi)`, fungsi boleh mengembalikan None untuk lubang. `d.air(z, warna, ombak)`. Musim menyapu dunia: beri `atas2='salju_tanah', sapu=(pusat x, y, z)`, lalu `.gerak('musim', [(1, 0), (3, 60, 'masuk')])`; angkanya jarak sapuan dalam balok.

**Kata:** `d.kata(teks, (x, y, z), blok, huruf, tepi, muncul, tepat=detik mendarat, ...)`, atau `mulai=` detik mulai bergerak
- Kosongkan `tinggi`: ukurannya dihitung supaya selebar `pas` layar (0.8 bawaan, 0.45 untuk kata kecil).
- `huruf`: padat (tinggi rapat, untuk kata kunci), piksel (kotak bersih, untuk kata kecil), gempal (bulat tebal, bagus dilihat dari atas), tebal, serif, miring. Kalau `tinggi` diisi, itu tinggi huruf besar dalam balok.
- `blok` boleh daftar warna dari atas ke bawah: `blok=('#ffe071', '#ffb03a', '#f7702f')`. `sisi='#a83426'` warna samping huruf, `tebal=4` ketebalannya.
- `muncul`: naik, jatuh, rakit (balok huruf terbang masuk), susun, nyala, ketik, ada. `hilang=('rontok', detik)`, juga buyar, tenggelam, padam, ciut.
- Beberapa baris selebar sama: `d.tumpuk(['BARIS SATU', 'DUA'], (x, y, z), lebar=12, tepat=[d.ketuk[1], d.hentakan[0]], huruf='padat', blok=..., tepi=...)`.
- `tepi='#3a2413'` memberi garis luar. Hampir selalu pakai, warnanya berlawanan dengan latar.
- Kata di tanah atau meja: naikkan z sekitar 0.7 supaya ekor huruf g dan y tidak tenggelam.
- `nyala` membuat huruf sudah tampak gelap sejak awal. Kalau katanya harus jadi kejutan, pakai naik, jatuh, atau susun.
- `hadap`, `dongak=-90` rebah di tanah, `lengkung=20` melengkung, `terang=.3` bercahaya sendiri di tempat gelap. `baca=detik` bila kata boleh tertutup sesudah detik itu.

**Kamera:** `d.kamera((detik, posisi, titik lihat, {fov, miring}), ...)`, 3 sampai 5 kunci, lengkung dihaluskan sendiri. Layar tegak itu sempit: lebar pandang kira-kira 0,6 kali jarak. Jaga kata di 7% sampai 80% tinggi layar, sisanya tertutup tombol Instagram.

`miring` memutar layar, `lanjut=1` membuat kamera masih melaju di kunci pertama atau terakhir. Pola yang hampir selalu berhasil untuk adegan 2,4 detik: kunci 0 jauh atau tinggi dengan `miring` besar, kunci 1,1 posisi baca, kunci akhir bergeser 3 sampai 5 balok ke samping dengan `lanjut=1`.

**Blur kedalaman:** `d.fokus((x, y, z), .1)`, titik yang tajam dan lebar lensa. .08 halus, .2 kuat. Untuk benda besar yang jauh jangan dipakai.

**Sambungan antar adegan,** pilih satu untuk tiap pasangan, termasuk adegan terakhir ke adegan pertama:
- **Potong di ketukan, pilihan utama:** `d.sabet(masuk='kiri', keluar='kanan')`. Kamera menyabet cepat di ujung adegan, dan adegan berikutnya mulai dengan sabetan searah. Arah: kiri, kanan, atas, bawah, putar. Pasangkan `keluar` satu adegan dengan `masuk` yang sama di adegan berikutnya.
- **Lewat benda sewarna:** `d.keluar_ubin((x, y, z), 'jendela', besar=1)` di adegan lama, `d.masuk_ubin((x, y, z), 'jendela', besar=1)` di adegan baru, dengan blok yang sama. Kamera masuk sampai ubin memenuhi layar, lalu keluar dari ubin serupa di tempat lain. Letakkan tepat di muka balok yang menghadap kamera, dengan ukuran sama persis dengan balok itu. Ubinnya hanya tampak di sekitar saat perpindahan.
- **Lewat gambar:** `d.masuk_bingkai((x, y, z), tinggi)` di adegan baru. Gambar terakhir adegan lama tampil sebagai foto, layar, atau lukisan di dunia baru, dan kamera terus mundur. Ini yang paling mengejutkan.
- **Lewat warna:** `d.tutup('#ffffff', [(4.6, 0), (5, 1)])` lalu adegan baru `d.tutup('#ffffff', [(0, 1), (.4, 0)])`. Cocok untuk masuk air atau menembus awan.
- Mata tokoh: `d.masuk_ubin(t.mata(x, y, z), '#2a2030', besar=.111, lama=.35)`, tokohnya `diam=True`.

**Gerak:** semua benda punya `.di(x, y, z)`, `.putar(hadap, dongak, miring)`, `.gerak(apa, kunci)`. `apa`: lokasi, putar (dongak, miring, hadap), besar, nyala, terang, musim. `kunci`: `[(detik, nilai, laju)]` atau fungsi `lambda t: ...`. Laju: halus, masuk, keluar, pegas, pantul, lurus, tahan.

**Rontok dan tersusun:** benda apa pun bisa terurai balok demi balok. `b.rontok([(1, 1), (1.8, 0, 'keluar')], arah=(0, 0, 14), sebar=9, urut=(0, 0, 1))`: kunci 1 = berserakan, 0 = utuh, jadi contoh ini tersusun dari langit. Balik angkanya untuk runtuh. `arah` ke mana balok pergi, `sebar` keacakannya, `urut` arah gelombangnya. Untuk satu kampung, beri tiap rumah waktu mulai yang sedikit berbeda menurut jaraknya dari kamera.

**Mengisi dunia, wajib dipakai:**
- `rumput(d, (x0, x1), (y0, y1), 1500, tinggi, tolak, bunga=('#ffd23c', '#ffffff'), n_bunga=300)`: padang bergoyang. `tinggi` angka atau fungsi (x, y), biasanya tinggi tanah + 1. `tolak(x, y)` True di tempat yang harus kosong (jalan, rumah, depan kamera).
- `tabur(d, [benda1, benda2], titik(d, (x0, x1), (y0, y1), 400, tinggi, tolak), (besar_min, besar_max), putar, angin)`: ribuan salinan benda apa saja tanpa berat (karang, lilin, batu, payung).
- `lampion(d, dari, ke)` rentang lampu, `asap(d, x, y, z)`, `pagar(d, dari, ke)`, `dermaga(d, panjang)`, `riak(d, x, y, z)` buih di belakang perahu, `surya(d, x, y, z, jari, warna, kuat)` matahari raksasa sebagai benda, taruh jauh di belakang kata.
- Air: `d.air(z, warna, ombak, kilap, dangkal=((x, y), (rx, ry), '#38c3bb'))`, dangkal = air jernih di sekitar pulau.

**Kaca, pasir, dan dunia mini:** `bejana(d, [(jari, z), ...])` kaca bening hasil putaran (toples, gelas, bola salju), dunia di dalamnya tetap terlihat. `guyur(d, x, y, z_atas, z_bawah, jari)` aliran butiran yang terus jatuh. `miniatur(d, lambda: kampung(d), besar=1/50, poros=(0, 0, 0))` menjadikan seluruh dunia satu benda yang bisa diletakkan di meja, diputar, atau digenggam; lampu untuknya ditaruh di luar. `d.air([(0, 0), (2, 0), (3.6, -14)], ...)` laut yang surut atau pasang pada detik tertentu.

**Bangunan dan makhluk rinci (balok setengah):** griya(d, l, p, lantai, dinding, atap, bentuk='pelana|limas|tumpang|datar', panggung) dengan `.cerobong` dan `.atas`, l dan p dihitung dalam setengah balok; warung(d, (warna1, warna2)), jukung(d, warna, garis, layar), nyiur(d, tinggi), rimbun(d, tinggi, daun, r), kerbau(d), penyu(d, jari) raksasa yang punggungnya bisa ditempati (sudah dipakai di video contoh, jangan dipakai lagi sebagai kejutan). `griya` jauh lebih bagus daripada `rumah`.

**Benda jadi:** pohon(d, 'bulat|sakura|cemara|kelapa|kering', tinggi), bunga(d, warna), ilalang(d), rumah(d, lebar, dalam, tinggi, dinding, atap=), mercusuar(d), berkas(d, dari, panjang, lebar), kincir(d), perahu(d), sampan(d), lentera(d, tiang), jembatan(d, panjang), awan(d), gunung(d, jari, tinggi), bulan(d, jari, sabit), ikan(d, warna), paus(d), karang(d, 'kipas|tabung|otak|rumput', blok), gedung(d, lebar, dalam, tinggi), burung(d), partikel(d, 'salju|hujan|gelembung|kunang|kelopak|bara|debu|meteor', jumlah, pusat, luas), jauhkan luasnya sedikitnya 4 balok dari kamera. Banyak salinan yang diam: `p = pohon(d); p.salin(x, y, z, hadap, besar)`.

**Benda sendiri, ini yang membuat videomu beda:** `b = d.benda('nama', skala=1)`, lalu `b.kotak((x0,y0,z0), (x1,y1,z1), 'papan', rongga=False)`, `b.bola((x,y,z), jari, blok)`, `b.blok(x, y, z, blok)`. Balok kecil untuk detail: `skala=1/8`. Bangun paling sedikit satu benda khusus per video dari nol. Bagian yang bergerak sendiri: `d.benda('pintu', induk=b)`.

**Blok:** plester, plester_kuning, plester_merah, plester_biru, papan_hijau, papan_biru, jalan, jalan_bata, batu_lumut, lumut, sawah, air_sawah, daun_muda, bunga_merah, bunga_putih, batang_nyiur, rumput, rumput_kering, rumput_malam, salju_tanah, tanah, lumpur, batu, batu_gelap, kerikil, pasir, pasir_senja, salju, es, es_tua, papan, papan_gelap, papan_merah, papan_putih, kayu, kayu_putih, bata, bata_batu, bata_putih, bata_ungu, genteng, genteng_biru, genteng_ungu, jerami, daun, daun_tua, daun_emas, daun_merah, daun_malam, sakura, wol, wol_merah, wol_kuning, wol_biru, wol_hitam, wol_jingga, kain, emas, besi, karang_merah, karang_kuning, karang_ungu, karang_biru, karang_pink, rumput_laut, kaca, arang. Menyala: jendela, lampu, cahaya, cahaya_biru, cahaya_pink, lava, bulan, neon_hijau. Warna bebas `'#e8a13c'`, menyala `'#e8a13c*3'`.

**Tokoh:** `t = Tokoh(d, kulit, rambut, gaya, baju, celana, sepatu, syal, topi).di(x, y, z, hadap)`. `gaya`: pendek, panjang, kuncir, keriting, kerudung. `topi`: caping, kupluk, atau warna. Gerak: `t.jalan((detik, (x,y,z)), ...)`, `t.lambai(dari, sampai)`, `t.lompat(detik)`, `t.duduk()`, `t.angkat('ka', sudut, detik)`, `t.tengok((detik, (dongak, 0, hadap)), ...)`, `t.pegang(benda)`, `t.membeku(dari, sampai)`. Simpan ciri tokoh di satu `dict` supaya sama di semua adegan.

**Cahaya dan suara:** `d.lampu(x, y, z, warna, kuat)`, tambahkan di dekat kata dan tokoh pada adegan gelap. `d.suara('laut', 'angin', 'bawah_air', 'hujan', 'jangkrik', 'burung', 'api')`. Bunyi ini dan musik buatan hanya dipakai kalau tidak ada sound dari pengguna. Sound pengguna dipasang utuh tanpa tambahan.

## Pola adegan 2,4 detik yang terbukti terbaca

Angka ini sudah lolos `periksa`. Ganti tempat, benda, kata, dan warnanya dengan milikmu, jangan memakai urutan yang sama di dua video. `T = d.ketuk[1]`, `H = d.hentakan[0]`.

- **Dari atas, tulisan rebah.** Kata `(0, 7.4, .35)` dan `(0, -10.6, .35)`, `dongak=-90, huruf='gempal'`, lebar 15 lewat `d.tumpuk`. Kamera `(0, (5, -2, 10), (0, 5, 0), dict(fov=64, miring=26)), (.85, (1.4, -8, 26.5), (0, -.9, 0), dict(fov=62, miring=8)), (2.42, (-.6, -9, 30), (0, -1.4, 0), dict(fov=60, miring=-4, lanjut=1))`. Benda yang bergerak lewat di antara dua kata.
- **Siluet di depan matahari.** `d.langit('emas', matahari=(4.5, 0), cakram=(0, 0), silau=.5)`, `surya(d, 0, 160, 30, 40, '#ffc36e', 5)`, air di z=0. Kata gelap `blok='#3a1c34', sisi='#ff9a52*1.2'` bertumpuk di y=14, tinggi 5.6 dan 6.6. Kamera rendah `(0, (-8, -9, 1.2), (-2, 12, 6), miring -7)`, `(1.1, (0, -14, 2.4), (0, 14, 7.4))`, `(2.38, (8.5, -9.5, 1.3), (.4, 14, 8), miring 9)`. Tutup dengan `hilang=('rontok', 1.85)`.
- **Gang di antara rumah.** Rumah berhadapan di x = -7 dan 7, jalan selebar 3 di tengah. Kata harus muat di celahnya: `huruf='padat'`, tinggi 1.7 sampai 2.3, berdiri 4 balok di atas jalan dan 3 sampai 4 balok di depan muka rumah terdekat. Kamera 9 sampai 11 balok di depan kata, fov 66 sampai 70. Tokoh di bawah kata, lampu jalan di kiri dan kanan.
- **Padang.** Kata berdiri di y=9 (tinggi 7) dan y=9.4 di atasnya (piksel, tinggi 2.6), tokoh berjalan menyamping di y=-5, rumput dari y=-13 sampai 4 dengan kelebatan lebih jarang di depan kamera, rumah dan pohon di y=12 sampai 45. Kamera `(-10, -15, 3.2)` ke `(-4, -16, 3.6)` ke `(6.5, -15, 6)`, fov 63.
- **Mundur raksasa untuk penutup.** Kunci 0 di antara benda kecil (10 balok dari tanah), kunci .5 setinggi 50, kunci 1.3 setinggi 150, lalu melayang pelan. Kata terakhir mendarat di detik 1.2 dengan lebar 78, `dongak=-90`. Tanpa `d.fokus`, kabut hampir nol.
- **Keluar dari dalam benda.** Dunia skala penuh di dalam `bejana`, kata di depan kamera, lalu kunci berikutnya 0,7 detik kemudian mundur ke jarak 490 (kunci sebelumnya `tegas=1` supaya jalurnya tidak melambung). Meja `skala=14`, wajah tokoh `besar=120` mengintip dari belakang. Jam pasir sudah dipakai di video contoh, cari benda lain.
- **Ledakan.** Adegan sebelumnya ditutup putih `d.tutup('#fff1cf', [(2.2, 0), (2.37, 1, 'masuk')])`, adegan ledakan dibuka `[(0, 1), (.22, 0)]`, lalu semua bangunan `rontok` terbalik dari detik .02 selama .75 detik, kamera mundur cepat dari fov 86 ke 68.

## Langkah 4: periksa dengan mata

`periksa` menghitung keterbacaan, tetapi tidak menilai keindahan. Buka `kerja/lembar.png` dan jawab dengan jujur:

- Apakah tokoh atau benda utama terlihat utuh, tidak terpotong tepi?
- Apakah ada kata menindih kata lain?
- Bandingkan dengan delapan butir Standar gambar di atas. Butir mana yang paling lemah? Baiki itu dulu.
- Apakah ada bidang kosong yang besar? Isi dengan rumput, tabur, rumah, atau majukan kamera.
- Apakah tiap baris terlihat seperti tempat yang berbeda sama sekali?
- Apakah gambar kedua (sekitar detik 1) sudah membuat penasaran?
- Apakah adegan sebelum dan sesudah ledakan terlihat seperti dua dunia yang berlawanan?

Periksa per adegan (`periksa nama`) supaya cepat. Baiki paling sedikit dua putaran walau hasilnya LULUS, lalu `coba`, dan lihat geraknya.

## Langkah 5: serahkan

Kirim sekaligus dalam satu pesan, siap unggah:
1. Video jadi.
2. Gambar sampul: `lihat` di detik kata terbesar paling jelas.
3. Caption: satu kalimat rasa, satu pertanyaan yang mudah dijawab, 4 sampai 5 tagar.
4. Kalau soundnya lagu orang lain: sebutkan detik mulai yang dipakai (tercetak di `dengar`), supaya mereka bisa memilih bagian yang sama di pustaka musik Instagram dan mengecilkan suara asli video. Itu lebih aman daripada mengunggah lagunya langsung.
5. Bagian terlemah menurutmu, terus terang. Kamu tidak bisa mendengar, jadi kecocokan sound berasal dari hitungan.

## Kalau macet

- `siap` gagal di pemasangan: perlu Python 3.13. `siap` mencoba mengunduhnya sendiri lewat uv. Tanpa internet tidak bisa.
- Komputer lambat: `python buat.py video cepat` memakan kira-kira setengah waktu dan sedikit lebih lembut. Dunia padat memakan sekitar 10 detik per gambar di komputer 4 inti, jadi 20 detik video perlu 80 sampai 100 menit. Itu wajar, jangan mengosongkan dunianya supaya cepat. Bisa juga video lebih pendek. Jangan menurunkan jadi 2D.
- Kata terlalu gelap: `terang=.3`, blok yang menyala, atau `d.lampu` di depannya.
- Ketukan terasa salah: ulangi `dengar` dengan `--dari` sedikit berbeda, atau `--adegan` lain. Sesudah `dengar` diulang, `periksa` juga harus diulang.
- Pengenal kata tidak tersedia: butuh unduhan model sekitar 460 MB dari internet. Tanpa itu semua yang lain tetap jalan.
- Huruf besar terlalu lebar: `padat` 4 huruf muat tinggi 5, 6 huruf tinggi 3,7, 8 huruf tinggi 2,4 untuk kamera sejauh 20 balok.
- Kamera masuk tanah atau layar hitam: dua kunci berjauhan membuat jalurnya melambung. Naikkan z, atau beri `tegas=1` di kunci sebelum lompatan.
- Kata tertutup: naikkan z, atau majukan y supaya di depan benda.
