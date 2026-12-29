---
name: chess-edit
description: Membuat video chess edit tegak 9:16 kelas sinema dengan Blender dari lagu dan partai catur. Bidak jadi tokoh yang berpindah dunia, langkah diperiksa kebenarannya, potongan jatuh di ketukan lagu. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur.
---

# Chess edit

Dari satu lagu dan satu partai catur, jadikan video tegak 15 sampai 40 detik yang ditonton ulang lalu dikomentari. Mesinnya sudah ada di folder ini. **Tugasmu cerita, kata, dan penilaian. Jangan menulis mesin render sendiri.**

Semua perintah dijalankan dari folder tempat berkas ini berada. Di Windows ketik `python`, di Linux dan Mac mungkin `python3.13`.

## Jalur cepat, ikuti berurutan

**1. Pasang, sekali saja.** Butuh Python 3.13. Aplikasi Blender tidak perlu.

```
python -m venv lingkungan
lingkungan\Scripts\activate          (Windows)      source lingkungan/bin/activate   (Linux, Mac)
python -m pip install -r requirements.txt
python buat.py siap
```

Berhasil kalau baris terakhirnya `SIAP`. Peringatan CUEW atau HIPEW cuma berarti tidak ada kartu grafis yang cocok, abaikan. Baris sebelumnya memberi perkiraan lama render di komputer ini. Sampaikan ke pengguna.

**2. Lagu.** Harus berkas milik pengguna, 15 sampai 40 detik.
- Lagunya utuh: `python buat.py bagian lagu.mp3`, kirim ketiga potongannya, tunggu pilihan.
- Belum ada lagu: baca `panduan/lagu.md`.

**3. Partai dan tokoh.** Pilih partai yang punya satu langkah mengejutkan, lalu pilih SATU buah sebagai tokoh. Buktikan:

```
python buat.py catur "1. e4 e5 2. Nf3 Nc6 ..."
```

Langkah yang tidak sah langsung ditolak. Tokoh terbaik adalah buah yang membuat langkah mengejutkan itu. Catat petak tempat ia berdiri di awal, misalnya kuda di `b8`.

**4. Rancang.** Satu perintah menghasilkan naskah lengkap: urutan adegan, detik potongan di ketukan, puncak di hentakan paling keras, langkah catur di detiknya.

```
python buat.py rancang kuda.py --lagu lagu.mp3 --pgn "1. e4 e5 ..." --asal b8 --kunci "Nf3#" --ciri jubah --warna "#1f6fe0" --judul "The knight they laughed at" --benih 3
```

`--ciri` satu dari syal, jubah, lentera, panji, mahkota. `--lawan q` memilih buah musuh yang muncul besar, bawaannya buah termahal yang dimakan atau diserang tokoh. `--benih` angka apa saja, tiap angka memberi urutan dunia lain. Coba tiga benih, pilih yang urutannya paling cocok dengan ceritamu.

**5. Ganti katanya.** Buka naskahnya. Kata bawaan cuma pengisi. Tulis ceritamu di `kecil=` dan `besar=`, lihat bagian Kata di bawah.

**6. Periksa tanpa render,** ulangi sampai keduanya `LULUS`:

```
python buat.py cek kuda.py       partai, ketukan, panjang bidikan
python buat.py tata kuda.py      kata terpotong atau tertutup, tokoh hilang, kamera diam. Sekitar 1 menit
```

**7. Lihat.** `python buat.py lembar kuda.py` lalu buka `kerja/kuda/lembar.png`. Sekitar 3 sampai 5 menit, sesudahnya hanya adegan yang berubah yang digambar lagi. Kalau kamu bisa melihat gambar, jawab daftar di bagian Mata. Kalau tidak bisa, kirim lembar itu ke pengguna dan minta pendapatnya.

**8. Cuplikan dulu.** `python buat.py video kuda.py --pilih papan_kunci1,bara1 --mutu cepat`, atau `python buat.py coba kuda.py` untuk pratinjau kecil seluruh film dengan suara. Kirim, tunggu pendapat.

**9. Render penuh.** `python buat.py video kuda.py`. Jalannya berjam jam. Jalankan di latar belakang, pantau dengan `python buat.py status kuda.py`. Kalau terputus, jalankan perintah yang sama, gambar yang sudah jadi tidak diulang. Hasilnya `kerja/kuda/video.mp4`, 1080x1920.

**10. Serahkan** video, sampul (`python buat.py gambar kuda.py 1.6 --lebar 1080`), caption, dan komentar sematan. Lihat bagian Serah terima.

## Naskah: satu baris satu adegan

