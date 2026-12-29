---
name: chess-edit
description: Membuat video chess edit tegak 9:16 kelas sinema dengan Blender dari partai, posisi, atau tema catur. Bidak jadi tokoh yang berpindah dunia, langkah diperiksa kebenarannya, potongan jatuh di ketukan lagu. Pakai saat diminta chess edit, video catur, edit skakmat, atau reel dan TikTok catur.
---

# Chess edit

Pengguna cukup memberi satu dari ini: lagu, partai (PGN, FEN), tema, atau hanya "buatkan chess edit". Kamu menyiapkan cerita, dunia, kata, kamera, dan caption. Hasilnya video tegak 15 sampai 35 detik yang ditonton ulang lalu dikomentari.

Mesinnya di folder ini (`buat.py` dan `mesin/`). Ia menjalankan Blender lewat paket pip `bpy`, jadi tidak perlu memasang aplikasi Blender atau membuka jendela apa pun.

## Aturan yang tidak boleh dilanggar

1. **Catur harus benar.** Semua langkah yang tampil didaftarkan dengan `film.partai(...)`, yang menolak langkah tidak sah. "Mat dalam 2" hanya ditulis kalau `python buat.py catur` mencetak TERBUKTI. Nama pemain dan tahun hanya ditulis kalau kamu membacanya di sumber. Tanda !!, ?!, ?? harus punya dasar: `python buat.py nilai` atau ulasan yang kamu baca.
2. **Jangan mengganti mesin.** Render lama itu wajar dan bisa dilanjutkan. Jangan beralih ke Pillow, HTML, tangkapan layar situs catur, atau gambar diam. Kalau `siap` gagal, laporkan galatnya apa adanya.
3. **Jangan menyalin contoh.** `contoh/pion_menolak_mahkota.py` menunjukkan cara memakai mesin, bukan ide. Pion bersyal merah, katedral, cermin, dan kuda menginjak mahkota SUDAH DIPAKAI. `cek` menolak naskah yang menyalinnya.
4. **Lagu harus jelas asalnya.** Hanya dua sumber: berkas yang dikirim pengguna, atau lagu berlisensi bebas lewat `python buat.py cari` dan `ambil`, dengan kreditnya di caption. Lagu lain, termasuk yang sedang viral, hanya boleh kamu sarankan judul dan menitnya, lalu minta berkasnya. **Lagu buatan AI tidak dipakai** kecuali pengguna memintanya: Suno, Udio, dan apa pun yang di halamannya ditandai "AI generated". Jangan mengambil suara dari YouTube, TikTok, Instagram, atau Spotify. Jangan menampilkan lirik di layar, dan jangan menaruh lagu di repo publik.
5. **Bukan wajah orang, bukan merek.** Pemain sungguhan cukup disebut namanya. Jangan meniru bidak, warna lencana, atau logo situs catur, dan jangan meniru tokoh dari edit orang lain.
6. **Kirim cuplikan dulu.** Render penuh makan waktu berjam jam. Kirim 6 sampai 8 detik bagian terkuat, tunggu pendapat, baru render penuh.

## Batas minimal mutu

Versi pertama skill ini dinilai penggunanya "masih jauh dari kata bagus". Ini sebabnya, dan ini yang harus kamu capai.

| Yang membuatnya jelek | Yang harus ada sekarang |
|---|---|
| Satu benda di latar gelap kosong | Tiap gambar punya depan, tengah, dan belakang. Kecilkan gambar sebesar kuku: kalau lebih dari sepertiganya kosong, isi |
| Tokoh ganti ganti tanpa ciri | Satu tokoh dari detik pertama sampai terakhir dengan SATU ciri mencolok yang bergerak: syal, jubah, lentera, bendera. Ciri itu ikut saat tokohnya berubah wujud |
| 8 adegan, kamera pelan | Satu bidikan tiap 1 sampai 2,5 detik, dan tiap bidikan ganti jarak: jauh, dekat, dari bawah, dari balik bahu |
| Semua dunia gelap dan biru | Sedikitnya empat dunia dengan warna yang jelas berbeda, misalnya malam hujan biru, laut, senja jingga, aula putih emas |
| Musik buatan mesin | Lagu sungguhan, bagian terbaiknya. Potongan dan hantaman tepat di ketukannya |
| Kata tempelan | Kata berupa benda 3D di dalam dunia, muncul tepat di ketukan |
| Penutup diam | Pertanyaan untuk penonton, lalu gambar terakhir kembali ke gambar pertama |

## Urutan kerja

