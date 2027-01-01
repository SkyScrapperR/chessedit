---
name: chess-edit
description: Video chess edit 9:16 dari lagu dan partai catur, 3D. Pakai saat diminta chess edit, video catur, edit gambit, jebakan, pengorbanan, atau skakmat, atau reel dan TikTok catur. Sekitar satu menit, papan 3D, buah catur berkostum jadi tokohnya, dan tiap adegan lahir dari langkah partainya.
version: 9.0.0
---

# Chess edit

Dari satu lagu jadi video catur tegak sekitar 60 detik. Partai sungguhan dimainkan di papan 3D di dunia yang gelap dan megah: medan perang membara, laut badai, ladang senja, katedral. Satu buah jadi tokoh utamanya, memakai syal menyala yang sama di papan dan di adegan ceritanya. Tiap buah yang mendarat berbunyi, beda untuk melangkah, makan, skak, dan skakmat, dan selalu di atas lagunya. Mesin yang menemukan saat pentingnya, menaruh pemainnya sesuai letak di papan, mengatur kamera, cahaya, dan bunyi, lalu memasang semuanya di ketukan. **Tugasmu: menulis satu cerita dari partai itu, memilih suasananya, menjalankan perintah, dan melapor jujur.** Jangan menulis mesin render sendiri.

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

1. `ide` mengukur lagunya, memilih partai yang belum pernah dipakai, menemukan lima sampai tujuh peristiwa terkuatnya, lalu mencetak lembar kosong dengan usulan acak yang mendahulukan pilihan yang lama tidak dipakai.
2. Kamu mengisi ceritanya, tokoh utamanya, ruang tiap adegan, kostum, dan katanya. Mesin menolak yang klise, yang seragam, yang tidak cocok dengan partainya, dan yang mirip video sebelumnya.
3. `otomatis` menyusun, memeriksa, menggambar, menilai mutu, dan mengganti yang lemah. Tertulis DITAHAN? Hasilnya belum pantas dirender penuh. Jalankan perintah yang sama lagi, ia mencoba pilihan berikutnya. Terputus juga begitu, ia melanjutkan.

## Enam aturan

1. **Tidak ada contoh untuk ditiru, dan itu disengaja.** Jangan mencari naskah lama atau edit orang lain untuk disalin. Usulan di lembar ide hanya bahan. Kalau cerita pertamamu terasa pernah kamu lihat, buang.
2. **BERHENTI berarti berhenti.** Saat kotak menulis BERHENTI atau TUNGGU, kirim yang diminta ke pengguna dan tunggu jawabannya.
3. **Yang berhak bilang benar adalah perintahnya, bukan kamu.** Jangan bilang selesai kalau belum tertulis LULUS atau SELESAI. Nama pemain, tahun, dan nama gambit hanya ditulis kalau ada di lembar ide atau kamu membacanya di sumber.
4. **Jangan mengaku melihat gambar kalau tidak bisa.** `python buat.py mata` mengujinya. Kalau hasilnya TANPA MATA, percayai angka dari perintah, dan katakan itu ke pengguna.
5. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengunduh suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditulis di layar. Belum ada lagu? Baca `panduan/lagu.md`.
6. **Bukan wajah orang, bukan merek, bukan salinan.** Jangan meniru rupa pemain, bidak atau logo situs catur, atau adegan dari edit orang lain.

## Cara menulis ceritanya

Kerjakan berurutan. Tidak perlu jago catur, semua kejadiannya sudah tertulis di lembar.

1. **Baca semua baris `# nomor.` dulu, sampai habis.** Siapa yang memberi, siapa yang memakan, siapa yang ditinggal, siapa yang menutup jalan?
2. **Pilih satu buah sebagai tokoh utama**, dari calon yang tertulis di lembar. Bukan yang menang, tapi yang nasibnya paling terasa: yang serakah, yang dikorbankan, yang dikepung temannya sendiri, yang terlambat pulang. Isi `tokoh` dengan petak awalnya dan warna syalnya, misalnya petak lalu warna. Mesin memakaikan syal itu ke buah yang sama sepanjang video, jadi penonton selalu tahu harus melihat siapa. Ceritanya harus tentang dia.
3. **Cari satu keinginan manusia di balik langkahnya.** Apa yang ia kira sedang ia lakukan, dan apa yang sebenarnya terjadi?
4. **Tulis `cerita` dalam satu kalimat**: SIAPA mau APA, TAPI apa yang menghalangi, SAMPAI akhir yang tidak disangka. Semua harus benar benar terjadi di partai itu.
5. **Tulis katanya seperti satu kalimat panjang yang dipotong potong.** Kata kecil menyambung, KATA BESAR memukul. Pilih satu sudut bicara (aku, dia, atau mereka) dan jangan ganti di tengah.
6. **Sambungkan ujungnya.** Kata `sambung` dibaca tepat sebelum `buka` lagi, jadi keduanya harus nyambung sebagai satu kalimat.
7. **Pilih ruang karena artinya, bukan karena bagus.** Sepi, mewah, dikhianati, pulang: ruang mana yang terasa begitu? Selang selingkan alam terbuka dan ruang tertutup, paling sedikit dua adegan di alam terbuka, supaya warnanya berganti dan videonya tidak gelap terus. Arti semua pilihan: `python buat.py pilihan`.
8. **Uji nenek.** Baca kata dari `buka` sampai `sambung` tanpa gambar. Orang yang tidak main catur harus bisa menceritakan ulang apa yang terjadi. Kalau tidak bisa, tulis ulang dengan kalimat yang lebih biasa.

