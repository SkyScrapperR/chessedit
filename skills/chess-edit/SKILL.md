---
name: chess-edit
description: Membuat video chess edit tegak 9:16 kelas sinema dari partai atau posisi catur, papan datar yang bangun menjadi dunia 3D, langkah diperiksa kebenarannya, kamera dan hantaman ikut ketukan lagu. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur.
---

# Chess edit

Pengguna cukup memberi satu dari ini: partai (PGN, FEN, tautan), sound, tema, atau hanya "buatkan chess edit". Kamu yang menyiapkan cerita, dunia, kata, kamera, bunyi, dan caption. Hasilnya satu video tegak 15 sampai 35 detik yang membuat orang berhenti menggulir, menonton ulang, lalu menulis komentar.

Mesinnya ada di folder ini (`buat.py` dan `mesin/`). Ia menggambar 3D sungguhan lewat OpenGL, jalan di kartu grafis laptop biasa, Windows, Mac, atau Linux, tanpa Blender dan tanpa browser.

## Aturan yang tidak boleh dilanggar

1. **Catur harus benar.** Penonton catur memeriksa. Semua posisi dan langkah lewat `Partai(...)`, yang menolak langkah tidak sah. "Mat dalam 2" hanya ditulis kalau `python buat.py catur` mencetak TERBUKTI. Nama pemain, tahun, dan kota hanya ditulis kalau kamu membacanya di sumber. Tanda !!, ?!, ?? harus punya dasar: `python buat.py nilai` atau ulasan partai yang kamu baca.
2. **Jangan mengganti mesin.** Render yang lama itu wajar dan bisa dilanjutkan. Jangan pernah beralih ke Pillow, matplotlib, HTML, tangkapan layar situs catur, atau gambar diam. Kalau `siap` gagal, laporkan pesan galatnya apa adanya.
3. **Jangan menyalin contoh.** `contoh/ratu_opera.py` menunjukkan cara memakai mesin, bukan ide. Aula lilin, ratu bergaun merah, mahkota jatuh ke air, raja retak, dan lukisan penutup SUDAH DIPAKAI. `cek` menolak naskah yang menyalinnya. Tiap video butuh dunia, benda, kata, dan perpindahan baru.
4. **Sound milik pengguna.** Pakai berkas yang mereka kirim. Jangan mengunduh lagu, jangan menampilkan lirik lagu yang masih berhak cipta. Tulis kalimat baru dengan rasa yang sama. Tanpa sound, mesin membuat musiknya sendiri.
5. **Bukan wajah orang.** Pemain sungguhan disebut dengan nama saja, tidak digambar. Jangan meniru bentuk buah, warna lencana, atau logo situs catur mana pun. Buah di mesin ini rancangan sendiri.
6. **Jangan melempar pekerjaan balik.** Putuskan cerita dan gayanya sendiri, ceritakan dalam dua kalimat, kirim pratinjau, lalu teruskan ke video jadi.

## Batas minimal mutu

Dua video yang menjadi patokan sudah dibedah. Videomu harus melewati keduanya.

| Yang dilakukan patokan | Yang harus kamu capai |
|---|---|
| Papan 2D, kamera selalu bergeser, miring sampai 8 derajat, mendekat dan menjauh | Kamera tidak pernah diam lebih dari 0,7 detik, dan tiap adegan punya sudut yang jelas berbeda |
| Buah 2D diberi tebal dan berputar saat jalan | Buah datar BANGUN menjadi 3D di depan mata, atau berubah wujud |
| Semua gelap kecuali buah yang mau jalan, sekitar 1 detik sebelum langkah penting | Sama, dan petak jalurnya menyala satu per satu mengikuti ketukan |
| Warna layar ikut mutu langkah: turkis atau hijau bagus, merah blunder, ungu meragukan | Sama, dan cahaya dunianya ikut berubah, bukan hanya filter |
| Langkah !! lalu papan rebah dan masuk ke dunia lain | Wajib ada sedikitnya satu perpindahan papan ke dunia, tepat di ledakan sound |
| Buah menjadi tokoh berkostum di pesta, air, dan ruang gelap | 3 sampai 5 dunia berbeda dengan satu tokoh yang sama dari awal sampai akhir |
| Kata 1 sampai 3, menempel di gelas, kain, meja, atau permukaan air | Kata selalu benda di dunia. Tidak pernah tempelan di layar |
| Langkah terakhir memadamkan papan dan menyisakan jalur cahaya | Mat harus terasa di badan: hantaman, getar, pecah, sunyi, lalu artinya |
| Detik terakhir kembali ke dunia awal | Gambar terakhir sama dengan gambar pertama, jadi video berputar tanpa terasa putus |

