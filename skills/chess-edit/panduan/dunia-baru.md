# Membuat dunia dan bidikan sendiri

Baca ini hanya kalau lembar ide dan benda buatan sendiri (`python buat.py benda bentuk`) belum cukup.

Adegan siap pakai dan bidikan buatan sendiri boleh dicampur dalam satu naskah. Tambahkan bidikan buatanmu dengan `@film.bidikan(dari, sampai)`, di detik yang belum dipakai adegan lain. Cara membangun ruang bisa dibaca di `mesin/gagasan.py`, tapi jangan menyalin gambarnya: ambil tekniknya, ganti bendanya.

Supaya tokoh sama dengan adegan lain, pakai `film.tokoh.buat((x, y, z), putar)`. Hasilnya setinggi pion, dan kalau tokohmu benda atau makhluk (`wujud=`), wajah dan kakinya ikut. Lawannya: `film.tokoh.musuhnya((x, y, z), putar, tinggi=1.2)`.

```python
from mesin import *
film = Film('Judul', 60, lagu='lagu.mp3', bahasa='en')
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

**Tokoh.** `tokoh(lokasi, putar, arah=..., simpul=...)` pion bersyal, `kuda(...)` kepala kuda berpahat dengan surai dan kekang, `bidak('q', 'hitam'|'putih')`, `gaun`, `mahkota`. `syal(induk, tinggi, ...)` bisa dipasang di apa saja. Untuk tokoh yang bukan buah catur, tulis `wujud=` di `film.tokoh`, daftarnya di `python buat.py benda tokoh`.

**Dunia siap pakai** di `mesin/dunia.py` dan `mesin/benda.py`: `katedral`, `aula` (marmer emas), `ladang` senja, `dasar_laut` + `rakit` + `suar`, `hujan` + `lumpur` + `pasukan` + `panji`, `suasana_papan`, `altar`, `karpet`, `hadirin`, `kandelabra`, `jendela`, `bingkai_cermin`, `kelopak`, `debu`, `langit(s, atas, bawah, kuat, awan)`, `petir(dari, ke, [detik])`. **Buat sedikitnya dua dunia baru per video** dengan `putaran`, `permukaan`, `pipa`, `balok`, dan `jala`.

**Cermin yang memperlihatkan orang lain:** jangan pakai cermin sungguhan. Lubangi dinding, taruh dunia kedua di baliknya, tutup dengan `kaca_cermin()`.

**Pecah.** `pecahan()` untuk kaca datar, `pecah_bidak(jala, n)` untuk bidak. Beberapa gambar pertama cepat, lalu melambat: `x = .35*keluar(w/.2, 2)+w*.5`.

**Papan.** `Papan(langkah, detik, fen=, tanda={nomor: '!!'})`, panggil `p.gerak(t)`. Tiap langkah mendarat tepat di detiknya, petaknya menyala menurut tanda. Rokade, en passant, dan promosi jalan sendiri.

**Huruf.** `huruf(teks, tinggi, lokasi, putar, nyala, font, tebal, lengkung)` lalu `muncul(benda, t, detik)`. `lebar=` membatasi lebar kata, `alas=.3` sampai `.9` menaruh bayangan lembut di belakangnya supaya terbaca di depan kaca patri atau langit terang. Font: `CinzelDecorative-Bold` untuk kata utama, `GreatVibes-Regular` untuk kata sambung kecil, dan lainnya di `mesin/font`. Kata harus utuh di dalam layar sepanjang bidikan, tidak tertutup bidak, dan tidak di seperlima bawah layar.

**Efek akhir.** `film.kilat(detik, kuat)` di hantaman, .1 untuk potongan biasa sampai .85 untuk ledakan. Yang .25 ke atas otomatis menghentak lensa. `film.sapu(detik, 'kiri'|'kanan'|'atas'|'bawah')` tepat di potongan membuat sapuan cepat, tiga sampai enam per film cukup. `film.guncang(dari, sampai, kuat)` untuk badai dan raksasa. `Film(denyut=1.)` mengatur denyut lensa di awal birama, 0 mematikannya. `film.redup(dari, sampai, kuat)` untuk bagian sepi. `film.bunyi(detik, nama, keras)` hanya kalau tanpa lagu, atau tipis di bawah lagu. Mekar, bulir, dan vinyet dipasang otomatis.

## Kalau macet

- **Tokoh keluar layar.** Hitung lebar yang terlihat: `jarak * tan(fov/2) * 2 * 0.56`. `python buat.py tata` memeriksanya tanpa render.
- **Gambar susu.** Kabut di atas .06 atau `berkas_cahaya` di atas .5.
- **Benda kabur panjang di awal bidikan.** Nilainya melompat di gambar sebelum bidikan. `gerak` dipanggil juga satu bingkai sebelum mulai, jadi jepit waktunya.
- **Sesudah mengubah fungsi bantu di luar bidikan** buang gambar lama dengan `--ulang nama`.
