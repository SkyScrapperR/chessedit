# chessedit

Skill untuk membuat chess edit tegak 9:16 yang terasa seperti film. Bidak catur jadi tokoh yang berpindah dunia, dirender dengan Blender, setiap langkah diperiksa kebenarannya, dan setiap potongan jatuh di ketukan lagu.

![Contoh](skills/chess-edit/contoh/lembar.jpg)

Contoh jadi: [`pion_menolak_mahkota.mp4`](skills/chess-edit/contoh/pion_menolak_mahkota.mp4). Musiknya buatan mesin, karena lagu orang tidak ditaruh di sini. Pakai lagumu sendiri dengan `--lagu`.

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah, lalu isi lagu dan partainya. Agent cukup mengulang satu perintah, `python buat.py lanjut`, yang selalu mencetak satu langkah berikutnya sampai selesai. Jadi model kecil, model tanpa penglihatan, dan percakapan yang terpotong tetap bisa menyelesaikannya. Untuk agent yang punya folder skill, salin folder `skills/chess-edit` utuh ke sana.

Modelnya lewat perantara dan kamu ragu mutunya? Tempel [`PROMPT-UJI.md`](skills/chess-edit/PROMPT-UJI.md). Yang dinilai hasil kerjanya, bukan pengakuannya. Belum diuji langsung di Hermes, Windows, atau kartu grafis.

## Pakai sendiri

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
python -m pip install -r requirements.txt
python buat.py siap
python buat.py rancang kuda.py --lagu lagu.mp3 --asal b8 --pgn "1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3#"
python buat.py cek kuda.py
python buat.py tata kuda.py
python buat.py lembar kuda.py
python buat.py video kuda.py
```

Atau ulangi saja `python buat.py lanjut kuda.py`. `rancang` membaca ketukan lagu dan keistimewaan partainya, lalu menulis satu naskah lengkap: potongan di ketukan, langkah kunci di hentakan, dan adegan yang lahir dari kejadian di papan. Buah terikat jadi rantai yang putus, mat sesak jadi bola kaca yang retak, promosi jadi bayangan ratu. Kamu tinggal mengganti katanya.

Bikin dunia sendiri tanpa menulis kode, dari lima kata:

```
python buat.py ubah kuda.py 6 tempat=perpustakaan cahaya=emas benda=jam aksi=diam kamera=naik
```

`tata` memeriksa kata yang terpotong dan tokoh yang tertutup tanpa render.

Perlu Python 3.13, karena Blender dipasang lewat paket `bpy`. Tidak perlu memasang aplikasi Blender. Kartu grafis dipakai kalau ada. Dengan prosesor 4 inti, video 35 detik makan sekitar 3 jam dan bisa dilanjutkan kalau terputus.

## Lagu

```
python buat.py cari "dark orchestral"     # lagu berlisensi bebas dari Openverse
python buat.py ambil 2                    # unduh nomor 2, kreditnya ikut tercatat
python buat.py saring acuan.mp3 lagu/     # mana yang rasanya paling dekat dengan lagu acuan
python buat.py bagian lagu-utuh.mp3       # 3 potongan terbaik, sudah terpotong di ketukan
python buat.py potong lagu-utuh.mp3 1:12  # atau tentukan menitnya sendiri
```

`bagian` mengukur lonjakan, keras, kepadatan, dan nada yang berulang, lalu memotong di birama utuh. Itu ukuran, bukan selera, jadi dengarkan ketiganya sebelum memilih. Lagu berhak cipta tidak dicarikan berkasnya. Bawa sendiri.

## Isi

| Bagian | Guna |
|---|---|
| `buat.py` | Semua perintah: periksa partai, cari dan potong lagu, ide, cek, pratinjau, video |
| `mesin/` | 23 adegan panggung, 10 adegan gagasan, perakit dunia, pembaca keistimewaan partai, pemandu langkah, perancang naskah, pemeriksa tata letak, bidak, dunia, papan, efek akhir, pembaca ketukan |
| `panduan/` | Mencari dan memotong lagu, membuat dunia sendiri |
| `kartu.json` | Kartu ide supaya tiap video berbeda |
| `contoh/` | Satu naskah jadi beserta videonya |
| `../../uji/` | Uji logika catur, papan, perancang naskah, pemandu, pembaca ketukan, dan pemotong lagu |

## Hak pakai bahan

Bidak, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Contohnya memakai [jebakan Lasker](https://en.wikipedia.org/wiki/Lasker_Trap) di Albin Countergambit.