## Urutan kerja

```
python -m pip install -r requirements.txt     # sekali saja
python buat.py siap                           # uji mesin dan perkiraan lama render
python buat.py catur "PGN atau FEN" "langkah" # bukti posisi dan langkah
python buat.py dengar lagu.mp3                # ketukan, ledakan, bentuk energi
python buat.py ide "tema"                     # 6 kartu ide
python buat.py baru naskah-judul.py           # kerangka kosong
#   tulis adegan
python buat.py cek naskah-judul.py            # ulangi sampai LULUS
python buat.py lembar naskah-judul.py         # LIHAT kerja/naskah-judul/lembar.png
python buat.py gambar naskah-judul.py 4.5 12  # gambar mutu penuh di detik tertentu
python buat.py coba naskah-judul.py           # pratinjau bergerak dengan suara
python buat.py video naskah-judul.py          # video jadi 1080x1920
```

`video` menyimpan hasil per detik, jadi kalau terputus jalankan lagi perintah yang sama. Jalankan di latar belakang dan pantau dengan `status`. `--mutu cepat` 720x1280, `sedang` bawaan, `tinggi` lebih halus. Beberapa proses sekaligus: `--bagi 1/3`, `--bagi 2/3`, `--bagi 3/3`, lalu sekali tanpa `--bagi`.

## Langkah 1: cerita

Penonton tidak datang untuk notasi. Mereka datang untuk perasaan yang kebetulan terjadi di papan. Jawab lima hal ini sebelum menulis kode:

1. **Siapa tokohnya?** Satu buah, bukan "putih". Buah itu harus tampak di detik pertama dan menentukan detik terakhir.
2. **Apa yang ia korbankan atau takutkan?** Itu kalimat yang orang kenali dari hidupnya sendiri.
3. **Apa yang penonton kira salah?** Langkah yang tampak bodoh lalu terbukti adalah mesin komentar terbaik.
4. **Di mana dunia berubah?** Tepat di ledakan sound.
5. **Bagaimana akhir menyambung ke awal,** sehingga putaran kedua terasa berbeda karena penonton sudah tahu.

Tulis 6 ide dari kartu, beri nilai 1 sampai 5 untuk: detik pertama aneh atau indah, langkahnya mengejutkan, kata menyatu dengan tempatnya, ada alasan menulis komentar. Buang yang dunianya pernah dipakai di `naskah-*.py` lain.

**Kata di layar** kalau dibaca berurutan harus menjadi satu kalimat utuh, 6 sampai 14 kata untuk seluruh video, paling banyak 3 kata per adegan.

**Yang memancing komentar,** pilih satu, jangan semuanya:
- Teka-teki dengan satu jawaban pasti di 2 detik pertama ("Putih jalan. Mat dalam 2"). Beri waktu berpikir minimal 1,5 detik sebelum jawabannya.
- Pertanyaan yang membelah penonton: raja atau ratu yang salah?
- Alasan mat yang tidak dijelaskan di video. Orang akan menjelaskannya di komentar.
- Satu detail tersembunyi yang disebut di caption.

Jangan berbohong demi komentar. Posisi salah yang disengaja merusak akun.

## Langkah 2: susunan

Contoh irama untuk 28 detik. Geser ke ketukan soundmu.