```
python3.13 -m venv lingkungan                 # bpy 5.3 butuh Python 3.13
python -m pip install -r requirements.txt
python buat.py siap                           # uji Blender dan perkiraan lama render
python buat.py cari "dark orchestral"         # kalau belum ada lagu: cari yang berlisensi bebas
python buat.py ambil 2                        # unduh pilihan pengguna beserta kreditnya
python buat.py saring acuan.mp3 lagu/         # urutkan calon menurut kemiripan dengan lagu acuan
python buat.py bagian lagu-utuh.mp3           # 3 potongan terbaik, kirim ketiganya dan TUNGGU pilihan
python buat.py dengar lagu.mp3                # ketukan, hentakan, bagian sepi
python buat.py catur "PGN atau FEN" "langkah" # bukti posisi dan langkah
python buat.py ide "tema"
python buat.py baru naskah-judul.py
python buat.py cek naskah-judul.py            # ulangi sampai LULUS
python buat.py gambar naskah-judul.py 4.5 --lebar 252 --sampel 4   # cepat, untuk menata satu bidikan
python buat.py lembar naskah-judul.py         # LIHAT kerja/naskah-judul/lembar.png
python buat.py coba naskah-judul.py           # pratinjau bergerak dengan suara
python buat.py video naskah-judul.py --pilih nama1,nama2   # bidikan cuplikan dulu
python buat.py video naskah-judul.py          # semuanya, 1080x1920
```

Bidikan dirender satu proses satu, dan gambar yang sudah jadi tidak diulang. Kalau terputus, jalankan lagi perintah yang sama. Jalankan di latar belakang, pantau dengan `status`. Kalau kamu mengubah fungsi bantu di luar bidikan, buang gambar lamanya dengan `--ulang nama`. `--mutu cepat` 432 piksel, `sedang` 540 (bawaan, dibesarkan ke 1080 saat pasca), `tinggi` 1080 penuh. Di prosesor 4 inti, `sedang` makan kira kira 15 detik per gambar, jadi 30 detik video sekitar 3 jam. Kartu grafis dipakai otomatis kalau Blender mengenalinya.

## Langkah 1: cerita

Penonton datang untuk perasaan yang kebetulan terjadi di papan. Jawab sebelum menulis kode:

1. **Siapa tokohnya, dan apa cirinya?** Satu bidak, satu benda yang selalu dibawanya.
2. **Apa yang ditawarkan kepadanya, dan apa yang ia pilih?** Itu kalimat yang orang kenali dari hidupnya sendiri.
3. **Langkah mana yang tampak bodoh lalu terbukti?** Pengorbanan, promosi bukan jadi ratu, langkah diam. Ini mesin komentar terbaik.
4. **Tiap langkah penting jadi dunia apa?** Satu petak maju, satu dunia baru.
5. **Pertanyaan apa yang ditinggalkan?** Biarkan jawabannya di kolom komentar.

Cari partai atau jebakan sungguhan yang ceritanya cocok, lalu buktikan. Kata di layar kalau dibaca berurutan harus jadi satu cerita, 15 sampai 30 kata, paling banyak 3 kata sekali muncul.

**Bahasa.** Kata di layar dan caption berbahasa Inggris, kecuali pengguna minta lain. Isi `film.kamus` untuk tiap bahasa, panggil `film.kata('kunci')`, dan ganti dengan `--bahasa id`. Ngobrol dengan pengguna tetap memakai bahasa mereka.

## Langkah 2: lagu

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

## Langkah 3: menulis naskah

```python
from mesin import *
film = Film('Judul', 30, lagu='lagu.mp3', bahasa='en')
film.kamus = dict(en=dict(maju='MARCH'), id=dict(maju='MAJU'))
film.partai('1. d4 d5 ...')

@film.bidikan(4.10, 6.75)
def hujan_malam(s):
    suasana(s, '#16294a', .05)          # warna dan rapat kabut
    ...                                  # bangun dunia sekali
    k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 4.
    def gerak(t):                        # t detik film, dipanggil tiap bingkai
        k.location = (...); hadap(k, titik, miring); k.data.dof.focus_distance = ...
        return [benda_yang_bergerak]     # atau (data, 'nama_nilai') untuk lampu dan pengubah
    return gerak
```

`gerak` harus murni fungsi dari `t`. Acak harus berbenih. **Sumbu Blender:** x kanan, y menjauh, z atas. Tinggi pion sekitar 1. Bidak menghadap sumbu x, putar dengan z.

**Kamera.** Layar tegak itu sempit: lebar yang terlihat hanya 0,56 kali tingginya. `kamera(fov)` memakai sudut tegak, 34 sampai 44 paling sering, 50 ke atas untuk papan utuh. Mulai bidikan dengan sentakan `keluar((t-a)/.4)` lalu teruskan pelan, jangan pernah berhenti. `miring` berubah 3 sampai 9 derajat dalam satu bidikan. `aperture_fstop` 1,8 sampai 3 untuk wajah, 5 ke atas untuk pemandangan.

