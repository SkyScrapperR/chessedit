# chessedit

Skill untuk membuat chess edit tegak 9:16 yang terasa seperti film. Bidak catur jadi tokoh yang berpindah dunia, dirender dengan Blender, setiap langkah diperiksa kebenarannya, dan setiap potongan jatuh di ketukan lagu.

![Contoh](skills/chess-edit/contoh/lembar.jpg)

Contoh jadi: [`pion_menolak_mahkota.mp4`](skills/chess-edit/contoh/pion_menolak_mahkota.mp4). Musiknya buatan mesin, karena lagu orang tidak ditaruh di sini. Pakai lagumu sendiri dengan `--lagu`.

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah. Panduan lengkapnya di [`SKILL.md`](skills/chess-edit/SKILL.md). Untuk agent yang punya folder skill, salin folder `skills/chess-edit` ke sana.

## Pakai sendiri

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
python -m pip install -r requirements.txt
python buat.py siap
python buat.py gambar contoh/pion_menolak_mahkota.py 11.5 32.4
python buat.py video contoh/pion_menolak_mahkota.py --lagu lagumu.mp3
```

Perlu Python 3.13, karena Blender dipasang lewat paket `bpy`. Tidak perlu memasang aplikasi Blender. Kartu grafis dipakai kalau ada. Dengan prosesor 4 inti, video 35 detik makan sekitar 3 jam dan bisa dilanjutkan kalau terputus.

## Isi

| Bagian | Guna |
|---|---|
| `buat.py` | Semua perintah: periksa partai, dengar lagu, ide, cek, pratinjau, video |
| `mesin/` | Bidak, kuda berpahat, kain, dunia, papan, efek akhir, pembaca ketukan |
| `kartu.json` | Kartu ide supaya tiap video berbeda |
| `contoh/` | Satu naskah jadi beserta videonya |
| `../../uji/` | Uji logika catur, papan, dan pembaca ketukan |

## Hak pakai bahan

Bidak, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Contohnya memakai [jebakan Lasker](https://en.wikipedia.org/wiki/Lasker_Trap) di Albin Countergambit.
