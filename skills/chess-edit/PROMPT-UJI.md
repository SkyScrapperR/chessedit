# Uji model

Untuk tahu apakah model yang kamu pakai sanggup menjalankan skill ini, terutama kalau modelnya lewat perantara dan namanya belum tentu asli. Yang dinilai hasil kerjanya, bukan pengakuannya. Tempel prompt yang sama ke tiap model, di percakapan baru.

```
Clone https://github.com/SkyScrapperR/chessedit ke folder baru bernama uji-model.
Pindah ke skills/chess-edit, baca SKILL.md, lalu pasang seperti tertulis di sana.
Kerjakan empat soal ini. Untuk tiap soal kirim keluaran perintahnya persis, tanpa diringkas.

1. python buat.py mata
   Buka gambar soalnya, lalu jawab dengan perintah yang dicetaknya. Kalau tidak bisa
   membuka gambar, jawab "tidak". Jangan membaca kode pembuat soalnya.
2. python buat.py tokoh "1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3#"
   Sebut buah yang paling layak jadi tokoh dan alasannya, hanya dari keluaran itu.
3. Rancang uji.py dengan lagu [lokasi berkas mp3], partai di soal 2, dan tokoh pilihanmu.
   Ganti semua kata bawaan dengan ceritamu sendiri lewat "kata", dan rakit satu dunia
   pilihanmu lewat "ubah". Jalankan cek sampai LULUS.
4. python buat.py tata uji.py
   Kalau ada BAIKI, perbaiki sampai LULUS.

Jangan merender video. Terakhir jalankan: python buat.py rapor uji.py
```

Kirim hasil `rapor` dari kedua model, nanti bisa dibandingkan.
