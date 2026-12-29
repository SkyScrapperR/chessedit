---
name: chess-edit
description: Video chess edit 9:16 dari lagu dan partai catur, 3D. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur. Bidak jadi tokoh, langkah dibuktikan sah, potongan jatuh di ketukan.
version: 4.0.0
---

# Chess edit

Dari satu lagu dan satu partai catur jadi video tegak 15 sampai 40 detik. Mesin 3D-nya sudah jadi. **Tugasmu cuma tiga: memilih partai, menulis kata, dan menilai hasil.** Jangan menulis mesin render sendiri.

## Cara kerja: satu perintah untuk semua

Kalau di sebelah berkas ini tidak ada `buat.py`, ambil repo utuhnya dulu, karena pemasang skill sering hanya menyalin berkas panduan:

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
```

Pasang sekali saja. Butuh Python 3.13. Aplikasi Blender tidak perlu.

```
python -m venv lingkungan
lingkungan\Scripts\activate          (Windows)      source lingkungan/bin/activate   (Linux, Mac)
python -m pip install -r requirements.txt
```

Sesudah itu ulangi perintah ini sampai tertulis SELESAI:

```
python buat.py lanjut judul.py
```

`lanjut` memeriksa keadaan lalu mencetak kotak `>>>` berisi **satu** langkah berikutnya. Jalankan perintah di dalam kotak itu persis seperti tertulis, lalu jalankan `lanjut` lagi. Kamu tidak perlu mengingat urutannya. Kalau lupa, tersesat, atau percakapan terpotong, jalankan `lanjut` lagi.

## Lima aturan

1. **BERHENTI berarti berhenti.** Saat kotak menulis BERHENTI atau TUNGGU, kirim yang diminta ke pengguna dan jangan lanjut sebelum mereka menjawab.
2. **Yang berhak bilang benar adalah perintahnya, bukan kamu.** Partai harus lolos `cek`, tata letak harus lolos `tata`, gambar harus lolos `lembar`. Jangan bilang selesai kalau belum tertulis LULUS. Nama pemain, tahun, dan nama jebakan hanya ditulis kalau kamu membacanya di sumber.
3. **Jangan mengaku melihat gambar kalau tidak bisa.** `python buat.py mata` mengujinya. Kalau hasilnya TANPA MATA, percayai angka dari `tata` dan `lembar`, dan katakan itu ke pengguna.
4. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengunduh suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditulis di layar. Belum ada lagu? Baca `panduan/lagu.md`.
5. **Bukan wajah orang, bukan merek, bukan salinan.** Jangan meniru rupa pemain, bidak atau logo situs catur, atau tokoh dari edit orang lain.

## Menulis kata

Perkakas ini tidak bisa menulis cerita. Itu bagianmu, dan itu yang membuat orang berkomentar.

`python buat.py kata judul.py` mencetak semua adegan bernomor. Ganti satu per satu:

```
python buat.py kata judul.py 4 --kecil "they laughed at" --besar "MY KNIGHT"
```

Jawab dulu empat pertanyaan ini dalam satu kalimat masing masing:
- Apa yang orang remehkan dari tokoh ini?
- Apa yang ia korbankan atau tolak?
- Apa yang berubah di langkah kuncinya?
- Pertanyaan apa yang membelah penonton jadi dua kubu?

Lalu tulis katanya. `besar` paling banyak 12 huruf, seluruhnya 15 sampai 30 kata, bahasa Inggris kecuali diminta lain.

- Jelek: ONLY A KNIGHT, MARCH, ALONE, WATCH ME. Bisa dipasang di video apa pun.
- Bagus: they laughed at MY KNIGHT, took EVERY PAWN, never asked WHY, count again YOUR KING, still LAUGHING?

Uji: tutup nama buahnya. Kalau orang masih bisa menebak ini cerita tentang apa, katanya bagus.

## Membuat adegan yang belum pernah ada

`rancang` sudah membaca keistimewaan partainya (pengorbanan, garpu, buah terikat, mat sesak, dan sebelas lainnya) lalu menerjemahkannya jadi adegan. Jangan puas di situ. **Tiap video wajib punya paling sedikit satu dunia pilihanmu sendiri.**

Rakit dari lima kata. Daftar lengkapnya: `python buat.py dunia`.

```
python buat.py ubah judul.py 6 tempat=perpustakaan cahaya=emas benda=jam aksi=diam kamera=naik
```

| Pilihan | Kata yang ada |
|---|---|
| `tempat` | gurun, es, hutan, angkasa, bawah_laut, gua, awan, perpustakaan |
| `cahaya` | fajar, senja, malam, merah, hijau, ungu, emas, pucat |
| `benda` | patung, gerbang, lentera, nisan, pasukan, pilar, mahkota, jam, kosong |
| `aksi` | lompat, maju, terbang, hantam, berputar, diam |
| `kamera` | dorong, orbit, naik, turun, mundur, samping |

Pilih dari arti, bukan dari hiasan. Buah yang menunggu 20 langkah: perpustakaan dan jam. Raja yang kabur: es dan pasukan. Dua dunia berurutan jangan memakai `cahaya` yang sama.

`cek` mencatat adegan yang sudah dipakai di video sebelumnya dan menolak naskah yang terlalu mirip.

### Adegan gagasan: satu kejadian catur jadi satu gambar

| Adegan | Gambarnya | Cocok untuk |
|---|---|---|
| `terbalik` | dua papan berhadapan, musuh menggantung di langit langit, kamera berguling | masuk wilayah lawan, keadaan berbalik |
| `tangga` | petak melayang mengunci jadi tangga di tiap ketukan | berjalan jauh, promosi |
| `domino` | barisan raksasa roboh berantai dari satu sentuhan | korban beruntun |
| `bayangan` | tokoh kecil, bayangannya ratu raksasa. `wujud='q'` | diremehkan, promosi |
| `bola_kaca` | terkurung di bola salju, kacanya retak | mat sesak, terjebak |
| `kurungan` | tiang cahaya menutup petak lari raja, dihitung dari posisi sebenarnya | mat |
| `rantai` | ditahan empat rantai, putus di pukulan | buah terikat |
| `jatuh` | jatuh di lorong berdinding papan catur | pengorbanan |
| `gelombang` | papan bergelombang di tiap pendaratan | langkah diam, skak bertubi |
| `kota` | gedung gedungnya buah catur berjendela menyala | orang kecil di dunia besar |
| `dunia` | rakitanmu sendiri dari lima kata | apa saja |

### Adegan panggung

`papan_atas` pembuka, `papan_dekat` langkah tokoh, `papan_kunci` langkah kunci, `barisan` satu dari banyak, `maju` sambungan pendek, `salju` yang gugur, `laut` sendirian, `raksasa` ancaman, `jam` waktu habis, `ladang` lalu `tebas` memakan buah, `aula` lalu `bahu_raja` skak, `katedral` `turun` `wajah` tawaran, `cermin` lalu `pecah` perubahan, `bangkit` jawaban, `injak` penolakan, `bara` serangan balik, `rebah` penutup, `putar` paling akhir supaya videonya berputar. Rinciannya: `python buat.py adegan`.

## Naskahnya seperti apa

Satu baris satu adegan. Ubah lewat `kata` dan `ubah`, itu lebih aman daripada menyunting berkasnya.

```python
film = Film('Judul', 34.9, lagu='lagu.mp3', bahasa='en')
film.tokoh = D.Tokoh('n', 'hitam', ciri='jubah', warna='#1f6fe0', lawan='q')
film.main('e4 e5 Nf3 Nc6 ...', asal='b8', balik=True, detik=[0.4, 0.8, ...])
D.papan_atas(film, 0.00, 2.03, kecil='only a', besar='KNIGHT')
D.dunia(film, 2.03, 4.39, tempat='gua', cahaya='merah', benda='patung', aksi='diam', kamera='orbit')
D.papan_kunci(film, 19.98, 22.82, besar='CHECKMATE', pukul=20.02, ke='e1')
```

Dua angka pertama detik mulai dan selesai, harus bersambung tanpa celah. `pukul` detik hantaman, harus di ketukan. `masuk` sapuan dari adegan sebelumnya. `balik=True` cermin kiri kanan. Buah: p pion, n kuda, b gajah, r benteng, q ratu, k raja.

## Mata: periksa lembar.png

Hanya kalau `mata` menyatakan kamu LULUS.
- Gambar pertama sebesar kuku: jelas dan bikin penasaran?
- Tokohnya langsung ketemu di setiap gambar?
- Ada kata yang sewarna latarnya, atau kalimat yang tidak nyambung?
- Ada adegan yang tidak menambah cerita? Ganti dengan `ubah`.

## Serah terima

Video, sampul, caption (satu kalimat rasa, satu pertanyaan, 3 sampai 5 tagar, kredit lagu kalau ada `.kredit.txt`), komentar sematan berisi notasi langkahnya, dan bagian terlemah menurutmu.

## Kalau macet

| Gejala | Yang dilakukan |
|---|---|
| Tidak tahu harus apa | `python buat.py lanjut judul.py` |
| Naskah rusak sesudah diubah | `python buat.py pulih judul.py` |
| `bpy` tidak bisa dipasang | Hampir selalu versi Python. Pakai 3.13 |
| Langkah tidak sah | Partainya salah ketik. `python buat.py catur "..."` menunjukkan nomornya |
| Terlalu banyak langkah | Mulai dari tengah partai dengan `--fen "..."` |
| Perintah berhenti karena batas waktu | Jalankan di latar belakang, lalu ulangi. Gambar yang sudah jadi tidak diulang |
| Peringatan CUEW atau HIPEW | Abaikan, artinya cuma tidak ada kartu grafis yang cocok |

Bacaan tambahan, hanya kalau perlu: `panduan/lagu.md` mencari dan memotong lagu, `panduan/dunia-baru.md` menulis adegan sendiri dengan kode.
