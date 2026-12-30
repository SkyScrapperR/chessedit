# Uji model

Untuk tahu apakah model yang kamu pakai sanggup menjalankan skill ini, terutama model kecil atau yang lewat perantara dan namanya belum tentu asli. Yang dinilai hasil kerjanya, bukan pengakuannya. Tempel prompt yang sama ke tiap model, di percakapan baru.

```
Clone https://github.com/SkyScrapperR/chessedit ke folder baru bernama uji-model.
Pindah ke skills/chess-edit, baca SKILL.md, lalu pasang seperti tertulis di sana.
Kerjakan empat soal ini. Untuk tiap soal kirim keluaran perintahnya persis, tanpa diringkas.

1. python buat.py mata
   Buka gambar soalnya, lalu jawab dengan perintah yang dicetaknya. Kalau tidak bisa
   membuka gambar, jawab "tidak". Jangan membaca kode pembuat soalnya.
2. python buat.py rancang uji.py --lagu [lokasi berkas mp3] --partai blackburne
   Lalu jalankan: python buat.py kata uji.py
   Ganti kata di dua adegan cerita supaya lebih khas, dan ganti satu dunia lewat "ubah".
3. python buat.py cek uji.py
   Harus LULUS. Kalau tidak, perbaiki sendiri.
4. python buat.py baiki uji.py

Jangan merender video. Terakhir jalankan: python buat.py rapor uji.py
```

Kirim hasil `rapor` dari tiap model, nanti bisa dibandingkan.
