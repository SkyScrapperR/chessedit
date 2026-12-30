---
name: chess-edit
description: Video chess edit 9:16 dari lagu dan partai catur, 3D. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur. Sekitar satu menit, semua langkah terlihat di papan, ujungnya menyambung ke awal, dan tiap video wajib punya ide baru.
version: 6.0.0
---

# Chess edit

Dari satu lagu jadi video catur tegak sekitar 60 detik. Partainya dimainkan sungguhan di dalam dunia cerita. Mesin 3D, papan, kamera, dan ketukannya sudah jadi. **Tugasmu dua: mengarang satu ide yang belum pernah ada, lalu menjalankan perintah dan melapor jujur.** Jangan menulis mesin render sendiri.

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

Urutannya selalu begini:

1. `ide` mencetak lembar berisi kejadian di partainya dan bahan acak yang tidak pernah sama dua kali.
2. Kamu mengarang cerita, dunia, dan kata di lembar itu. Mesin menolak yang klise, seragam, menyalin, atau mirip video sebelumnya, dan memberi tahu apa yang harus diganti.
3. `otomatis` menyusun, memeriksa, membaiki, dan menggambar semuanya. Terputus? Jalankan perintah yang sama, ia melanjutkan.

## Enam aturan

1. **Tidak ada contoh untuk ditiru, dan itu disengaja.** Jangan mencari naskah lama, video contoh, atau edit orang lain untuk disalin. Kalau ide pertamamu terasa pernah kamu lihat, itu berarti orang lain juga sudah. Buang, ambil yang ketiga.
2. **BERHENTI berarti berhenti.** Saat kotak menulis BERHENTI atau TUNGGU, kirim yang diminta ke pengguna dan tunggu jawabannya.
3. **Yang berhak bilang benar adalah perintahnya, bukan kamu.** Jangan bilang selesai kalau belum tertulis LULUS atau SELESAI. Nama pemain, tahun, dan nama jebakan hanya ditulis kalau kamu membacanya di sumber.
4. **Jangan mengaku melihat gambar kalau tidak bisa.** `python buat.py mata` mengujinya. Kalau hasilnya TANPA MATA, percayai angka dari perintah, dan katakan itu ke pengguna.
5. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengunduh suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditulis di layar. Belum ada lagu? Baca `panduan/lagu.md`.
6. **Bukan wajah orang, bukan merek, bukan salinan.** Jangan meniru rupa pemain, bidak atau logo situs catur, atau tokoh dari edit orang lain.

## Cara menemukan ide

Kerjakan berurutan. Tidak perlu pintar menggambar, yang perlu jujur pada satu kejadian.

1. **Pilih satu kejadian** dari daftar di lembar ide. Satu saja: siapa memberi, siapa mengambil, siapa menunggu, siapa terjebak.
2. **Tanya rasanya di hidup biasa.** Kapan manusia mengalami hal yang sama? Di dapur, di kantor, di kamar, di jalan. Tulis tiga jawaban, buang dua yang pertama.
3. **Cari satu benda** dari bahan acak yang mengalami hal itu. Benda yang tampak tidak cocok sering paling bagus, karena penonton belum pernah melihatnya di video catur.
4. **Rangkai dunianya dengan "karena".** Dunia kedua terjadi karena dunia pertama, dan seterusnya. Kalau urutannya bisa ditukar tanpa ada yang rusak, itu baru daftar, belum cerita.
5. **Puncaknya membalik sesuatu** yang sudah dipercaya penonton sejak detik pertama. `balik 1` adalah pembaliknya, tulis yang terkuat di situ.
6. **Kata yang konkret.** Sebut benda, angka, atau bagian tubuh, bukan perasaan. Uji: kalau katanya bisa dipasang di video lain, ganti.
7. **`sambung` membuat awal terasa beda** saat diputar kedua kali.

Bendanya tidak ada di daftar? Bentuk sendiri: `python buat.py benda bentuk`, lalu lihat jadinya sebelum dipakai: `python buat.py lihat "namabenda tunggal" video.py`.

Untuk model kecil, itu sudah cukup. Berhenti membaca di sini dan jalankan `lanjut`.

---

## Kalau pengguna minta sesuatu yang khusus