| Detik | Isi |
|---|---|
| 0 sampai 2 | Papan datar, gambar pertama sudah tajam dan dekat, lalu kamera menyentak mundur. Posisi terbaca utuh minimal 1 detik |
| 2 sampai 4 | Lampu padam, satu buah terang, jalur menyala per ketuk, jantung berdetak |
| 4 sampai 6 | Langkahnya. Hantaman, lencana, dorong masuk, papan rebah |
| 6 sampai 11 | Dunia pertama, tokoh sebagai manusia. Dua sudut kamera: jauh lalu wajah |
| 11 sampai 14 | Kembali ke papan 3D, balasan lawan, pecah, gerak lambat |
| 14 sampai 18 | Dunia sunyi, musik menipis |
| 18 sampai 22 | Tegang, lalu serbuan |
| 22 sampai 25 | Mat, alasan mat terlihat sebagai jalur cahaya |
| 25 sampai 28 | Penutup yang kembali ke gambar pertama |

Adegan 1,5 sampai 4 detik. Hanya pembuka teka-teki yang boleh 6 detik, dan di dalamnya harus ada tiga tahap yang berbeda. Terang dan gelap bergantian: jangan dua dunia gelap berturut-turut dengan warna yang sama.

## Langkah 3: menulis naskah

```python
from mesin import *
g = Partai(fen='...', langkah='...')      # atau pgn='1. e4 ...', mulai=30 (nomor setengah langkah)
film = Film('Judul', 24, lagu='lagu.mp3', lagu_mulai=31.5)
p = Papan(g, [(3.0, 3.5, 'terbang'), (8, 9, 'lompat')], 'arang'); film.partai = [p]

@film.adegan(0, 6)
def pembuka(s, t, u):                      # s dunia, t detik film, u 0..1 di dalam adegan
    ...
```

Fungsi adegan dipanggil ulang untuk tiap potongan waktu, jadi isinya harus murni fungsi dari `t`. Jangan menyimpan keadaan. Acak harus berbenih.

**Sumbu.** Satu petak = 1. Pusat papan (0,0,0), x ke kanan dari lajur a ke h, y ke atas, z ke arah pemain putih. `petak('e4', y)` memberi titik dunia. Tinggi raja 1,86.

**Waktu.** `kunci(t, (0, a), (1.2, b, 'keluar'), ...)` untuk angka atau vektor `V(x,y,z)`. `lengkung(t, (0, V(..)), ...)` untuk lintasan kamera yang mengalir. `antara(t, 1, 2)` 0 ke 1. `denyut(t, daftar_detik, lama)`. `goyang(t, .02)` tangan kamera. Laju: lurus, halus, masuk, keluar, masuk5, keluar5, pegas, lewat, pantul, tahan.

**Matriks.** `susun(geser(x,y,z), putar('y', 30), besar(1.2))`, dibaca dari kanan. Rebah di lantai: `putar('x', -90)`.

**Kamera.** `s.kamera(mata, target, fov, miring, fokus=titik, buka=.02)`. Layar tegak itu sempit: lebar pandang sekitar 0,56 kali tingginya. Papan utuh dari atas: tinggi 33, fov 30. Aula: fov 45 sampai 60, mata setinggi 0,5 sampai 1,5. Detail buah: fov 34 sampai 42, buka .02 sampai .035.

**Cahaya.** Tiga lapis di setiap adegan, kalau tidak buah hitam hilang:
- `s.lampu(pos, warna, kuat, jari, arah=, sudut=, bayang=True)` lampu utama. Kuat kira-kira 2 sampai 4 kali jarak kuadrat. Hanya lampu `bayang` pertama yang membuat berkas cahaya di udara. Taruh sumbernya di luar gambar. Lampu tanpa `arah` membuat bola cahaya di kabut, jadi beri `arah` kalau tidak mau terlihat. Paling banyak 6 lampu.
- `s.panel(arah, warna, kuat, tajam)` pantulan studio. Untuk buah hitam WAJIB dua panel dari belakang samping, misalnya arah (±1, .15, -.75), kuat 3.
- `s.langit(atas, ufuk, bawah, kuat)`, `s.kabut(warna, padat, sinar)`: padat .015 sampai .035, sinar .5 sampai .9. Lebih dari itu gambar menjadi susu.

**Efek akhir.** `s.efek(pajan, mekar, garis, garis_warna, vinyet, kontras, jenuh, ca, bayang_w, sabet, tinta, hitam)`. `garis` adalah kilau mendatar, pakai hanya di hantaman. `film.kilat(t, warna, kuat, lama)`, `film.getar(t, kuat)`, `film.sabet(t, (1,0))` sapuan di potongan adegan, `film.halus(a, b, 3)` untuk rentang bergerak sangat cepat.

