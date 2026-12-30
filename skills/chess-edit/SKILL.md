---
name: chess-edit
description: Video chess edit 9:16 dari lagu dan partai catur, 3D. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur. Sekitar satu menit, semua langkah terlihat di papan, ujungnya menyambung ke awal.
version: 5.0.0
---

# Chess edit

Dari satu lagu jadi video catur tegak sekitar 60 detik. Partainya dimainkan sungguhan di dalam dunia cerita: gurun, angkasa, dasar laut. Mesin 3D, partai, cerita, dan kameranya sudah jadi. **Tugasmu menjalankan perintah dan melapor jujur.** Jangan menulis mesin render sendiri.

## Mulai dari sini

Kalau di sebelah berkas ini tidak ada `buat.py`, ambil repo utuhnya, karena pemasang skill sering hanya menyalin berkas panduan:

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
```

Pasang sekali. Butuh Python 3.13. Aplikasi Blender tidak perlu.

```
python -m venv lingkungan
lingkungan\Scripts\activate          (Windows)      source lingkungan/bin/activate   (Linux, Mac)
python -m pip install -r requirements.txt
```

Lalu ulangi perintah ini sampai tertulis SELESAI:

```
python buat.py lanjut video.py
```

`lanjut` mencetak kotak `>>>` berisi **satu** langkah berikutnya. Jalankan persis seperti tertulis, lalu `lanjut` lagi. Lupa, tersesat, atau percakapan terpotong? Jalankan `lanjut` lagi. Kamu tidak perlu mengingat urutannya.

Bagian terbesarnya cukup satu perintah:

```
python buat.py otomatis video.py --lagu lagu.mp3
```

Ia memanjangkan lagunya di ketukan, memilih partai dan tokoh, menulis cerita, memasang tiap langkah di ketukan, memeriksa, membaiki sendiri yang salah, lalu menggambar semua adegan. Terputus karena batas waktu? Jalankan perintah yang sama, ia melanjutkan.

## Lima aturan

1. **BERHENTI berarti berhenti.** Saat kotak menulis BERHENTI atau TUNGGU, kirim yang diminta ke pengguna dan tunggu jawabannya.
2. **Yang berhak bilang benar adalah perintahnya, bukan kamu.** Jangan bilang selesai kalau belum tertulis LULUS atau SELESAI. Nama pemain, tahun, dan nama jebakan hanya ditulis kalau kamu membacanya di sumber.
3. **Jangan mengaku melihat gambar kalau tidak bisa.** `python buat.py mata` mengujinya. Kalau hasilnya TANPA MATA, percayai angka dari perintah, dan katakan itu ke pengguna.
4. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengunduh suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditulis di layar. Belum ada lagu? Baca `panduan/lagu.md`.
5. **Bukan wajah orang, bukan merek, bukan salinan.** Jangan meniru rupa pemain, bidak atau logo situs catur, atau tokoh dari edit orang lain.

Untuk model kecil, itu sudah cukup. Berhenti membaca di sini dan jalankan `lanjut`.

---

## Kalau pengguna minta sesuatu yang khusus

| Permintaan | Tambahkan atau jalankan |
|---|---|
| Partai sendiri | `--pgn "1. e4 e5 ..."`, tokohnya dipilihkan atau tulis `--asal b8` |
| Partai terkenal | `python buat.py partai`, lalu `--partai opera` |
| Lebih panjang atau pendek | `--lama 75`. Boleh 40 sampai 90 |
| Bahasa Indonesia | `--bahasa id` |
| Warna atau ciri tokoh | `--warna "#1f6fe0" --ciri jubah` (syal, jubah, lentera, panji, mahkota) |
| Susunan lain | `--benih 2 --paksa` |
| Lagu utuh lebih dari 95 detik | `python buat.py bagian lagu.mp3`, biar pengguna memilih, baru `otomatis` |
| Lagu dipakai apa adanya | `--pas` |

## Membuatnya lebih bagus dari bawaan

Hanya kalau kamu yakin. Ceritanya sudah utuh tanpa diubah.

**Kata.** `python buat.py kata video.py` mencetak semua adegan bernomor.

```
python buat.py kata video.py 4 --kecil "they laughed at" --besar "MY KNIGHT"
```

`besar` paling banyak 12 huruf. Kata adegan terakhir harus menyambung ke kata adegan pertama, karena videonya berputar: "it started when" lalu "they laughed at MY KNIGHT". Uji: tutup nama buahnya, kalau orang masih bisa menebak ceritanya, katanya bagus. ONLY A KNIGHT dan WATCH ME bisa dipasang di video apa pun, jadi jelek.

**Pertempuran.** Adegan `laga` memainkan langkah partai yang jatuh di rentang waktunya. Langkahnya tidak bisa dipindah ke adegan cerita, `cek` akan menolak.

```
python buat.py ubah video.py 5 kamera=sambar cahaya=ungu
```

| `kamera` laga | Kapan |
|---|---|
| `kejar`, `rendah` | satu langkah tokoh, dekat dan terasa berat |
| `sambar` | memakan buah, menukik dari langit |
| `sisi`, `orbit` | satu atau dua langkah lawan |
| `elang`, `atas` | tiga langkah ke atas, mudah dibaca |

**Dunia.** `dunia` dirakit dari lima kata. Beri `laga` sesudahnya tempat dan cahaya yang sama, supaya pertempurannya terasa terjadi di situ.

| Pilihan | Kata yang ada |
|---|---|
| `tempat` | gurun, es, hutan, angkasa, bawah_laut, gua, awan, perpustakaan |
| `cahaya` | fajar, senja, malam, merah, hijau, ungu, emas, pucat |
| `benda` | patung, gerbang, lentera, nisan, pasukan, pilar, mahkota, jam, kosong |
| `aksi` | lompat, maju, terbang, hantam, berputar, diam |
| `kamera` | dorong, orbit, naik, turun, mundur, samping |

**Gagasan.** Satu kejadian catur jadi satu gambar: `terbalik` masuk wilayah lawan, `tangga` berjalan jauh atau promosi, `domino` korban beruntun, `bayangan` diremehkan, `bola_kaca` mat sesak, `kurungan` mat dengan petak lari yang ditutup cahaya, `rantai` buah terikat, `jatuh` pengorbanan, `gelombang` langkah diam, `kota` orang kecil di dunia besar.

**Panggung lama** masih ada kalau perlu: `papan_atas` pembuka, `papan_dekat`, `papan_kunci`, `barisan`, `maju`, `salju`, `laut`, `raksasa`, `jam`, `ladang`, `tebas`, `aula`, `bahu_raja`, `katedral`, `turun`, `wajah`, `cermin`, `pecah`, `bangkit`, `injak`, `bara`, `rebah`, `putar` penutup. Rinciannya: `python buat.py adegan`.

## Yang dijaga mesin

`cek` menolak naskah kalau ada langkah yang jatuh saat papannya tidak tampil, papan tampil kurang dari 42 persen, potongan meleset dari ketukan, ujungnya tidak menyambung, atau adegannya terlalu mirip video sebelumnya. `tata` menolak kata yang terpotong dan tokoh yang tertutup. `lembar` menolak gambar yang gelap, silau, atau diam, dan membandingkan gambar terakhir dengan yang pertama. `baiki` mencoba pilihan lain sampai lulus.

## Mata: periksa lembar.png

Hanya kalau `mata` menyatakan kamu LULUS.
- Gambar pertama sebesar kuku: jelas dan bikin penasaran?
- Buah yang bergerak langsung ketemu?
- Ada kata yang sewarna latarnya?
- Ada adegan yang tidak menambah cerita? Ganti dengan `ubah`.

## Serah terima

Video, sampul, caption (satu kalimat rasa, satu pertanyaan, 3 sampai 5 tagar, kredit lagu kalau ada `.kredit.txt`), komentar sematan berisi notasi langkahnya, dan bagian terlemah menurutmu.

## Kalau macet

| Gejala | Yang dilakukan |
|---|---|
| Tidak tahu harus apa | `python buat.py lanjut video.py` |
| Ada tanda BAIKI | `python buat.py baiki video.py` |
| Naskah rusak sesudah diubah | `python buat.py pulih video.py` |
| `bpy` tidak bisa dipasang | Hampir selalu versi Python. Pakai 3.13 |
| Langkah tidak sah | Partainya salah ketik. `python buat.py catur "..."` menunjukkan nomornya |
| Perintah berhenti karena batas waktu | Jalankan di latar belakang, lalu ulangi. Gambar yang sudah jadi tidak diulang |
| Peringatan CUEW atau HIPEW | Abaikan, artinya cuma tidak ada kartu grafis yang cocok |

Bacaan tambahan, hanya kalau perlu: `panduan/lagu.md` mencari dan memotong lagu, `panduan/dunia-baru.md` menulis adegan sendiri dengan kode.
