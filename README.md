# chessedit

Skill untuk membuat chess edit tegak 9:16 sekitar satu menit yang terasa seperti film, tapi tetap catur. Tokohnya boleh apa saja: benda dapur, hewan, alat musik, mesin, atau makhluk yang belum pernah ada. Papannya sungguhan, langkahnya sah, semuanya mendarat di ketukan lagu, dan gambar terakhir sama dengan gambar pertama, jadi videonya berputar tanpa ujung.

![Beberapa video dari mesin yang sama](skills/chess-edit/contoh/ragam.jpg)

Semua gambar di atas memakai lagu dan mesin yang sama. Yang membedakan adalah idenya: AI yang menjalankan skill ini **wajib mengarang tokoh, cerita, dunia, dan kata baru** sebelum mesinnya mau bekerja, dan ide yang lemah ditolak.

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

`ide` mengukur lagunya (tempo, nada, bagian sepi dan keras, hening, hentakan terbesar), memilih cara main yang belum lama dipakai, lalu mengocok bahan yang tidak pernah sama: cara bercerita, rasa, benda, badan tokoh, susunan, gerak, tempat, dan warna. `otomatis` memanjangkan lagunya di ketukan sampai sekitar 60 detik, memasang tiap langkah di ketukan, memeriksa, membaiki sendiri yang salah, lalu menggambar semua adegan di `lembar.png`. Partai sendiri: tambahkan `--pgn "1. e4 e5 ..."` ke `ide`. Partai terkenal: `python buat.py partai`.

## Tokoh, cara main, dan ide

- **Tokoh apa saja.** 78 benda bawaan, atau benda buatanmu sendiri, diberi mata, kaki, tangan, telinga, sayap, ekor, mulut. Lawannya juga. `python buat.py benda tokoh`
- **8 cara main.** Lima dari partai sungguhan: penuh, mundur dari akhirnya, tebak langkahnya, jalan yang salah, dari mata satu tokoh. Tiga papannya dibuat mesin, baru tiap kali: menyelinap tanpa terlihat, memakan semua, menginjak semua petak. `python buat.py mainan`
- **7 bentuk papan, 7 gaya gerak, 7 nasib buah yang dimakan, 5 cara kembali ke awal**, diacak dan mendahulukan yang paling lama tidak dipakai.
- **Berangkat dari lagu.** Adegan tenang jatuh di bagian sepi, yang liar di bagian keras, dan kejadian terbesar di hentakan terbesar. `cek` memberi nilai kecocokan, di bawah 60 ditolak.
- **Tiga calon ide, dua dibunuh.** Mesin menilai apakah ada tokoh yang mau sesuatu, ada halangan, ada akhir yang tidak disangka, dan apakah kata di layar terbaca sebagai satu cerita. Di bawah 72 harus dikarang ulang.
- **Tiap naskah dibandingkan dengan semua video sebelumnya.** Lebih dari 42 persen mirip, ditolak. Lihat angkanya: `python buat.py beda a.py b.py`.

Di uji `uji/uji_beda.py`, 12 video berturut turut memakai 8 cara main dan rata rata sekitar 20 persen mirip. Itu ukuran susunan, dunia, tokoh, warna, kamera, dan kata, bukan ukuran bagus tidaknya. Yang masih sama di semua video: papan catur selalu tampil, tiap langkah diberi cincin dan notasi, dan ujungnya selalu kembali ke awal.

**Batasnya.** Mesin mengukur bunyi, tidak mengerti lirik atau vokal. Kalau lagunya bercerita, beri tahu dengan `--tema "tentang apa"`. Nilai mutu ide juga cuma memeriksa bahan sebuah cerita. Lucu atau menyentuh tetap dinilai manusia.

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
| `partai.json` | 12 partai dan jebakan terkenal, langkahnya sudah diperiksa sah. Tiga cara main lain membuat papannya sendiri |
| `mesin/` | Lembar ide, pembuat tokoh, cara main dan pembuat papan, pencocok lagu, perakit benda dan dunia, pengukur kemiripan, rupa buah dan huruf, pertempuran di papan dengan sebelas sudut kamera, 23 adegan panggung, 10 adegan gagasan, pembaca keistimewaan partai, pemandu langkah, cerita bawaan, perancang naskah, pemeriksa tata letak, bidak, dunia, papan, efek akhir, pembaca ketukan |
| `panduan/` | Mencari dan memotong lagu, membuat dunia sendiri |
| `contoh/` | Gambar dan satu video lama, tanpa naskahnya |
| `../../uji/` | Uji logika catur, papan, perancang naskah, pemandu, keragaman hasil, pembaca ketukan, dan pemotong lagu |

## Hak pakai bahan

Bidak, tokoh, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Contohnya memakai [jebakan Lasker](https://en.wikipedia.org/wiki/Lasker_Trap) di Albin Countergambit.