**Papan.** `p.gambar(s, bangun=0..1, gelap=, terang=(id,), atur=, kecuali=, cermin=)`
- `bangun` 0 ikon datar, 1 buah 3D, di antaranya buah bangkit bergelombang dari tengah.
- `g.cari('e8')` memberi id buah. `gelap` meredupkan selain `terang`.
- `atur=lambda i, t: dict(angkat, geser, putar, miring, besar, kali, bahan) if i == ID else None`.
- Gerak: luncur, terbang (ke arah kamera lalu menghujam, bagus untuk papan datar), lompat (kuda), terkam (menggantung di atas korban lalu menghujam), serbu (mundur lalu melesat), hilang. Buat sendiri dengan `@gerak('nama')`.
- `s.sorot_petak('d8', warna, kuat)`, `p.jejak(s, n, maju)`, `panah(s, 'g4', 'd1', maju)`, `lencana(s, 'b8', '!!', umur)`, `gelombang(s, 'b8', umur, warna)`.
- `p.pecah(s, id, t0, 'b8', dorong=, kuat=, n=)` porselen pecah. Pecahkan korban 0,1 sampai 0,15 detik SEBELUM pemakannya mendarat, dan masukkan id korban ke `kecuali` sejak detik itu, supaya dua buah tidak saling tembus. Untuk gerak lambat, ubah `s.t` sementara seperti di contoh.
- Palet: arang, senja, malam, hutan, ungu, atau dict sendiri. Bahan 3D: `GADING`, `EBONI`, dan `bahan(...)`.

**Bahan.** `bahan(warna, warna2, kasar, logam, lapis, pola, nyala, kain, tembus, cermin, retak)`. Pola: 1 marmer, 2 kayu, 3 papan catur, 5 air, 7 jendela, 8 beludru dengan tepi emas, 9 batu. Retakan menyala: `retak=.6, tembus=5, nyala2=warna('#ff8a2a')*2`.

**Kata.** `tulis(s, 'KATA', M, tinggi, gaya, font, isi=, lebar=, lengkung_=, nyala=)`. Font: ukir, roman, indah (tulisan tangan), ramping, gotik, tebal. Gaya: emas, perak, gading, batu, hitam, merah, neon, bara. `isi` 0 ke 1 menyingkap dari kiri.
- Ukuran 30 sampai 75 persen lebar layar untuk kata kunci, 25 sampai 45 untuk kata sambung. Di atas 82 persen ditolak `cek`.
- Tempelkan pada sesuatu: petak kosong di papan, permukaan air, pinggang gaun, dinding, pelat nama. Cahaya dunia harus mengenainya.
- Pasangkan satu kata `indah` kecil dengan satu kata `ukir` lebih besar. Tempat gelap butuh `nyala`.
- Periksa dari kamera itu: tidak tertutup buah, tidak di 12 persen bawah layar yang tertutup tombol.

**Tokoh.** `bidak3d('q')` buah biasa, `bidak.ratu_polos()` + `mahkota(...)` + `bidak.mata_pejam()` + `gaun(s, M, warna, tepi, ekor=)`, `jubah(s, M, warna, laju=)`. Beri satu ciri pada tokohmu (retakan emas, jubah robek, rantai) dan bawa sampai akhir.

**Isi dunia.** `lantai_catur`, `pilar`, `tembok`, `jendela`, `tirai`, `lilin`, `kandelabra`, `air` + `s.riak(x, z, umur, kuat)`, `s.bulan`, `s.bintang`, `s.awan`, `kota`, `takhta`, `pedang`, `rantai`, `gelas`, `mahkota`, `bingkai_foto` + `foto`, `hujan`, `debu`, `bara`, `percik`, `asap`, `kelopak`, `silau`, `jejak_cahaya`. Parameter ada di `mesin/dunia.py`.

