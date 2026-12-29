# chessedit

Skill untuk membuat chess edit tegak 9:16 yang terasa seperti film. Papan datar bangun menjadi dunia 3D, buah catur menjadi tokoh, setiap langkah diperiksa kebenarannya, dan hantamannya jatuh di ketukan lagu.

![Contoh](skills/chess-edit/contoh/lembar.jpg)

Contoh jadi: [`skills/chess-edit/contoh/ratu_opera.mp4`](skills/chess-edit/contoh/ratu_opera.mp4)

## Pakai dengan agent AI

Tempel isi [`PROMPT-MULAI.md`](skills/chess-edit/PROMPT-MULAI.md) ke Hermes, Claude Code, atau agent lain yang bisa menjalankan perintah. Panduan lengkapnya di [`SKILL.md`](skills/chess-edit/SKILL.md). Untuk agent yang punya folder skill, salin folder `skills/chess-edit` ke sana.

## Pakai sendiri

```
git clone https://github.com/SkyScrapperR/chessedit
cd chessedit/skills/chess-edit
python -m pip install -r requirements.txt
python buat.py siap
python buat.py coba contoh/ratu_opera.py
python buat.py video contoh/ratu_opera.py
```

Perlu Python 3.10 ke atas dan kartu grafis dengan OpenGL 3.3, termasuk yang menyatu dengan prosesor. ffmpeg ikut terpasang lewat pip.

## Isi

| Bagian | Guna |
|---|---|
| `buat.py` | Semua perintah: periksa partai, dengar lagu, ide, cek, pratinjau, video |
| `mesin/` | Penggambar 3D, buah catur, dunia, teks, bunyi, pemeriksa langkah |
| `kartu.json` | Kartu ide supaya tiap video berbeda |
| `contoh/` | Satu naskah jadi beserta videonya |
| `../../uji/` | Uji logika catur dan galeri semua benda |

## Hak pakai bahan

Buah catur, dunia, musik contoh, dan bunyi dibuat oleh kode di repo ini. Huruf di `mesin/font` berlisensi SIL Open Font License, salinan lisensinya ada di folder yang sama. Lagu tidak disertakan. Partai contoh: Paul Morphy melawan Duke of Brunswick dan Count Isouard, Paris 1858 ([Opera Game](https://en.wikipedia.org/wiki/Opera_Game)).
