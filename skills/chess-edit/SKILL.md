---
name: chess-edit
description: Video chess edit 9:16 dari lagu dan partai catur, 3D. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur. Sekitar satu menit, tokohnya boleh benda atau makhluk apa pun, cara mainnya berbeda tiap video, dan idenya lahir dari lagunya.
version: 7.0.0
---

# Chess edit

Dari satu lagu jadi video catur tegak sekitar 60 detik. Caturnya dimainkan sungguhan oleh tokoh karanganmu: benda dapur, hewan, alat musik, mesin, atau makhluk yang belum pernah ada. Mesin 3D, papan, kamera, dan ketukannya sudah jadi. **Tugasmu dua: mengarang satu ide kuat yang cocok dengan lagunya, lalu menjalankan perintah dan melapor jujur.** Jangan menulis mesin render sendiri.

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

1. `ide` mengukur lagunya, memilih cara main yang belum lama dipakai, lalu mencetak lembar kosong berisi bahan acak yang tidak pernah sama dua kali.
2. Kamu menulis tiga calon ide, membunuh dua, lalu mengisi tokoh, dunia, dan kata. Mesin menolak yang klise, yang mirip video sebelumnya, dan yang **lemah**: tidak ada masalahnya, akhirnya bisa ditebak, tidak nyambung dengan lagunya, atau tidak bisa dipahami dari kata di layar saja.
3. `otomatis` menyusun, memeriksa, membaiki, dan menggambar semuanya. Terputus? Jalankan perintah yang sama, ia melanjutkan.

## Enam aturan

1. **Tidak ada contoh untuk ditiru, dan itu disengaja.** Jangan mencari naskah lama, video contoh, atau edit orang lain untuk disalin. Kalau ide pertamamu terasa pernah kamu lihat, itu berarti orang lain juga sudah. Buang, ambil yang ketiga.
2. **BERHENTI berarti berhenti.** Saat kotak menulis BERHENTI atau TUNGGU, kirim yang diminta ke pengguna dan tunggu jawabannya.
3. **Yang berhak bilang benar adalah perintahnya, bukan kamu.** Jangan bilang selesai kalau belum tertulis LULUS atau SELESAI. Nama pemain, tahun, dan nama jebakan hanya ditulis kalau kamu membacanya di sumber.
4. **Jangan mengaku melihat gambar kalau tidak bisa.** `python buat.py mata` mengujinya. Kalau hasilnya TANPA MATA, percayai angka dari perintah, dan katakan itu ke pengguna.
5. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengunduh suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditulis di layar. Belum ada lagu? Baca `panduan/lagu.md`.
6. **Bukan wajah orang, bukan merek, bukan salinan.** Jangan meniru rupa pemain, bidak atau logo situs catur, atau tokoh dari edit orang lain.

## Cara menemukan ide

Kerjakan berurutan. Tidak perlu pintar menggambar.

1. **Baca ukuran lagunya dulu.** Kapan sepi, kapan meledak? Yang paling mahal di ceritamu terjadi tepat di hentakan terbesar, dan hening sebelumnya adalah saat penonton menahan napas. Mesin mengukur bunyi, tidak mengerti lirik. Ada vokalnya? Tanya pengguna lagunya tentang apa, lalu pakai `--tema "..."`.
2. **Lihat cara mainnya.** Menyelinap, memakan semua, pulang, atau salah langkah: siapa di dunia biasa yang mengalami itu?
3. **Tulis tiga calon**, tiap calon satu kalimat: SIAPA mau APA, TAPI apa yang menghalangi, SAMPAI akhir yang tidak disangka. Ide pertama biasanya milik semua orang.
4. **Pilih yang taruhannya langsung terasa.** Uji: apa yang rusak atau hilang kalau tokohnya gagal? Kalau jawabannya "tidak apa apa", buang.
5. **Tokohnya boleh apa saja**, dan yang terbaik adalah benda yang **paling tidak cocok** untuk bahaya itu. Beri mata supaya ia punya perasaan. `python buat.py benda tokoh`, lalu lihat jadinya: `python buat.py lihat "tokoh: ..." video.py`.
6. **Lawannya dibuat dengan cara yang sama**, dan bentuknya sudah bercerita sebelum ada kata.
7. **Dunia diisi benda dari ceritanya sendiri**, bukan pemandangan. Kalau bendanya bisa ditukar tanpa ada yang berubah, ganti.
8. **Uji nenek.** Baca kata di layar dari `kenal` sampai `tanya`, tanpa gambar, tanpa penjelasan. Orang yang tidak main catur harus bisa menceritakan ulang: siapa, mau apa, apa halangannya, dan apa yang terjadi. Kalau tidak bisa, tulis ulang dengan kalimat yang lebih biasa.
9. **`langkah N` menempel di kejadian.** Kata itu muncul tepat saat langkahnya mendarat, jadi tulis yang benar benar terjadi di petak itu.

