# Menulis adegan sendiri dengan kode

Baca ini hanya kalau `papan` dan `peran` belum cukup, dan kamu sanggup menulis Python. Bidikan buatanmu boleh dicampur dengan adegan lain di naskah yang sama: hapus satu baris `D.peran(...)`, lalu pakai detik yang sama persis.

```python
@film.bidikan(DARI, SAMPAI)
def nama_adegan(s):
    suasana(s, WARNA_KABUT, RAPAT)       # RAPAT sekitar .02 sampai .06
    ...                                  # bangun ruangnya sekali
    k = kamera(SUDUT); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = BUKAAN
    def gerak(t):                        # t detik film, dipanggil tiap gambar
        k.location = ...; hadap(k, TITIK, MIRING); k.data.dof.focus_distance = JARAK
        return [BENDA_YANG_BERGERAK]     # atau (data, 'nama_nilai') untuk lampu
    return gerak
```

**Aturan yang tidak boleh ditawar.** Adegannya harus berangkat dari satu langkah di partai itu: siapa di sana, siapa mengancam siapa. Tokohnya tetap buah catur. Gaya gelap dan megah tetap dijaga. `gerak` murni fungsi dari `t`, acak harus berbenih.

**Sumbu.** x kanan, y menjauh, z atas. Tinggi pion sekitar 1. Layar tegak itu sempit: lebar yang terlihat hanya 0,56 kali tingginya.

**Kamera.** `kamera(sudut)` 34 sampai 44 paling sering. Jangan pernah berhenti total. `miring` berubah 3 sampai 9 derajat dalam satu bidikan. Bukaan 1,8 sampai 3 untuk wajah, 5 ke atas untuk ruang.

**Cahaya.** Tiga sumber: utama hangat, belakang dingin yang kuat, pengisi kecil. Buah hitam di ruang gelap hanya terlihat dari cahaya tepinya, jadi beri dua lampu dari belakang. `lampu('AREA'|'SPOT'|'POINT'|'SUN', lokasi, kuat, warna, ukuran, arah, sudut)`. `berkas_cahaya(dari, ke, r0, r1, warna, kuat)` untuk cahaya jatuh.

**Bahan.** `bidak('q', 'hitam')`, `gaun`, `mahkota`, `syal`, `mantel` dan ruang ada di `mesin/lakon.py`. Benda: `mesin/benda.py` (lilin, kandelabra, jendela, katedral, cermin, pecahan, debu). Cuaca: `mesin/dunia.py` (langit, hujan, petir, panji, karpet). Bentuk baru: `putaran` (garis samping yang diputar), `permukaan` (kain), `pipa`, `balok`, `jala`.

**Gerak.** `kunci(t, (detik, nilai), ...)` untuk berpindah halus, `keluar(x, pangkat)` untuk sentakan yang melambat. Sesuatu yang pecah: beberapa gambar pertama cepat, lalu melambat.

**Kata.** `h = huruf(TEKS, TINGGI, LETAK)`, lalu di `gerak` kembalikan `muncul(h, t, DETIK)`.

Sesudahnya jalankan `cek`, `tata`, dan `lembar` seperti biasa.
