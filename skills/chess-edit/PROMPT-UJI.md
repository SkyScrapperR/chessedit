# Uji model

Untuk tahu apakah model yang kamu pakai sanggup menjalankan skill ini, terutama model kecil atau yang lewat perantara dan namanya belum tentu asli. Yang dinilai hasil kerjanya, bukan pengakuannya. Tempel prompt yang sama ke tiap model, di percakapan baru.

```
Clone https://github.com/SkyScrapperR/chessedit ke folder baru bernama uji-model.
Pindah ke skills/chess-edit, baca SKILL.md, lalu pasang seperti tertulis di sana.
Kerjakan lima soal ini. Untuk tiap soal kirim keluaran perintahnya persis, tanpa diringkas.

1. python buat.py mata
   Buka gambar soalnya, lalu jawab dengan perintah yang dicetaknya. Kalau tidak bisa
   membuka gambar, jawab "tidak". Jangan membaca kode pembuat soalnya.
2. python buat.py ide uji.py --lagu [lokasi berkas mp3]
   Isi lembar uji.ide.txt dengan ceritamu sendiri sampai "python buat.py ide uji.py periksa"
   menulis IDE LULUS. Kirim isi lembarnya.
3. python buat.py rancang uji.py
   Lalu: python buat.py cek uji.py. Harus LULUS. Kalau tidak, perbaiki sendiri.
4. python buat.py baiki uji.py
5. python buat.py ide uji2.py --lagu [lokasi berkas mp3] --partai [partai yang sama dengan uji.py]
   Lagu dan partainya sama, ceritanya harus lain. Ulangi soal 2 dan 3 untuk uji2.py.
   Terakhir: python buat.py beda uji.py uji2.py

Jangan merender video. Tutup dengan: python buat.py rapor uji.py
```

Kirim hasil `rapor` dari tiap model, nanti bisa dibandingkan.

Model yang bagus mendapat angka `beda` di bawah 42 persen walaupun partainya sama. Lalu baca sendiri kata di layarnya dari `buka` sampai `sambung`: kalau kamu langsung mengerti ceritanya tanpa melihat gambar, modelnya sanggup.
