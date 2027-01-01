# chessedit

Skill untuk membuat chess edit tegak 9:16 sekitar satu menit yang terasa seperti film, tapi tetap catur. Partai sungguhan dimainkan di papan 3D di dunia yang gelap dan megah, dan tiap buah yang mendarat berbunyi. Satu buah jadi tokoh utama dengan syal menyala yang sama dari awal sampai akhir. Di saat saat pentingnya, buah catur yang benar benar ada di sana jadi tokoh berkostum dan memainkan kejadiannya. Semua langkah sah, semuanya mendarat di ketukan lagu, dan gambar terakhir sama dengan gambar pertama, jadi videonya berputar tanpa ujung.

Repo ini sengaja tidak memuat naskah atau video contoh. Contoh selalu disalin, padahal yang dicari video yang belum pernah ada.

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah, lalu isi lagunya. Agent menulis ceritanya di lembar ide, lalu cukup mengulang satu perintah, `python buat.py lanjut`, yang selalu mencetak satu langkah berikutnya sampai selesai. Jadi model kecil, model tanpa penglihatan, dan percakapan yang terpotong tetap bisa menyelesaikannya. Untuk agent yang punya folder skill, salin folder `skills/chess-edit` utuh ke sana.

Modelnya lewat perantara dan kamu ragu mutunya? Tempel [`PROMPT-UJI.md`](skills/chess-edit/PROMPT-UJI.md). Yang dinilai hasil kerjanya, bukan pengakuannya. Belum diuji langsung di Hermes, Windows, kartu grafis, atau dengan GPT, Qwen, dan DeepSeek.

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

Partai sendiri: tambahkan `--pgn "1. e4 e5 ..."` ke `ide`. Gambit dan partai terkenal: `python buat.py partai`, lalu `--partai NAMA`.

Perlu Python 3.13, karena Blender dipasang lewat paket `bpy`. Tidak perlu memasang aplikasi Blender. Kartu grafis dipakai kalau ada. Dengan prosesor 4 inti tanpa kartu grafis, video 60 detik makan sekitar tiga jam dan bisa dilanjutkan kalau terputus. `siap` memperkirakan lamanya di komputermu.

## Cara kerjanya

- **Partainya berganti.** 30 partai bawaan: gambit, jebakan, pengorbanan, mat, promosi, dan partai terkenal, masing masing dengan sumbernya. Yang belum pernah dipakai didahulukan.
- **Adegannya lahir dari langkahnya.** Mesin mencari peristiwa terkuat: korban, umpan, garpu, pin, skak ganda, raja yang terpaksa keluar, promosi, mat. Pemain dan letaknya di adegan diambil dari papan, jadi partai lain menghasilkan adegan lain.
- **Suasananya dipilih penulis cerita.** 12 ruang, 8 cahaya, 7 kamera, 6 pakaian, 8 warna kain, 6 warna papan, 7 bahan buah, 6 gaya huruf. Usulannya dikocok dan mendahulukan yang lama tidak dipakai.
- **Papannya selalu terbaca.** Juru kamera menghitung sudut yang tidak membuat buah saling menutupi, lalu bergerak mengikuti langkahnya. Ancaman diberi panah, korban diberi sorotan, petak lari raja yang tertutup diberi silang.
- **Bunyinya bunyi catur.** Melangkah, makan, skak, rokade, promosi, dan skakmat disusun dari satu ketukan kayu yang sama, jadi bedanya terdengar tanpa berganti bunyi. Lagunya mengalah sebentar di tiap pendaratan supaya bunyinya selalu terdengar.
- **Yang lemah ditahan.** Sebelum render penuh, tiap adegan digambar kecil dan dinilai: terang dan besarnya tokoh, bedanya dengan latar, keterbacaan kata, langkah yang keluar layar atau tertutup. Yang lemah diganti otomatis, dan `video` menolak jalan sebelum lulus.
- **Berangkat dari lagu.** Dari 40 cara membagi waktu dipilih yang langkah pentingnya jatuh di hentakan terkeras. `cek` memberi nilai kecocokan, di bawah 60 ditolak.
- **Tiap naskah dibandingkan dengan semua video sebelumnya.** Lebih dari 42 persen mirip, ditolak. Lihat angkanya: `python buat.py beda a.py b.py`.

Di uji `uji/uji_ide.py`, 30 partai disusun untuk empat lagu berbeda tempo dan semuanya lulus. Dua belas video berturut turut memakai dua belas partai dan rata rata 20 persen mirip. Itu ukuran partai, ruang, cahaya, kamera, kostum, dan susunan, bukan ukuran bagus tidaknya. Yang masih sama di semua video: papan 3D, gaya gelap, cincin di tiap langkah, dan ujung yang memutar balik.

**Batasnya.** Mesin mengukur bunyi, tidak mengerti lirik atau vokal. Pemeriksa ide hanya tahu bahan sebuah cerita: ada tokoh, halangan, akhir, dan kata yang cocok dengan partainya. Bagus atau tidaknya tetap dinilai manusia.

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
| `buat.py` | Semua perintah: partai, cari dan potong lagu, ide, cek, pratinjau, video |
| `partai.json` | 30 partai dan jebakan, langkahnya sudah diperiksa sah, dengan sumbernya |
| `mesin/peristiwa.py` | Pembaca partai: menemukan kejadian yang pantas jadi adegan |
| `mesin/sutradara.py` | Membagi waktu lagu, menaruh langkah di ketukan, menulis naskah |
| `mesin/juru.py`, `mesin/papan.py` | Juru kamera dan papan 3D |
| `mesin/panggung.py`, `mesin/lakon.py` | Susunan pemain, kostum, dan ruang tertutup |
| `mesin/alam.py` | Alam terbuka: ladang senja, laut badai, medan membara, lautan awan |
| `mesin/suara.py` | Bunyi bidak dan penyatuan dengan lagu |
| `mesin/ide.py`, `mesin/beda.py` | Lembar ide dan pengukur kemiripan |
| `panduan/` | Mencari dan memotong lagu, menulis adegan sendiri |
| `uji/` | Uji logika catur, papan, penyusun, keragaman, dan pemandu |

## Hak pakai bahan

Bidak, kostum, ruang, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Langkah partai adalah catatan sejarah, sumbernya ditulis di `partai.json`.