**Benda sendiri, ini yang membuat videomu tidak bisa ditiru.** Bangun sedikitnya satu per video: `putaran([(jari, tinggi), ...])` untuk benda bulat, `ekstrusi(gambar_hitam_putih, ukuran_piksel, tebal, asal=)` untuk siluet apa pun, `permukaan(fungsi, nu, nv)` untuk kain dan tabung, `gabung(...)`, `kotak()`, `bola()`. Simpan dengan `@lru_cache` supaya tidak dibuat ulang tiap gambar. Banyak salinan: `s.gambar(mesh, daftar_matriks, bahan)`.

**Bunyi.** `film.bunyi(detik, nama, keras)`: hantam, dentum, kaca, ketuk, detak, geser, desing, naik (selesai tepat di ledakan), lonceng, air, jantung, jatuh. Setiap langkah wajib punya bunyi tepat di detik mendarat. Kalau pengguna memberi lagu, turunkan bunyi ke .3 sampai .6 supaya lagunya tetap memimpin.

## Langkah 4: ikut lagu

1. Baca hasil `dengar`. Perubahan dunia terbesar jatuh di `ledakan`. Langkah mendarat di `birama` atau `hentakan`, bukan di antaranya.
2. Potongan adegan jatuh di ketukan. Mulai langkah 0,4 sampai 0,6 detik sebelum mendarat.
3. Bagian sepi lagu dipakai untuk spotlight, air, atau wajah. Bagian ramai untuk serbuan dan pecah.
4. Kamu menghitung, bukan mendengar. Katakan begitu kalau pengguna bertanya soal rasa lagunya.

Kalau sound hanya ada di TikTok atau Instagram, minta berkasnya, atau kirim video dengan bunyi hantaman saja supaya pengguna memasang sound dari pustaka aplikasi.

## Langkah 5: periksa dengan mata

`cek` menghitung, tetapi tidak menilai keindahan. Buka `lembar.png`, lalu jawab satu per satu:

- Gambar pertama, kalau dilihat sebesar kuku, apakah jelas dan aneh?
- Apakah buah hitam terbaca dari latarnya di setiap gambar?
- Apakah tiap kata terbaca dalam sekali lirik dan terasa menempel di dunianya?
- Apakah ada dua adegan yang warnanya mirip? Ubah salah satu.
- Apakah ada bidang kosong lebih dari sepertiga layar selain langit atau air? Isi dengan debu, siluet, atau majukan kamera.
- Apakah gambar terbakar putih lebih dari 3 gambar berturut-turut? Turunkan kilat, mekar, atau kabut.
- Apakah tokohnya sama dari awal sampai akhir?
- Bandingkan dengan tabel batas minimal. Baris mana yang paling lemah? Baiki itu dulu.

Lakukan paling sedikit tiga putaran perbaikan. Periksa tiga gambar mutu penuh dengan `gambar` sebelum menjalankan `video`. Sesudah jadi, buka kembali videonya di beberapa detik dan pastikan ada suara.

## Langkah 6: serahkan

1. Video jadi dan satu gambar sampul.
2. Caption: satu kalimat rasa, satu pertanyaan yang mudah dijawab, 3 sampai 5 tagar.
3. Komentar yang disematkan: jawaban teka-teki dalam notasi, nama partai dan sumbernya.
4. Bagian terlemah menurutmu, terus terang.

## Kalau macet

- **OpenGL tidak bisa dibuka.** Windows: perbarui penggerak kartu grafis, jalankan dari sesi desktop biasa, bukan layanan latar. Linux tanpa layar: `apt install libegl1 libgl1-mesa-dri`.
- **Render lama.** Lihat perkiraan di `siap`. Pakai `--mutu cepat`, atau biarkan berjalan semalam. Jangan menyederhanakan dunianya.
- **Gambar putih susu.** Kabut atau sinar terlalu kuat, atau lampu berada di dalam gambar.
- **Bintik kasar.** Bukaan lensa terlalu besar atau sub gambar kurang: kecilkan `buka`, pakai `film.halus`.
- **Gerak patah patah.** `film.halus(detik, detik, 3)` di rentang itu.
- **Mesh bocor memori.** Kamu membuat mesh baru di dalam adegan. Pindahkan ke fungsi ber-`@lru_cache`.