| Permintaan | Tambahkan ke perintah `ide`, atau jalankan |
|---|---|
| Partai sendiri | `--pgn "1. e4 e5 ..."`, tokohnya dipilihkan atau tulis `--asal b8` |
| Partai terkenal | `python buat.py partai`, lalu `--partai opera` |
| Lebih panjang atau pendek | `--lama 75`. Boleh 40 sampai 90 |
| Bahasa Indonesia | `--bahasa id` |
| Warna atau ciri tokoh | `--warna "#1f6fe0" --ciri jubah` (syal, jubah, lentera, panji, mahkota) |
| Ide lain untuk partai yang sama | `python buat.py ide video.py baru`, isi, lalu `otomatis video.py --paksa` |
| Susunan lain, ide tetap | `python buat.py otomatis video.py --paksa --benih 2` |
| Rupa buah, huruf, atau warna akhir | baris `rupa` di lembar ide, daftarnya di bawah |
| Lagu utuh lebih dari 95 detik | `python buat.py bagian lagu.mp3`, biar pengguna memilih, baru `ide` |
| Lagu dipakai apa adanya | `--pas` |

## Mengubah hasil yang sudah jadi

`python buat.py kata video.py` mencetak semua adegan bernomor. Ganti kata dengan `kata video.py NOMOR --kecil "..." --besar "..."`, ganti pilihan dengan `ubah video.py NOMOR kamera=... tempat=...`. Langkah catur jatuh di rentang waktu adegan `laga` dan tidak bisa dipindah ke adegan cerita, `cek` akan menolak.

| Pilihan | Isinya |
|---|---|
| `kamera` untuk `laga` | satu langkah tokoh: `kejar`, `rendah`, `mahkota`, `siluet`. Memakan: `sambar`. Langkah lawan: `sisi`, `orbit`, `pusar`. Tiga langkah ke atas: `elang`, `atas` |
| `kamera` untuk `dunia` | `dorong`, `orbit`, `naik`, `turun`, `mundur`, `samping`, `sumur`, `jungkir`, `susul`, `tegak`, `intip` |
| `aksi` untuk `dunia` | `lompat`, `maju`, `terbang`, `hantam`, `berputar`, `diam`, `seberang`, `muncul`, `goyah` |
| `tempat`, `benda` | `python buat.py benda` |
| `cahaya` | dua sampai empat kode warna: langit, cakrawala, lampu |
| `rupa` di lembar ide | `buah`: marmer, porselen, kaca, kayu, logam, lahar, kertas, cahaya, giok, tanah. `huruf`: ukir, gotik, poster, koran, neon, sunyi. `gaya`: sinema, pudar, satu_warna, dingin, bara, kontras, mimpi, malam. `awal`: langit, rendah, sisi, tokoh, sudut. `irama`: cepat, sedang, lambat, menanjak |

**Adegan gagasan** boleh diselipkan mesin paling banyak dua kali per video: `terbalik`, `tangga`, `domino`, `bayangan`, `bola_kaca`, `kurungan`, `rantai`, `jatuh`, `gelombang`, `kota`. **Panggung lama** masih ada kalau diminta: `papan_atas` pembuka, `papan_dekat`, `papan_kunci`, `barisan`, `maju`, `salju`, `laut`, `raksasa`, `jam`, `ladang`, `tebas`, `aula`, `bahu_raja`, `katedral`, `turun`, `wajah`, `cermin`, `pecah`, `bangkit`, `injak`, `bara`, `rebah`, `putar` penutup. Rinciannya: `python buat.py adegan`.

## Yang dijaga mesin

`cek` menolak naskah kalau ada langkah yang jatuh saat papannya tidak tampil, papan tampil kurang dari 42 persen, potongan meleset dari ketukan, ujungnya tidak menyambung, atau videonya lebih dari 42 persen mirip video yang pernah dibuat. Riwayatnya disimpan di komputer pengguna, jadi video ke sepuluh pun dibandingkan dengan sembilan sebelumnya. `beda a.py b.py` menunjukkan angkanya. `tata` menolak kata yang terpotong dan tokoh yang tertutup. `lembar` menolak gambar yang gelap, silau, atau diam, dan membandingkan gambar terakhir dengan yang pertama. `baiki` mencoba pilihan lain sampai lulus.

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