Untuk model kecil, itu sudah cukup. Berhenti membaca di sini dan jalankan `lanjut`.

---

## Kalau pengguna minta sesuatu yang khusus

| Permintaan | Tambahkan ke perintah `ide`, atau jalankan |
|---|---|
| Gambit atau partai tertentu | `python buat.py partai`, lalu `--partai NAMA` |
| Partai sendiri | `--pgn "1. e4 e5 ..."`. Mulai dari tengah: tambahkan `--fen "..."` |
| Lebih panjang atau pendek | `--lama 75`. Boleh 40 sampai 90 |
| Bahasa Indonesia | `--bahasa id` |
| Partai dan bahan lain | `python buat.py ide video.py baru`, isi, lalu `otomatis video.py --paksa` |
| Lagu utuh lebih dari 95 detik | `python buat.py bagian lagu.mp3`, biar pengguna memilih, baru `ide` |
| Lagu dipakai apa adanya | `--pas` |

Partai yang pantas untuk 60 detik kira kira 14 sampai 47 langkah kalau putih dan hitam dihitung satu satu. Lebih pendek dari itu, pakai `--lama` yang lebih pendek.

## Mengubah hasil yang sudah jadi

`python buat.py kata video.py` mencetak semua adegan bernomor. Ganti kata dengan `kata video.py NOMOR --kecil "..." --besar "..."`, ganti pilihan dengan `ubah video.py NOMOR kamera=... ruang=...`. Hanya ada dua macam adegan:

| Adegan | Pilihannya |
|---|---|
| `papan` partainya dimainkan | `gaya` kamera, `pandang` putih atau hitam, `ruang`, `warna`, `kain`, `petak` yang wajib terlihat, `panah` ancaman, `padam` sorotan, `jaring` petak lari raja yang tertutup, `mundur` memutar balik |
| `peran` satu langkah dimainkan tokohnya | `langkah` nomor langkah, `saat` sebelum tepat sesudah lama, `ruang`, `cahaya`, `kamera`, `kostum`, `kain`, `benih` susunan lain |

Letak pemain dan kejadian di `peran` diambil dari papan. Mengganti `langkah` berarti mengganti adegannya.

Mau adegan yang benar benar baru? Model yang kuat boleh menulisnya dengan kode: `panduan/adegan-baru.md`.

## Yang dijaga mesin

`cek` menolak naskah kalau ada langkah yang mendarat saat papannya tidak tampil, dua langkah terlalu rapat, papan tampil kurang dari 38 persen, potongan meleset dari ketukan, videonya kurang dari 60 persen cocok dengan lagunya, atau lebih dari 42 persen mirip video yang pernah dibuat. Riwayatnya disimpan di komputer pengguna. `beda a.py b.py` menunjukkan angkanya. `tata` menolak kata yang terpotong dan tokoh yang tertutup. `lembar` menggambar tiga cuplikan tiap adegan lalu menilainya: tokohnya harus cukup terang, terpisah dari latarnya, dan cukup besar di layar, katanya harus terbaca, gambarnya tidak silau dan tidak diam, dan gambar terakhir harus menyambung ke yang pertama. Tiap langkah di papan juga dihitung: buahnya wajib mendarat di dalam layar, tidak tertutup, dan tidak kekecilan. Yang lemah diganti otomatis. Kalau tetap lemah, `video` menolak merender penuh sampai mutunya lulus. Bunyi bidak diukur terhadap lagunya, dan lagunya mengalah sebentar di tiap pendaratan.

## Mata: periksa lembar.png

Hanya kalau `mata` menyatakan kamu LULUS.
- Gambar pertama sebesar kuku: jelas dan bikin penasaran?
- Di adegan papan, kelihatan buah mana yang bergerak dan ke mana? Tokoh bersyal langsung ketemu?
- Di adegan peran, tokohnya langsung ketemu, dan kelihatan siapa melakukan apa?
- Ada kata yang sewarna latarnya atau menutupi wajah?
- Dua adegan bersebelahan terasa sama? Ganti salah satunya dengan `ubah`.

## Serah terima

Video, sampul, caption (satu kalimat rasa, satu pertanyaan, 3 sampai 5 tagar, kredit lagu kalau ada `.kredit.txt`), komentar sematan berisi nama partai dan notasi langkahnya, dan bagian terlemah menurutmu.

## Kalau macet

| Gejala | Yang dilakukan |
|---|---|
| Tidak tahu harus apa | `python buat.py lanjut video.py` |
| Ada tanda BAIKI | `python buat.py baiki video.py` |
| Tertulis DITAHAN | `python buat.py otomatis video.py`, ulangi. Sudah tiga kali? Ganti ruang adegan yang disebut dengan `ubah` |
| Naskah rusak sesudah diubah | `python buat.py pulih video.py` |
| `bpy` tidak bisa dipasang | Hampir selalu versi Python. Pakai 3.13 |
| Langkah tidak sah | Partainya salah ketik. `python buat.py catur "..."` menunjukkan nomornya |
| Perintah berhenti karena batas waktu | Jalankan di latar belakang, lalu ulangi. Gambar yang sudah jadi tidak diulang |
| Peringatan CUEW atau HIPEW | Abaikan, artinya cuma tidak ada kartu grafis yang cocok |

Bacaan tambahan, hanya kalau perlu: `panduan/lagu.md` mencari dan memotong lagu, `panduan/adegan-baru.md` menulis adegan sendiri dengan kode.