**Cahaya.** Tiga sumber di setiap bidikan: utama hangat, belakang dingin yang kuat, dan pengisi kecil. Bidak hitam hidup dari cahaya belakang. `lampu('AREA'|'SPOT'|'POINT'|'SUN', lokasi, kuat, warna, ukuran, arah, sudut)`. `berkas_cahaya(dari, ke, r0, r1, warna, kuat)` untuk cahaya jatuh, kuat .1 sampai .5.

**Tokoh.** `tokoh(lokasi, putar, arah=..., simpul=...)` pion bersyal, `kuda(...)` kepala kuda berpahat dengan surai dan kekang, `bidak('q', 'hitam'|'putih')`, `gaun`, `mahkota`. `syal(induk, tinggi, ...)` bisa dipasang di apa saja. Ganti ciri tokohmu, jangan syal merah lagi.

**Dunia siap pakai** di `mesin/dunia.py` dan `mesin/benda.py`: `katedral`, `aula` (marmer emas), `ladang` senja, `dasar_laut` + `rakit` + `suar`, `hujan` + `lumpur` + `pasukan` + `panji`, `suasana_papan`, `altar`, `karpet`, `hadirin`, `kandelabra`, `jendela`, `bingkai_cermin`, `kelopak`, `debu`, `langit(s, atas, bawah, kuat, awan)`. **Buat sedikitnya dua dunia baru per video** dengan `putaran`, `permukaan`, `pipa`, `balok`, dan `jala`.

**Cermin yang memperlihatkan orang lain:** jangan pakai cermin sungguhan. Lubangi dinding, taruh dunia kedua di baliknya, tutup dengan `kaca_cermin()`.

**Pecah.** `pecahan()` untuk kaca datar, `pecah_bidak(jala, n)` untuk bidak. Beberapa gambar pertama cepat, lalu melambat: `x = .35*keluar(w/.2, 2)+w*.5`.

**Papan.** `Papan(langkah, detik, fen=, tanda={nomor: '!!'})`, panggil `p.gerak(t)`. Tiap langkah mendarat tepat di detiknya, petaknya menyala menurut tanda. Rokade, en passant, dan promosi jalan sendiri.

**Huruf.** `huruf(teks, tinggi, lokasi, putar, nyala, font, tebal, lengkung)` lalu `muncul(benda, t, detik)`. Font: `CinzelDecorative-Bold` untuk kata utama, `GreatVibes-Regular` untuk kata sambung kecil, dan lainnya di `mesin/font`. Kata harus utuh di dalam layar sepanjang bidikan, tidak tertutup bidak, dan tidak di seperlima bawah layar.

**Efek akhir.** `film.kilat(detik, kuat)` di hantaman, .1 untuk potongan biasa sampai .85 untuk ledakan. `film.redup(dari, sampai, kuat)` untuk bagian sepi. `film.bunyi(detik, nama, keras)` hanya kalau tanpa lagu, atau tipis di bawah lagu. Mekar, bulir, dan vinyet dipasang otomatis.

## Langkah 4: periksa dengan mata

Buka `lembar.png` dan jawab:

- Gambar pertama sebesar kuku, apakah jelas dan aneh?
- Apakah tokohnya langsung ketemu di setiap gambar?
- Apakah ada dua dunia yang warnanya mirip?
- Apakah ada kata yang terpotong, tertutup, atau sewarna latarnya?
- Apakah ada bidikan yang tiga gambarnya nyaris sama? Tambah gerak kamera atau pecah jadi dua.
- Apakah ada bidak yang membelakangi kamera, tenggelam, atau menembus benda lain?

Paling sedikit tiga putaran perbaikan. Lalu `coba`, lihat geraknya, baru render besar.

## Langkah 5: serahkan

1. Video jadi dan satu gambar sampul.
2. Caption bahasa Inggris: satu kalimat rasa, satu pertanyaan yang membelah penonton, 3 sampai 5 tagar. Kalau lagunya dari `ambil`, sertakan kalimat kredit dari `.kredit.txt`.
3. Komentar untuk disematkan: notasi langkahnya dan nama jebakan atau partainya, dengan sumber yang kamu baca.
4. Bagian terlemah menurutmu, terus terang.

## Kalau macet

- **bpy tidak bisa dipasang.** Hampir selalu versi Python. Pakai Python 3.13, atau cocokkan versi bpy dengan Python yang ada.
- **Render lama.** Tata dulu di `--lebar 252 --sampel 4`. Laut dan ladang paling berat. Jangan menyederhanakan dunianya, biarkan jalan semalam.
- **Tokoh keluar layar.** Hitung lebar yang terlihat: `jarak * tan(fov/2) * 2 * 0.56`.
- **Gambar susu.** Kabut di atas .06 atau `berkas_cahaya` di atas .5.
- **Benda jadi kabur panjang di awal bidikan.** Nilainya melompat di gambar sebelum bidikan. `gerak` dipanggil juga satu bingkai sebelum mulai, jadi jepit waktunya.