```python
from mesin import *
from mesin import adegan as D

film = Film('The knight they laughed at', 34.9, lagu='lagu.mp3', bahasa='en')
film.tokoh = D.Tokoh('n', 'hitam', ciri='jubah', warna='#1f6fe0', lawan='q')
film.main('e4 e5 Nf3 Nc6 ...', asal='b8', balik=True, detik=[0.4, 0.8, 1.2, 1.6, ...])

D.papan_atas(film, 0.00, 2.48, kecil='only a', besar='KNIGHT')
D.salju(film, 2.48, 4.86, kecil='so many', besar='FELL', masuk='kanan')
D.papan_kunci(film, 19.98, 22.82, besar='CHECKMATE', pukul=20.02, ke='e1')
```

Dua angka pertama adalah detik mulai dan selesai. Adegan harus bersambung tanpa celah dari 0 sampai akhir film. Buah: `p` pion, `n` kuda, `b` gajah, `r` benteng, `q` ratu, `k` raja.

| Pilihan | Arti |
|---|---|
| `kecil`, `besar` | kata sambung kecil dan kata utama. Boleh salah satu atau tidak sama sekali |
| `pukul` | detik hantaman. Kilat, hentakan lensa, dan kata ikut ke situ. Harus di ketukan lagu |
| `masuk` | `'kiri'` `'kanan'` `'atas'` `'bawah'`: sapuan cepat dari adegan sebelumnya |
| `balik=True` | cermin kiri kanan. Hanya di barisan, maju, laut, salju, bara, jam, aula, katedral, wajah, bangkit. Di `papan_dekat` dan `papan_kunci` sisi kamera dipilih otomatis, `balik=True` atau `False` memaksanya |
| `kuat` | kuat hantaman, 0 sampai 1 |

### Adegan yang tersedia

| Adegan | Isi | Pakai untuk |
|---|---|---|
| `papan_atas` | seluruh papan dari atas, kata besar di seberangnya | pembuka |
| `papan_dekat` | kamera rendah mengikuti tokoh di papan. `jarak=` .8 dekat sampai 1.4 jauh | langkah tokoh |
| `papan_kunci` | petak menyala, garis serangan ke `ke='e2 d1'`, lencana `tanda='!!'`. `ikut='h1'` mengikuti buah lain yang berangkat dari petak itu | langkah kunci, dan mat oleh buah lain |
| `barisan` | ribuan pion berhelm di hujan, petir | satu dari banyak |
| `maju` | barisan melompat serempak tiap ketukan | sambungan pendek sesudah `barisan` |
| `salju` | nisan bidak di salju, cahaya utara | yang sudah gugur |
| `laut` | rakit satu petak di laut malam | sendirian |
| `raksasa` | buah lawan raksasa bangkit dari laut, `buah='q'` | ancaman datang |
| `jam` | mesin jam raksasa berputar per ketukan | waktu habis, menunggu |
| `ladang` lalu `tebas` | berhadapan saat senja, lalu lawan pecah. `pukul` tebas di paruh kedua adegannya | memakan buah |
| `aula` lalu `bahu_raja` | raja lawan di istana emas, lalu dari balik bahunya | skak, pengadilan |
| `katedral` | mahkota di altar, `benda='q'` untuk buah lain | tawaran besar |
| `turun`, `wajah` | mahkota turun pelan, mahkota di atas kepala tokoh | sepi sebelum hentakan |
| `cermin` lalu `pecah` | melihat wujud lain, lalu kaca meledak dan tokoh keluar dalam wujud `jadi=` | puncak, perubahan |
| `bangkit` | tokoh menghantam lantai katedral | jawaban tegas |
| `injak` | mahkota remuk | menolak tawaran |
| `bara` | papan terbakar | serangan balik |
| `rebah` | tokoh gugur, pertanyaan di atasnya | penutup |
| `putar` | partai mundur ke susunan awal | paling akhir, supaya videonya berputar |

`python buat.py adegan` mencetak daftar yang sama beserta pilihan khususnya. `aula`, `raksasa`, dan `pecah` mulai tepat di hantaman, jadi `pukul` sama dengan detik mulainya. Adegan tanpa kata bawaan tetap menerima `kecil` dan `besar`. Kalau menggeser potongan, ambil detiknya dari `python buat.py dengar lagu.mp3`.

**Tokohnya dikorbankan?** `rancang` otomatis menutup dengan `papan_kunci` yang mengikuti buah yang memberi mat. Sesudah tokoh gugur di papan, jangan tampilkan ia hidup lagi di dunia lain, kecuali ceritanya memang kenangan. Pakai `rebah`.

