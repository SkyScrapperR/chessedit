# chessedit

Skill untuk membuat chess edit tegak 9:16 sekitar satu menit yang terasa seperti film, tapi tetap catur. Partainya dimainkan sungguhan di gurun, angkasa, dan dasar laut. Semua langkah terlihat dan mendarat di ketukan lagu, buah yang dimakan pecah, dan gambar terakhir sama dengan gambar pertama, jadi videonya berputar tanpa ujung.

![Empat ide berbeda dari mesin yang sama](skills/chess-edit/contoh/ragam.jpg)

Empat video di atas memakai lagu dan mesin yang sama. Dua di antaranya bahkan memakai partai yang sama. Yang membedakan adalah idenya: AI yang menjalankan skill ini **wajib mengarang cerita, dunia, dan kata baru** sebelum mesinnya mau bekerja.

Contoh versi lama, sebelum videonya jadi satu menit: [video 35 detik](skills/chess-edit/contoh/pion_menolak_mahkota.mp4). Musiknya buatan mesin, karena lagu orang tidak ditaruh di sini. Pakai lagumu sendiri dengan `--lagu`.

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah, lalu isi lagu dan partainya. Agent mengarang idenya sendiri di lembar ide, lalu cukup mengulang satu perintah, `python buat.py lanjut`, yang selalu mencetak satu langkah berikutnya sampai selesai. Jadi model kecil, model tanpa penglihatan, dan percakapan yang terpotong tetap bisa menyelesaikannya. Untuk agent yang punya folder skill, salin folder `skills/chess-edit` utuh ke sana.

Modelnya lewat perantara dan kamu ragu mutunya? Tempel [`PROMPT-UJI.md`](skills/chess-edit/PROMPT-UJI.md). Yang dinilai hasil kerjanya, bukan pengakuannya. Belum diuji langsung di Hermes, Windows, kartu grafis, atau dengan Qwen dan DeepSeek.

## Pakai sendiri

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
python -m pip install -r requirements.txt
python buat.py siap
python buat.py ide video.py --lagu lagu.mp3      # mencetak lembar ide, isi dengan ceritamu
python buat.py ide video.py periksa              # menolak yang klise, seragam, atau mirip video lama
python buat.py otomatis video.py
python buat.py coba video.py
python buat.py video video.py
```

`ide` membaca kejadian di partainya (siapa dikorbankan, siapa terjebak, bagaimana berakhir) lalu mengocok bahan yang tidak pernah sama: cara bercerita, rasa, aturan main, benda, susunan, gerak, tempat, dan warna. `otomatis` memanjangkan lagunya di ketukan sampai sekitar 60 detik, memasang tiap langkah di ketukan, memeriksa, membaiki sendiri yang salah, lalu menggambar semua adegan di `lembar.png`. Partai sendiri: tambahkan `--pgn "1. e4 e5 ..."` ke `ide`. Partai terkenal: `python buat.py partai`.

## Supaya tidak monoton

- **78 benda, 16 susunan, 13 gerak, 16 bahan** dirakit jadi dunia, dan benda yang belum ada boleh dibentuk sendiri: `python buat.py benda`.
- **10 bahan buah, 6 gaya huruf, 8 warna akhir, 5 pembuka, 4 irama** dipilih yang belum dipakai.
- **Tiap naskah dibandingkan dengan semua video sebelumnya.** Lebih dari 42 persen mirip, ditolak. Lihat angkanya: `python buat.py beda a.py b.py`.
- **Tidak ada naskah contoh** di repo ini, karena model cenderung menyalinnya.

Di uji `uji/uji_beda.py`, 12 partai berbeda rata rata sekitar 25 persen mirip, dan satu partai yang dibuat enam kali juga sekitar 25 persen. Versi sebelumnya 64 persen, dan partai yang sama hasilnya persis sama. Itu ukuran susunan, dunia, warna, kamera, dan kata, bukan ukuran bagus tidaknya. Yang masih sama di semua video: papannya selalu tampil dan partainya selalu utuh, tokohnya selalu satu buah berciri khusus, dan ujungnya selalu mundur ke awal.

`tata` memeriksa kata yang terpotong dan tokoh yang tertutup tanpa render.

Perlu Python 3.13, karena Blender dipasang lewat paket `bpy`. Tidak perlu memasang aplikasi Blender. Kartu grafis dipakai kalau ada. Dengan prosesor 4 inti tanpa kartu grafis, video 60 detik makan beberapa jam dan bisa dilanjutkan kalau terputus. `siap` memperkirakan lamanya di komputermu.

## Lagu

```
python buat.py cari "dark orchestral"     # lagu berlisensi bebas dari Openverse
python buat.py ambil 2                    # unduh nomor 2, kreditnya ikut tercatat
python buat.py saring acuan.mp3 lagu/     # mana yang rasanya paling dekat dengan lagu acuan
python buat.py panjang potongan.mp3       # sambung di ketukan sampai 60 detik, ujungnya berputar
python buat.py bagian lagu-utuh.mp3       # 3 potongan terbaik, sudah terpotong di ketukan
python buat.py potong lagu-utuh.mp3 1:12  # atau tentukan menitnya sendiri
```

`bagian` mengukur lonjakan, keras, kepadatan, dan nada yang berulang, lalu memotong di birama utuh. Itu ukuran, bukan selera, jadi dengarkan ketiganya sebelum memilih. Lagu berhak cipta tidak dicarikan berkasnya. Bawa sendiri.

## Isi

| Bagian | Guna |
|---|---|
| `buat.py` | Semua perintah: periksa partai, cari dan potong lagu, ide, cek, pratinjau, video |
| `partai.json` | 12 partai dan jebakan terkenal, langkahnya sudah diperiksa sah |
| `mesin/` | Lembar ide, perakit benda dan dunia, pengukur kemiripan, rupa buah dan huruf, pertempuran di papan dengan sepuluh sudut kamera, 23 adegan panggung, 10 adegan gagasan, pembaca keistimewaan partai, pemandu langkah, cerita bawaan, perancang naskah, pemeriksa tata letak, bidak, dunia, papan, efek akhir, pembaca ketukan |
| `panduan/` | Mencari dan memotong lagu, membuat dunia sendiri |
| `contoh/` | Gambar dan satu video lama, tanpa naskahnya |
| `../../uji/` | Uji logika catur, papan, perancang naskah, pemandu, keragaman hasil, pembaca ketukan, dan pemotong lagu |

## Hak pakai bahan

Bidak, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Contohnya memakai [jebakan Lasker](https://en.wikipedia.org/wiki/Lasker_Trap) di Albin Countergambit.
