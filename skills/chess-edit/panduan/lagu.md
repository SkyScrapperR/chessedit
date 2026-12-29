# Lagu: mencari, memilih bagian, memetakan

Baca ini kalau belum ada lagu, kalau diminta "cari yang kayak referensi", atau kalau lagunya utuh dan harus dipotong. Kalau pengguna sudah memberi potongan 15 sampai 40 detik, langsung `rancang`.

**Belum ada lagu.** Tanyakan sekali: mau lagu bebas pakai, atau punya lagu sendiri. Untuk yang bebas, terjemahkan suasana cerita menjadi 2 sampai 4 kata Inggris dan coba beberapa pencarian, misalnya "dark orchestral epic", "sad piano choir", "phonk drift". Buka halaman tiap calon, pastikan lisensi di sana sama dengan yang dicetak, lalu tawarkan paling banyak lima dengan judul, pembuat, dan syaratnya. Unduh hanya yang dipilih. Lisensi ND selalu ditolak. `--sa` dan `--nc` hanya kalau pengguna setuju dengan syaratnya: SA membuat videonya ikut berlisensi sama, NC melarang video yang menghasilkan uang. Lagu bebas pun bisa kena klaim otomatis di platform, jadi simpan berkas `.kredit.txt`.

**"Cari yang kayak referensi".** Kerjakan sendiri, jangan mengembalikan pencarian ke pengguna:

1. Kenali lagunya. Baca nama sound di halaman TikTok atau Instagram referensinya, lalu cari judul dan penyanyinya di web untuk memastikan.
2. Tulis rasanya dalam 3 sampai 5 kata Inggris: suasana, vokal, alat musik. Contoh: "dark pop female vocal dramatic". Jangan menyederhanakan menjadi "epic" atau "orchestral": musik latar game hampir selalu dinilai jelek untuk edit.
3. Kumpulkan paling sedikit sepuluh calon yang sejenis dari musisi sungguhan. Vokal dicari kalau acuannya bervokal. Urutan sumbernya:
   - **NCS (ncs.io)** paling dulu. Lagunya sekelas rilisan biasa, banyak yang bervokal, dan halamannya menulis tempo, nada, dan suasana, jadi bisa disaring sebelum diunduh. Saring suasana Dark, Mysterious, Suspense, Epic. Aturannya per Desember 2026: gratis di video sendiri di TikTok, Instagram, dan YouTube, tandai @nocopyrightsounds dan tulis #ncs, lagu hanya boleh dipotong, tidak boleh diubah tempo atau suaranya. Baca lagi `ncs.io/usage-policy` sebelum memakai.
   - `cari` lalu `ambil 1 3 5 8` untuk lagu Creative Commons.
   - Pixabay hanya kalau dua itu tidak cukup. Banyak isinya buatan AI: buka halaman tiap lagu dan buang yang ditandai begitu.
   Unduh lewat tombol di halamannya kalau kamu memegang browser dan pengguna mengizinkan, atau beri tautannya. Curigai pembuat dengan ribuan unggahan. Periksa bahwa penyanyi atau pembuatnya memang punya jejak sebagai musisi, dan catat tahun rilisnya.
4. Kalau ada berkas acuannya, jalankan `python buat.py saring acuan.mp3 lagu/`. Ia membandingkan tempo, warna suara, ayunan keras dan pelan, hening sebelum hentakan, dan kepadatan pukulan, lalu memotong bagian terbaik dari tiga yang teratas. Patokannya: di bawah 0,4 dekat, sampai 0,55 lumayan, di atas itu jauh. Dua bagian dari lagu yang sama sekitar 0,2, dan musik orkes game yang ditolak pengguna sekitar 0,75. Yang JAUH jangan dikirim sebagai pilihan.
5. Kirim tiga potongan dengan judul, pembuat, lisensi, dan menit asalnya. Tambahkan paling banyak tiga judul berhak cipta yang paling mirip beserta tautan dengar resminya. Berkasnya tetap dari pengguna.

**Mau lagu viral.** Sebut judul, penyanyi, dan kira kira menit mana yang biasa dipakai kalau kamu membacanya di sumber. Minta berkasnya. Ingatkan bahwa menempelkan sound resmi dari dalam aplikasi TikTok atau Instagram biasanya lebih aman daripada lagu yang menyatu di video. Panjang dan awal videonya dibuat sama supaya sound itu bisa dipasang tepat.

**Lagunya utuh, lebih dari 40 detik.** Jangan memakai awal lagu begitu saja. Jalankan `bagian`, tambah `--lama` sesuai panjang cerita (15 sampai 35). Hasilnya di `<lagu>-bagian/`: `bagian-1.mp3` sampai `bagian-3.mp3` yang sudah terpotong di awal birama dan berakhir di birama utuh, `letak.png`, dan peta ketukannya. Kirim ketiga berkas dengan menit asal, letak drop, dan alasannya, lalu TUNGGU pilihan pengguna sebelum menulis naskah. Kalau pengguna menyebut menit sendiri, pakai `python buat.py potong lagu.mp3 1:12.5 --lama 28`. Kalau ketiganya ditolak, tanya menit yang mereka suka, jangan menebak terus.

**Sesudah lagunya pasti:**

1. Baca hasil `dengar`: ketukan, hentakan, dan bagian sepi.
2. Semua potongan jatuh di ketukan. `cek` menolak yang meleset lebih dari 0,07 detik.
3. Bagian sepi untuk gelap, sunyi, atau benda yang turun pelan. Hentakan terkeras sesudahnya untuk gambar terluas atau pecahan.
4. Bidak melompat serempak tiap ketukan jauh lebih terasa daripada kamera yang sekadar bergoyang.
5. Kamu mengukur, bukan mendengar. Katakan begitu, dan minta pengguna yang menilai rasanya.

Drop yang disebut `bagian` adalah tempat gambar terbesar. Lagu hasil `bagian` dan `potong` membawa peta ketukan dari lagu utuhnya, jadi jangan dihapus.

Tanpa lagu, `musik=dict(bpm=...)` membuat musik sederhana. Jujur saja bahwa itu tidak setara lagu sungguhan.