**Dunia sendiri.** Kalau ceritanya butuh tempat yang belum ada, tulis satu atau dua bidikan sendiri. Caranya di `panduan/dunia-baru.md`. Ini yang membedakan video bagus dari video hebat, tapi kerjakan sesudah versi dari `rancang` lolos.

## Kata

Dibaca berurutan, semua kata harus jadi satu cerita tentang manusia, bukan keterangan catur. `cek` mencetaknya berurutan, baca keras keras. Total 15 sampai 30 kata, `besar` paling banyak 12 huruf. Bahasa Inggris kecuali diminta lain (`--bahasa id` saat `rancang`).

Jawab dulu: apa yang orang remehkan dari tokoh ini, apa yang ditawarkan kepadanya, apa yang ia pilih, dan pertanyaan apa yang ditinggalkan.

- Jelek: `ONLY A KNIGHT / MARCH / ALONE / CHECK / WATCH ME`. Tiap kata berdiri sendiri, bisa dipasang di video apa pun.
- Bagus: `they laughed at / MY KNIGHT`, `took / EVERY PAWN`, `never asked / WHY`, `count again / YOUR KING`, `still / LAUGHING?`

## Aturan yang tidak boleh dilanggar

1. **Catur harus benar.** Hanya langkah yang lolos `catur` dan `cek`. "Mat dalam 2" hanya kalau `catur` mencetak TERBUKTI. Tanda `!!`, `?!`, `??` harus dari `python buat.py nilai` atau ulasan yang kamu baca. Nama pemain, tahun, dan nama jebakan hanya kalau kamu membacanya di sumber.
2. **Jangan mengganti mesin.** Jangan beralih ke Pillow, HTML, tangkapan layar situs catur, atau gambar diam. Kalau `siap` gagal, laporkan galatnya apa adanya.
3. **Lagu dari pengguna atau berlisensi bebas.** Jangan mengambil suara dari YouTube, TikTok, Instagram, atau Spotify. Lagu buatan AI tidak dipakai kecuali diminta. Lirik lagu tidak ditampilkan di layar. Lagu tidak ditaruh di repo publik.
4. **Bukan wajah orang, bukan merek.** Jangan meniru rupa pemain sungguhan, bidak atau logo situs catur, atau tokoh dari edit orang lain.
5. **Jangan menyalin contoh.** Pion bersyal merah yang menolak jadi ratu sudah dipakai. `cek` menolak salinannya.
6. **Jangan bilang selesai tanpa bukti.** Sebut hasil `cek`, `tata`, dan berkas yang benar benar ada.

## Mata: daftar periksa lembar.png

- Gambar pertama sebesar kuku: jelas dan bikin penasaran?
- Tokohnya langsung ketemu di setiap gambar, dengan ciri yang sama?
- Ada dua adegan berurutan yang warnanya mirip? Tukar urutannya.
- Ada kata sewarna latarnya, atau kalimat yang tidak nyambung dengan sebelumnya?
- Ada adegan yang tidak menambah cerita? Buang, panjangkan tetangganya.

Paling sedikit tiga putaran perbaikan sebelum render penuh.

## Serah terima

1. Video dan satu gambar sampul.
2. Caption: satu kalimat rasa, satu pertanyaan yang membelah penonton, 3 sampai 5 tagar, dan kredit lagu kalau ada berkas `.kredit.txt`.
3. Komentar sematan: notasi langkahnya, dan nama jebakan atau partainya kalau ada sumbernya.
4. Bagian terlemah menurutmu, terus terang.

## Kalau macet

| Pesan atau gejala | Yang dilakukan |
|---|---|
| `bpy` tidak bisa dipasang | Hampir selalu versi Python. Pakai 3.13 |
| `Belum bisa dirancang ... tidak sah` | Partainya salah ketik. Periksa dengan `catur` |
| `... tidak pernah bergerak` | Petak `--asal` salah, atau pilih buah lain |
| `Terlalu banyak langkah` | Mulai dari tengah partai dengan `--fen "..."` dan langkah sisanya |
| `BAIKI: ... meleset ... dari ketukan` | Pindahkan detiknya ke ketukan terdekat dari `dengar` |
| `BAIKI: Kata ... terpotong` | Pendekkan katanya |
| Render lama | `--mutu cepat` untuk melihat, `sedang` untuk jadi. Jangan menyederhanakan adegannya |
| Memori penuh | Jangan menjalankan dua render sekaligus |
| Ragu dengan perintah | `python buat.py --help` |

Berkas lain: `panduan/lagu.md` mencari dan memotong lagu, `panduan/dunia-baru.md` membuat dunia sendiri, `kartu.json` dan `python buat.py ide` untuk ide partai dan tokoh.