Benda yang tidak ada di daftar bisa kamu bentuk sendiri dari bola, kotak, pipa, kerucut, dan putaran berwarna: `python buat.py benda bentuk`.

Untuk model kecil, itu sudah cukup. Berhenti membaca di sini dan jalankan `lanjut`.

---

## Kalau pengguna minta sesuatu yang khusus

| Permintaan | Tambahkan ke perintah `ide`, atau jalankan |
|---|---|
| Cara main tertentu | `--main tebak`. Daftarnya: `python buat.py mainan` |
| Lagunya bervokal | `--tema "tentang orang yang ditinggal"`, tanya pengguna dulu |
| Partai sendiri | `--pgn "1. e4 e5 ..."`, tokohnya dipilihkan atau tulis `--asal b8` |
| Partai terkenal | `python buat.py partai`, lalu `--partai opera` |
| Lebih panjang atau pendek | `--lama 75`. Boleh 40 sampai 90 |
| Bahasa Indonesia | `--bahasa id` |
| Bahan lain, cara main lain | `python buat.py ide video.py baru`, isi, lalu `otomatis video.py --paksa` |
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

## Cara main, papan, dan gerak

Mesin mengocok ini tiap video dan mendahulukan yang paling lama tidak dipakai. Baris `main` di lembar ide boleh kamu ganti, kecuali cara mainnya, karena papannya ikut berubah.

| Pilihan | Isinya |
|---|---|
| cara main dari partai sungguhan | `penuh`, `mundur` (mulai dari akhirnya), `tebak` (hitungan mundur, tebakan salah, lalu jawabannya), `andai` (ditunjukkan dulu apa jadinya kalau salah), `ikut` (dari mata satu tokoh) |
| cara main buatan mesin, baru tiap kali | `labirin` (menyelinap tanpa menginjak petak yang dijaga), `borong` (tiap langkah harus memakan), `tur` (tiap petak pulau diinjak satu kali) |
| `papan` | rata, bundar, pulau, pilar, kaca, garis, ubin |
| `gerak` | geser, lompat, sulap, terbang, guling, selam, layang |
| `makan` | pecah, pental, hisap, gepeng, lubang, balon, pengikut |
| `tutup` | mundur, pulang, rakit, balik, hujan |
| `lawan` di adegan `dunia` | besar, hadap, kalah |

Papan buatan mesin dibuktikan ulang dari nol: tiap langkah sah menurut cara jalan buahnya, petak `labirin` benar benar tidak dijaga, `tur` benar benar menginjak semua petak. Tanda silang merah adalah petak yang dijaga lawan.

**Adegan gagasan** hanya dipakai di mode acak atau kalau diminta: `terbalik`, `tangga`, `domino`, `bayangan`, `bola_kaca`, `kurungan`, `rantai`, `jatuh`, `gelombang`, `kota`. **Panggung lama** masih ada kalau diminta: `papan_atas` pembuka, `papan_dekat`, `papan_kunci`, `barisan`, `maju`, `salju`, `laut`, `raksasa`, `jam`, `ladang`, `tebas`, `aula`, `bahu_raja`, `katedral`, `turun`, `wajah`, `cermin`, `pecah`, `bangkit`, `injak`, `bara`, `rebah`, `putar` penutup, `hitung`, `buka_akhir`, `tutup_akhir`. Rinciannya: `python buat.py adegan`.

## Yang dijaga mesin

`cek` menolak naskah kalau ada langkah yang jatuh saat papannya tidak tampil, papan tampil kurang dari 42 persen, potongan meleset dari ketukan, ujungnya tidak menyambung, videonya kurang dari 60 persen cocok dengan lagunya, atau lebih dari 42 persen mirip video yang pernah dibuat. Kecocokan dengan lagu dihitung dari potongan, langkah, dan kata yang jatuh di ketukan, puncak di hentakan besar, dan adegan yang tenang saat lagunya tenang. Riwayatnya disimpan di komputer pengguna, jadi video ke sepuluh pun dibandingkan dengan sembilan sebelumnya. `beda a.py b.py` menunjukkan angkanya. `tata` menolak kata yang terpotong dan tokoh yang tertutup. `lembar` menolak gambar yang gelap, silau, atau diam, dan membandingkan gambar terakhir dengan yang pertama. `baiki` mencoba pilihan lain sampai lulus.

## Mata: periksa lembar.png

Hanya kalau `mata` menyatakan kamu LULUS.
- Gambar pertama sebesar kuku: jelas dan bikin penasaran?
- Tokohnya langsung ketemu, dan wajahnya kelihatan?
- Ceritanya masih terbaca kalau katanya ditutup?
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
