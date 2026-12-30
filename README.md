# chessedit

Skill untuk membuat chess edit tegak 9:16 sekitar satu menit yang terasa seperti film, tapi tetap catur. Partainya dimainkan sungguhan di gurun, angkasa, dan dasar laut. Semua langkah terlihat dan mendarat di ketukan lagu, buah yang dimakan pecah, dan gambar terakhir sama dengan gambar pertama, jadi videonya berputar tanpa ujung.

![Contoh](skills/chess-edit/contoh/lembar.jpg)

Contoh versi lama, sebelum videonya jadi satu menit: [`pion_menolak_mahkota.mp4`](skills/chess-edit/contoh/pion_menolak_mahkota.mp4). Musiknya buatan mesin, karena lagu orang tidak ditaruh di sini. Pakai lagumu sendiri dengan `--lagu`.

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah, lalu isi lagu dan partainya. Agent cukup mengulang satu perintah, `python buat.py lanjut`, yang selalu mencetak satu langkah berikutnya sampai selesai. Jadi model kecil, model tanpa penglihatan, dan percakapan yang terpotong tetap bisa menyelesaikannya. Untuk agent yang punya folder skill, salin folder `skills/chess-edit` utuh ke sana.

Modelnya lewat perantara dan kamu ragu mutunya? Tempel [`PROMPT-UJI.md`](skills/chess-edit/PROMPT-UJI.md). Yang dinilai hasil kerjanya, bukan pengakuannya. Belum diuji langsung di Hermes, Windows, kartu grafis, atau dengan Qwen dan DeepSeek.

## Pakai sendiri

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
python -m pip install -r requirements.txt
python buat.py siap
python buat.py otomatis video.py --lagu lagu.mp3
python buat.py coba video.py
python buat.py video video.py
```

`otomatis` memanjangkan lagunya di ketukan sampai sekitar 60 detik, memilih partai yang belum dipakai, menulis cerita, memasang tiap langkah di ketukan, memeriksa, membaiki sendiri yang salah, lalu menggambar semua adegan di `lembar.png`. Partai sendiri: tambahkan `--pgn "1. e4 e5 ..."`. Partai terkenal: `python buat.py partai`.

Cerita dan papannya bergantian. Pertempuran berlangsung di dunia yang sama dengan adegan ceritanya, dan adegannya lahir dari kejadian di papan: buah terikat jadi rantai yang putus, mat sesak jadi bola kaca yang retak, promosi jadi bayangan ratu.

Bikin dunia sendiri tanpa menulis kode, dari lima kata:

```
python buat.py ubah kuda.py 6 tempat=perpustakaan cahaya=emas benda=jam aksi=diam kamera=naik
```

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
| `mesin/` | Pertempuran di papan dengan tujuh sudut kamera, 23 adegan panggung, 10 adegan gagasan, perakit dunia, pembaca keistimewaan partai, pemandu langkah, cerita bawaan, perancang naskah, pemeriksa tata letak, bidak, dunia, papan, efek akhir, pembaca ketukan |
| `panduan/` | Mencari dan memotong lagu, membuat dunia sendiri |
| `kartu.json` | Kartu ide supaya tiap video berbeda |
| `contoh/` | Satu naskah jadi beserta videonya |
| `../../uji/` | Uji logika catur, papan, perancang naskah, pemandu, pembaca ketukan, dan pemotong lagu |

## Hak pakai bahan

Bidak, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Contohnya memakai [jebakan Lasker](https://en.wikipedia.org/wiki/Lasker_Trap) di Albin Countergambit.
