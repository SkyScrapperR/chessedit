#!/usr/bin/env python3
"""chess-edit: video chess edit 9:16 dari satu lagu dan satu partai.

BINGUNG HARUS APA? Jalankan ini. Ia selalu mencetak satu perintah berikutnya:
  python buat.py lanjut [naskah.py]

Utama, urut dipakai
  siap                      periksa pemasangan dan kecepatan render
  mata                      uji apakah kamu bisa membaca gambar
  bagian  lagu.mp3          3 potongan terbaik dari lagu utuh (--lama 30)
  tokoh   "1. e4 e5 ..."    buah mana yang paling layak jadi tokoh
  ide     judul.py --lagu l.mp3   lembar ide: kejadian di partainya dan bahan acak. Isi, lalu: ide judul.py periksa
          tambahan: --main tebak (python buat.py mainan) | --tema "lagunya tentang ..." | --partai opera | --pgn "1. e4 ..." --asal b8 --kunci "Nf3#" --lama 75 --bahasa en|id. Bahan lain: ide judul.py baru
  mainan                    cara main, bentuk papan, cara bergerak, dan penutup yang bisa dipilih
  benda tokoh               cara membuat tokoh dari benda apa pun
  benda                     semua kata untuk merakit dunia. benda bentuk: membuat benda sendiri
  lihat   "jam spiral 40"   satu gambar kecil dari benda atau dunia
  otomatis judul.py         dari ide yang lulus sampai lembar gambar
  kata    judul.py          daftar kata tiap adegan
  kata    judul.py 4 --kecil "so" --besar "ALONE"               ganti kata adegan nomor 4
  ubah    judul.py 4 tempat=gua cahaya=ungu                     ganti pilihan adegan nomor 4
  pulih   judul.py          kembali ke versi terakhir yang lulus cek
  cek     judul.py          partai, ketukan, panjang adegan
  tata    judul.py          kata terpotong, tokoh hilang, tanpa render
  lembar  judul.py          tiga gambar tiap adegan, sekaligus dinilai dengan angka
  coba    judul.py          pratinjau kecil bergerak dengan suara
  video   judul.py          video jadi 1080x1920, bisa dilanjutkan kalau terputus
  status  judul.py          kemajuan video

Bantuan
  adegan                    semua adegan dan kegunaannya
  rapor   judul.py          apa saja yang sudah terbukti lulus
  dunia                     semua kata untuk merakit dunia baru
  catur "PGN atau FEN"      bukti langkah sah. nilai "PGN" --mesin stockfish  mutu langkah
  dengar lagu.mp3           peta ketukan.  potong lagu.mp3 1:12.5  potong sendiri
  cari "dark pop" / ambil 2 / saring acuan.mp3 folder          mencari lagu berlisensi bebas
  gambar judul.py 4.5 12    gambar di detik tertentu (--lebar 360)
  beda    a.py b.py         seberapa mirip videonya, dalam persen
  baru                      kerangka kosong untuk menulis adegan dengan kode
Pilihan: --bahasa en|id, --lagu berkas, --pilih nama,nama, --ulang nama,nama, --mutu cepat|sedang|tinggi"""
import sys, os, json, time, glob, random, shutil, subprocess, argparse, importlib.util
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
for q in (sys.stdout, sys.stderr):
    try: q.reconfigure(encoding='utf-8', errors='replace')   # konsol Windows
    except Exception: pass
MUTU = dict(cepat=(432, 6), sedang=(540, 8), tinggi=(1080, 24))

def perlu(bl=True):
    k = [p for m, p in (('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('skimage', 'scikit-image'), ('chess', 'chess'), ('mapbox_earcut', 'mapbox_earcut'), ('imageio_ffmpeg', 'imageio-ffmpeg'), ('bpy', 'bpy')) if importlib.util.find_spec(m) is None]
    if 'bpy' in k and sys.version_info[:2] != (3, 13): print('Blender (bpy 5.3) butuh Python 3.13. Kamu memakai %d.%d. Pasang Python 3.13 lalu buat lingkungan baru dengan itu.' % sys.version_info[:2])
    if k: sys.exit('Paket belum lengkap. Jalankan:\n  python -m pip install '+' '.join(k))
def muat(a):
    if not os.path.isfile(a.naskah): sys.exit('Naskah tidak ditemukan: '+a.naskah)
    s = importlib.util.spec_from_file_location('naskah', a.naskah); m = importlib.util.module_from_spec(s); sys.modules['naskah'] = m; s.loader.exec_module(m)
    if not hasattr(m, 'film'): sys.exit('Naskah harus punya variabel film = Film(...)')
    f = m.film
    if a.bahasa:
        if f.kamus and a.bahasa not in f.kamus: sys.exit('Bahasa yang ada di naskah: '+', '.join(f.kamus))
        f.bahasa = a.bahasa
    if a.lagu: f.lagu, f.lagu_mulai = os.path.abspath(a.lagu), a.lagu_mulai or 0.
    elif f.lagu and not os.path.isabs(f.lagu): f.lagu = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(a.naskah)), f.lagu))   # lagu dicari di sebelah naskah
    if f.lagu and not os.path.exists(f.lagu): sys.exit('Lagu tidak ditemukan: '+f.lagu)
    return f
def folder(p): d = os.path.join(os.path.dirname(os.path.abspath(p)), 'kerja', os.path.splitext(os.path.basename(p))[0]); os.makedirs(d, exist_ok=True); return d
def peta(f):
    if not f.lagu or not os.path.exists(f.lagu): return None
    n = os.path.splitext(f.lagu)[0]+'.peta.json'
    if not os.path.exists(n):
        from mesin import suara; json.dump(suara.dengar(suara.baca(f.lagu)), open(n, 'w'))
    return json.load(open(n))
def pilihan(f, s): return list(range(len(f.bd))) if not s else [i for i in range(len(f.bd)) if f.bd[i][2].__name__ in s.split(',')] or sys.exit('Nama bidikan: '+', '.join(q[2].__name__ for q in f.bd))

def siap(a):
    import bpy; from mesin import suara, Film, bangun, lantai_uji
    print('Python', sys.version.split()[0]); print('Blender', bpy.app.version_string); print('ffmpeg:', suara.ffmpeg()); f = Film('uji', 1, fps=4); f.bidikan(0, 1)(lantai_uji); d = os.path.join(DIR, 'kerja-uji'); shutil.rmtree(d, True); bangun.jalankan(f, 0, d, 270, 6, [0]); t = time.time(); bangun.jalankan(f, 0, d, 270, 6, [1, 2]); q = (time.time()-t)/2; shutil.rmtree(d, True)
    print('Perkiraan video 60 detik: cepat %.1f jam, sedang %.1f jam, tinggi %.1f jam' % tuple(q*(w/270)**2*s/6*1440/3600*1.5 for w, s in MUTU.values())); from mesin import pandu; k = pandu._baca(pandu.KEMAMPUAN, {}); k['siap'] = True; pandu._tulis(pandu.KEMAMPUAN, k); print('SIAP'); print('Berikutnya: python buat.py lanjut')
def catur_(a):
    from mesin.catur import Partai
    try: g = Partai(fen=a.naskah, langkah=a.lain[0] if a.lain else '') if '/' in a.naskah else Partai(pgn=a.naskah, mulai=a.mulai)
    except ValueError as e: sys.exit('TIDAK SAH. '+str(e))
    print(g.laporan())
def dengar(a):
    from mesin import suara; x = suara.baca(a.naskah, a.dari or 0, (a.sampai-(a.dari or 0)) if a.sampai else None); p = suara.dengar(x); n = os.path.splitext(a.naskah)[0]+'.peta.json'; json.dump(p, open(n, 'w')); print('Lama %.1f dtk, tempo %.1f, ledakan sekitar detik %s' % (p['lama'], p['bpm'], p['ledakan'])); print('Ketukan :', p['ketukan']); print('Hentakan:', p['hentakan']); b = '▁▂▃▄▅▆▇█'; print('Energi  :', ''.join(b[min(7, int(q*8))] for q in p['energi'][::5]), '(satu balok = setengah detik)'); sp = [i/10 for i, q in enumerate(p['energi']) if q < .18]; print('Sepi    :', sp[:40]); print('Tersimpan:', n)
def _hasil(o, d, h=None):
    print('   %s' % o); print('   panjang %.2f detik, tempo %.0f, sepi di detik %s' % (d['lama'], d['bpm'], [i/10 for i, q in enumerate(d['energi']) if q < .2][:12] or 'tidak ada'))
def bagian(a):
    a.lama = a.lama or 30.
    from mesin import lagu, suara; x = suara.baca(a.naskah); n = len(x)/suara.SR
    if n < 40: sys.exit('Lagunya cuma %.0f detik, jadi sudah berupa potongan. Pakai langsung, atau beri lagu utuh.' % n)
    print('Lagu utuh %s, mencari potongan sekitar %.0f detik' % (lagu.mnt(n), a.lama)); H, p, kr = lagu.pilih(x, a.lama, min(15., a.lama), max(35., a.lama)); b = os.path.splitext(os.path.basename(a.naskah))[0]; d = a.keluar or os.path.join(os.path.dirname(os.path.abspath(a.naskah)), b+'-bagian'); os.makedirs(d, exist_ok=True)
    for h in H:
        o = os.path.join(d, 'bagian-%d.mp3' % h['nomor']); q = lagu.potong(a.naskah, h['mulai'], h['selesai'], o, ptl=p); h['berkas'] = os.path.basename(o); print('\n%d. Menit %s sampai %s' % (h['nomor'], lagu.mnt(h['mulai']), lagu.mnt(h['selesai']))); [print('   '+r) for r in h['alasan']]; _hasil(o, q)
    lagu.gambar(kr, p['ketukan'], H, n, os.path.join(d, 'letak.png')); json.dump(dict(lagu=os.path.basename(a.naskah), lama=n, tempo=p['bpm'], bagian=H), open(os.path.join(d, 'bagian.json'), 'w'), indent=1); print('\nPilihan ini hasil ukuran, bukan pendengaran. Kirim ketiganya, biar pengguna yang memilih.')
def potong(a):
    a.lama = a.lama or 30.
    from mesin import lagu, suara
    if not a.lain: sys.exit('Tulis menit mulainya, misalnya 1:12.5')
    import numpy as np; t = lagu.detik(a.lain[0]); x = suara.baca(a.naskah); n = len(x)/suara.SR
    if t > n-8: sys.exit('Menit itu di luar lagu')
    p = suara.dengar(x); k = np.array(p['ketukan']); bi = np.array(p['birama']); s = float(bi[np.argmin(np.abs(bi-t))]); per = float(np.median(np.diff(k))); b = max(2, round(min(a.lama, n-s)/(4*per)))
    while s+b*4*per > n: b -= 1
    e = s+b*4*per; e = float(k[np.argmin(np.abs(k-e))]) if e < k[-1] else e; s, e = lagu.serangan(x, s), min(lagu.serangan(x, e), n); o = a.keluar or os.path.splitext(a.naskah)[0]+'-potong.mp3'; d = lagu.potong(a.naskah, s, e, o, ptl=p); print('Menit %s sampai %s, %d birama' % (lagu.mnt(s), lagu.mnt(e), b)); _hasil(o, d)
def cari(a):
    from mesin import lagu; import urllib.error
    if a.naskah == 'naskah.py': sys.exit('Tulis suasananya dalam bahasa Inggris, misalnya: python buat.py cari "dark orchestral epic"')
    try: R = lagu.cari(' '.join([a.naskah]+a.lain), a.sa, a.nc, a.api)
    except (urllib.error.URLError, TimeoutError) as e: sys.exit('Katalog lagu tidak bisa dibuka: %s. Butuh internet ke api.openverse.org. Tanpa itu, minta berkas lagu dari pengguna.' % e)
    if not R: sys.exit('Tidak ada yang cocok. Pakai kata yang lebih umum, misalnya "epic", "choir", "dark piano".')
    d = a.keluar or 'lagu'; os.makedirs(d, exist_ok=True); json.dump(R, open(os.path.join(d, 'hasil-cari.json'), 'w', encoding='utf-8'), indent=1)
    for i, r in enumerate(R): print('%2d. %s, oleh %s  [%s]\n    %s: %s\n    %s' % (i+1, r['title'], r['creator'], lagu.mnt(r['lama'])[:-2] if r['lama'] else 'panjang tidak tercatat', r['license'].upper(), lagu.ARTI[r['license']], r['foreign_landing_url']))
    print('\nBuka halamannya dan pastikan lisensinya sama, lalu: python buat.py ambil NOMOR')
def ambil(a):
    from mesin import lagu; import urllib.error; d = a.keluar or 'lagu'; j = os.path.join(d, 'hasil-cari.json')
    if not os.path.exists(j): sys.exit('Jalankan "cari" dulu.')
    R = json.load(open(j, encoding='utf-8'))
    N = [a.naskah]+a.lain; dapat = 0
    if not all(q.isdigit() and 1 <= int(q) <= len(R) for q in N): sys.exit('Nomor 1 sampai %d' % len(R))
    for q in N:
        try: p, k, n = lagu.ambil(R[int(q)-1], d, a.sa, a.nc, a.api)
        except (ValueError, urllib.error.URLError, TimeoutError) as e: print('Nomor %s tidak jadi diunduh: %s' % (q, e)); continue
        dapat += 1; print('Tersimpan: %s (%s)\n\nTulis ini di caption:\n%s' % (p, lagu.mnt(n), k)); print('Lanjut: python buat.py bagian "%s"\n' % p)
    if not dapat: sys.exit(1)
def _nilai_lagu(q):
    import warnings; warnings.filterwarnings('ignore'); from mesin import lagu, suara; f, A, L = q
    try:
        x = suara.baca(f); n = len(x)/suara.SR
        if n < 8: return None
        if n < 40: r = lagu.rasa(x); return dict(jarak=lagu.jarak(A, r)[0], lagu=f, rasa=r, rinci=lagu.jarak(A, r)[1], bagian=None)
        H, p, _ = lagu.pilih(x, L, min(15., L), max(35., L)); O = []
        for h in H: r = lagu.rasa(x[int(h['mulai']*suara.SR):int(h['selesai']*suara.SR)], p); j, c = lagu.jarak(A, r); O.append(dict(jarak=j, lagu=f, rasa=r, rinci=c, bagian=h))
        o = min(O, key=lambda q: q['jarak']-.03*q['bagian']['nilai']); o['ptl'] = dict(ketukan=p['ketukan'], birama=p['birama'], bpm=p['bpm']); return o
    except (RuntimeError, ValueError) as e: return dict(gagal='%s: %s' % (os.path.basename(f), e))
def saring(a):
    a.lama = a.lama or 30.
    from mesin import lagu, suara; from concurrent.futures import ProcessPoolExecutor; import shutil
    if not a.lain: sys.exit('Tulis folder atau berkas calonnya: python buat.py saring acuan.mp3 folder-lagu')
    J = ('.mp3', '.ogg', '.oga', '.opus', '.flac', '.wav', '.m4a'); F = [f for q in a.lain for f in (sorted(os.path.join(q, r) for r in os.listdir(q)) if os.path.isdir(q) else [q]) if f.lower().endswith(J) and os.path.abspath(f) != os.path.abspath(a.naskah)]
    if not F: sys.exit('Tidak ada berkas lagu di sana')
    A = lagu.rasa(suara.baca(a.naskah)); print('Acuan: tempo %.0f, ayunan keras %.0f dB, hening lalu hentak %.0f kali per 30 detik' % (A['tempo'], A['ayun'], A['hening']))
    with ProcessPoolExecutor(min(3, os.cpu_count() or 1)) as E: R = [r for r in E.map(_nilai_lagu, [(f, A, a.lama) for f in F]) if r]
    for r in R:
        if 'gagal' in r: print('Dilewati', r['gagal'])
    R = sorted((r for r in R if 'jarak' in r), key=lambda r: r['jarak']); d = a.keluar or 'saring'; os.makedirs(d, exist_ok=True); arti = dict(tempo='tempo', warna='warna suara', ayun='ayunan keras dan pelan', hening='hening sebelum hentakan', padat='kepadatan pukulan', terang='terang gelapnya')
    for i, r in enumerate(R):
        s = r['jarak']; r['cap'] = 'DEKAT' if s < .4 else 'LUMAYAN' if s < .55 else 'JAUH'; u = sorted(r['rinci'], key=r['rinci'].get); print('\n%d. %s  jarak %.2f, %s' % (i+1, os.path.basename(r['lagu']), s, r['cap'])); print('   paling mirip: %s. Paling beda: %s' % (', '.join(arti[q] for q in u[:2]), arti[u[-1]]))
        if i < 3:
            o = os.path.join(d, 'pilihan-%d.mp3' % (i+1)); h = r['bagian']
            if h: lagu.potong(r['lagu'], h['mulai'], h['selesai'], o, ptl=r['ptl']); print('   menit %s sampai %s, %s' % (lagu.mnt(h['mulai']), lagu.mnt(h['selesai']), h['alasan'][0]))
            else: o = os.path.splitext(o)[0]+os.path.splitext(r['lagu'])[1]; shutil.copy(r['lagu'], o)
            print('   '+o)
    json.dump([{k: v for k, v in r.items() if k != 'ptl'} for r in R], open(os.path.join(d, 'saring.json'), 'w'), indent=1)
    if not R or R[0]['jarak'] >= .55: print('\nTIDAK ADA yang cukup dekat. Jangan kirim yang lemah: cari lagi dengan kata lain, atau bilang terus terang.')
    print('\nAngka ini mengukur tempo dan warna suara, bukan enak tidaknya vokal. Kirim potongannya, pengguna yang menilai.')
def panjang(a):
    """Memanjangkan lagu pendek sampai sekitar --lama detik, dan ujungnya menyambung ke awal."""
    from mesin import lagu
    if not os.path.exists(a.naskah): sys.exit('Lagu tidak ditemukan: '+a.naskah)
    o = a.keluar or os.path.splitext(a.naskah)[0]+'-panjang.mp3'
    try: P, r = lagu.panjangkan(a.naskah, a.lama, o)
    except ValueError as e: sys.exit('Belum bisa. '+str(e))
    print('Jadi: %s, %.1f detik, %d birama. Urutannya: %s' % (o, r['lama'], r['birama'], ', lalu '.join('detik %.1f sampai %.1f' % q for q in r['potongan']))); print('Jarak bunyi di sambungan %s, di putaran %.1f. Sambungan acak rata rata %.1f, makin kecil makin halus.' % (', '.join('%.1f' % q for q in r['sambungan']) or 'tidak ada', r['putar'], r['acak'])); return o
def _bahan(a):
    """Menyiapkan lagu, partai, dan tokoh. Yang tidak ditulis dipilihkan."""
    from mesin import pandu
    if not a.lagu: sys.exit('Butuh lagu: --lagu lagu.mp3. Belum punya? Baca panduan/lagu.md')
    if not os.path.exists(a.lagu): sys.exit('Lagu tidak ditemukan: '+a.lagu)
    a.nama_partai = None
    if not a.pgn:
        J = pandu.koleksi(); dp = {r.get('partai') for r in pandu.riwayat()}; q = next((q for q in J if q['nama'] == a.partai), None) if a.partai else random.choice([q for q in J if q['nama'] not in dp] or J)
        if q is None: sys.exit('Partai %r tidak ada. Pilihannya: %s' % (a.partai, ', '.join(q['nama'] for q in J)))
        a.pgn, a.asal, a.nama_partai = q['langkah'], a.asal or q['asal'], q['nama']; print('Partai: %s. %s. Sumber: %s' % (q['judul'], q['inti'], q['sumber']))
    elif a.pgn.lower().endswith('.pgn'): a.pgn = open(a.pgn, encoding='utf-8').read()
    if not a.asal:
        try: R_ = pandu.peringkat(a.pgn, a.fen)[1]
        except ValueError as e: sys.exit('Partainya belum bisa dibaca. '+str(e))
        if not R_: sys.exit('Tidak ada buah yang layak jadi tokoh di partai ini')
        a.asal = R_[0][1]; print('Tokoh dipilihkan: buah di %s. Pilihan lain: %s' % (a.asal, ', '.join(q[1] for q in R_[1:4])))
def _siapkan(a, K):
    """Mengukur lagu, memilih atau membuat permainannya, mengocok bahan, dan menulis lembar ide kosong."""
    from mesin import ide as I, pandu, rancang as R, motif as MO; p = I.berkas(a.naskah)
    from mesin import mainan as MA, cocok, suara
    if K:
        for k in ('lagu', 'lama', 'bahasa', 'judul', 'tema')+(('pgn', 'asal', 'fen', 'kunci') if K.get('pgn_pengguna') else ()): setattr(a, k, getattr(a, k) or K.get(k))
    if not a.lagu or not os.path.exists(a.lagu): _bahan(a)
    n_ = os.path.splitext(a.lagu)[0]+'.peta.json'
    if not os.path.exists(n_): json.dump(suara.dengar(suara.baca(a.lagu)), open(n_, 'w'))
    sf = cocok.sifat(a.lagu); milik = bool(a.pgn or a.partai); cr = a.main
    if cr and cr not in MA.MAIN: sys.exit('Cara main %r tidak ada. Pilih: %s' % (cr, ', '.join(MA.MAIN)))
    if cr in MA.BUATAN and milik: sys.exit('Cara main %s membuat papannya sendiri, jadi tidak bisa memakai partai. Hapus --pgn atau --partai' % cr)
    for ke in range(8):
        K = I.kocok(a.naskah, None if a.benih is None else a.benih+ke, sf['saran'], cr, MA.BUATAN*9 if milik else ()); m = K['main']; F = []
        try:
            if m['cara'] in MA.BUATAN:
                q = MA.buat(m['cara'], K['benih']); a.pgn, a.fen, a.asal, a.nama_partai = ' '.join(q['langkah']), q['fen'], q['asal'], '%s-%d' % (m['cara'], K['benih']); m.update({k: q[k] for k in ('petak', 'bahaya', 'nyala') if k in q}); F = list(q['fakta']); a.kunci = q['langkah'][q['kunci']]; a.lawan = q.get('lawan')
            else: _bahan(a)
            L, _ = R.langkah_dari(a.pgn, a.fen); H = R.kisah(L, a.asal, a.kunci, a.fen)
            if m['cara'] in ('tebak', 'andai') and MA.salah(L, H['kunci'], a.fen, a.asal) is None or m['cara'] == 'mundur' and len(L) < 8:
                if cr or a.benih is not None: m['cara'] = 'penuh'
                else: a.pgn = a.asal = a.fen = a.kunci = None if not milik else a.pgn; continue
            if m['cara'] == 'tebak' and H['kunci'] > 10: kn = L[H['kunci']]; L, a.asal, a.fen, _ = MA.tebak(L, a.asal, a.kunci, a.fen); a.pgn, a.kunci = ' '.join(L), kn; H = R.kisah(L, a.asal, a.kunci, a.fen)
            break
        except ValueError as e:
            if ke == 7 or milik: sys.exit('Partainya belum bisa dibaca. '+str(e))
    if m['cara'] not in MA.BUATAN: F = ['Tokohnya berjalan seperti %s %s, mulai di %s' % (pandu.NM[H['buah']], H['sisi'], a.asal)]+[f for _, f in MO.baca(L, H, a.fen)]; F += [q for q in I.kejadian(L, a.fen) if q not in F]
    if m['cara'] in ('tebak', 'andai'): F.append('Langkah salah yang akan ditunjukkan: '+MA.salah(L, H['kunci'], a.fen, a.asal)[2])
    AC = I.acara(L, H, a.fen, m['cara']); kl = 'langkah %d, %s' % (H['kunci']+1, L[H['kunci']])+(', tokohmu skakmat' if H.get('mat') else ', tokohmu memakan ratunya' if m['cara'] == 'borong' else ', tokohmu sampai ke sasaran' if m['cara'] == 'labirin' else '')
    K.update(lagu=a.lagu, pgn=a.pgn, asal=a.asal, fen=a.fen, kunci=a.kunci, lama=a.lama, bahasa=a.bahasa, judul=a.judul, partai=a.nama_partai, tema=a.tema, sifat=sf['kalimat'], acara=AC, kalimat_kunci=kl, lawan=a.lawan if m['cara'] in MA.BUATAN else H['lawan'], nama_lawan=pandu.NM[a.lawan if m['cara'] in ('labirin', 'borong') else H['lawan']], pgn_pengguna=milik); I.simpan(a.naskah, K); open(p, 'w', encoding='utf-8').write(I.formulir(a.naskah, K, F, L, a.bahasa or 'en')); return K
def ide_(a):
    """Lembar ide: membuat, mengisi per baris, memeriksa, atau mengocok ulang."""
    from mesin import ide as I, pandu, rancang as R, motif as MO
    if a.naskah == 'naskah.py': sys.exit('Tulis nama naskahnya: python buat.py ide judul.py --lagu lagu.mp3')
    if not a.naskah.endswith('.py'): a.naskah += '.py'
    p = I.berkas(a.naskah); K = I.bahan(a.naskah); x = [q for q in a.lain if ':' in q]; kata = [q.lower() for q in a.lain if ':' not in q]
    if not K or 'baru' in kata: K = _siapkan(a, K); print(open(p, encoding='utf-8').read())
    if x:   # mengisi tanpa editor: tiap argumen satu baris
        B = open(p, encoding='utf-8').read().split('\n')
        for q in x:
            k = q.split(':', 1)[0].strip().lower(); i = next((i for i, l in enumerate(B) if not l.startswith('#') and l.split(':', 1)[0].strip().lower() == k), None)
            if i is None and k.split(' ')[0] in ('langkah',): i = next((i for i, l in enumerate(B) if l.split(':', 1)[0].strip().lower() == k), None)
            if i is None: B.append(q)
            else: B[i] = q
        open(p, 'w', encoding='utf-8').write('\n'.join(B))
    d = I.baca(open(p, encoding='utf-8').read()); kosong = not d['dunia'] and not d['calon'] and not d['tokoh'].get('wujud')
    if kosong and not d['galat']: print('\n>>> Isi %s dengan idemu sendiri. Lalu jalankan:\n    python buat.py ide %s periksa' % (p, a.naskah)); return None
    M, C = I.periksa(d, K, a.naskah, K.get('bahasa') or 'en'); [print('  '+q) for q in C]; [print('  BAIKI: '+q) for q in M]
    print('IDE LULUS. Berikutnya: python buat.py otomatis '+a.naskah if not M else '%d hal perlu dibaiki di %s. Sesudah itu: python buat.py ide %s periksa' % (len(M), p, a.naskah)); return None if M else d
def benda_(a):
    from mesin import kosakata as KO, ide as I
    if a.naskah == 'tokoh':
        from mesin import wujud as WU
        print('Tokoh = BADAN bahan #warna #warna2 lalu tambahan. BADAN satu benda dari "python buat.py benda", atau nama benda buatanmu sendiri.\nTambahan yang tidak perlu tidak usah ditulis:')
        for k, D in WU.TAMBAH.items(): print('  %s=' % k); [print('     %-10s %s' % q) for q in D.items()]
        print('\nHewan berkaki empat: beri sikap=rebah dan kepala. Lihat hasilnya dulu:\n  python buat.py lihat "tokoh: BADAN mata=2 kaki=2 ..."'); return
    if a.naskah == 'bentuk' or 'bentuk' in a.lain:
        print('''Membuat benda sendiri. Satu baris di lembar ide: bentuk NAMA: BAGIAN + BAGIAN ...
Tinggi benda dipakai 0 sampai 1, titik tengahnya 0. Sisi depan ke Y minus. BAGIAN ada lima macam:
  bola X,Y,Z,R ...             bola. Atau X,Y,Z,LEBAR,DALAM,TINGGI untuk yang lonjong. X,Y,Z titik tengahnya.
  kerucut X,Y,Z,R,TINGGI ...   kerucut tegak.
  putar R,T R,T R,T ...        garis samping yang diputar seperti di roda tembikar. R jari jari, T tinggi. Untuk yang bundar.
  kotak X,Y,Z,LEBAR,DALAM,TINGGI ...    satu atau banyak balok. X,Y,Z titik tengah alasnya. Untuk yang bersudut.
  pipa TEBAL X,Y,Z X,Y,Z ...   pipa melengkung lewat titik titik itu. Untuk gagang, kabel, dan ranting.
Tulis kembar di depan bagian supaya dicerminkan ke sisi satunya. Tutup dengan @#rrggbb untuk warnanya sendiri.
Semua huruf besar diganti angka. Pikirkan bendanya sebagai tumpukan bagian, dari bawah ke atas. Lihat hasilnya: python buat.py lihat "NAMA susunan" judul.py'''); return
    print('Satu gugus: NAMA SUSUNAN JUMLAH UKURAN BAHAN GERAK, urutan bebas. Paling banyak 4 gugus, digabung dengan +'); lb = lambda D: '\n'.join('   %-14s %s' % q for q in D.items()) if isinstance(D, dict) and all(isinstance(v, str) for v in D.values()) else '   '+', '.join(D)
    for j, D in (('NAMA', list(KO.APA)), ('SUSUNAN', KO.SUSUN), ('GERAK', KO.GERAK), ('BAHAN', list(KO.BAHAN)), ('UKURAN', list(KO.UKURAN)), ('TEMPAT', list(I.TEMPAT))): print('\n%s:\n%s' % (j, lb(D)))
    print('\nBahan juga boleh kode warna seperti #rrggbb. Benda yang tidak ada bisa kamu bentuk sendiri: python buat.py benda bentuk')
def lihat(a):
    """Satu gambar kecil dari benda atau dunia, sebelum dipakai di video."""
    from mesin import kosakata as KO, ide as I; n = next((q for q in a.lain if q.endswith('.py')), None); B = I.baca(open(I.berkas(n), encoding='utf-8').read())['bentuk'] if n and os.path.exists(I.berkas(n)) else {}; P = [q.strip() for q in a.naskah.split('|')]; tk = None
    if a.naskah.lower().startswith(('tokoh:', 'musuh:')):
        from mesin import wujud as WU
        try: tk = WU.tulis(WU.baca(a.naskah.split(':', 1)[1], B))
        except ValueError as e: sys.exit('Belum bisa. '+str(e))
        P = ['kosong']
    try: b = 'kosong' if tk else KO.tulis(KO.baca(P[-1], B))
    except ValueError as e: sys.exit('Belum bisa. '+str(e))
    p = os.path.join(DIR, 'kerja', 'lihat', 'lihat.py'); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write('from mesin import *\nfrom mesin import adegan as D\nfilm = Film("lihat", 2., musik=dict(bpm=120, ledakan=(1.,)))\nfilm.tokoh = D.Tokoh("p", "putih", wujud=%r)\nfilm.bentuk = %r\nD.dunia(film, 0., 2., tempat=%r, cahaya=%r, benda=%r, aksi="diam", kamera=%r)\n' % (tk, B, P[0] if len(P) == 3 else 'hampa', P[1] if len(P) == 3 else '#3a4a5a,#b8c4cc', b, 'mundur' if tk else 'orbit'))
    a.naskah, a.lain, a.lebar, a.sampel = p, ['0.4' if tk else '1.4'], a.lebar or 300, a.sampel or 6; gambar(a)
def beda_(a):
    """Seberapa mirip naskah naskah ini satu sama lain, atau satu naskah dengan semua video sebelumnya."""
    from mesin import beda as B, ide as I; F = [q for q in [a.naskah]+a.lain if os.path.exists(q)]
    if not F: sys.exit('Tulis satu atau beberapa naskah: python buat.py beda a.py b.py')
    if len(F) > 1: B.tabel([(os.path.basename(q)[:-3], B.sidik(q)) for q in F]); return
    v, n, r = I.baru(F[0]); print('Paling mirip dengan %s, %d persen. Yang paling mirip: %s' % (n, 100*v, ', '.join(r)) if n else 'Belum ada video lain untuk dibandingkan')
def rancang(a):
    from mesin import suara, pandu, rancang as R, susun as U, motif as MO, ide as I, beda as BD
    d = None; K = I.bahan(a.naskah) if a.naskah != 'naskah.py' else {}
    if K: [setattr(a, k, getattr(a, k) or K.get(k)) for k in ('lagu', 'pgn', 'asal', 'fen', 'kunci', 'lama', 'bahasa', 'judul', 'lawan')]; a.benih = K['benih'] if a.benih is None else a.benih
    if a.naskah == 'naskah.py' and not a.lagu: sys.exit('Butuh nama naskah dan lagu:\n  python buat.py rancang judul.py --lagu lagu.mp3 --partai opera\n  python buat.py rancang judul.py --lagu lagu.mp3 --pgn "1. e4 e5 ..." --asal e2')
    if os.path.exists(a.naskah) and not a.paksa: sys.exit('%s sudah ada. Pakai nama lain, atau --paksa untuk menimpanya.' % a.naskah)
    if not a.gaya and not a.acak:
        d = ide_(argparse.Namespace(**dict(vars(a), lain=[], benih=a.benih if K else None)))
        if d is None: return None
        K = I.bahan(a.naskah); [setattr(a, k, getattr(a, k) or K.get(k)) for k in ('lagu', 'pgn', 'asal', 'fen', 'kunci', 'lama', 'bahasa', 'judul', 'lawan')]; a.benih = K['benih'] if a.benih is None else a.benih
    elif a.acak: K = K or _siapkan(a, {}); [setattr(a, k, K.get(k)) for k in ('lagu', 'pgn', 'asal', 'fen', 'kunci', 'lawan')]; d = dict(dunia=I.acak(K), rupa=K['rupa'], tokoh=I.acak_tokoh(K), main={}); a.benih = K['benih']; print('Mode acak: dunianya dari kocokan mesin dan katanya kata cadangan. Untuk video sungguhan, tulis idemu sendiri.')
    np = a.partai or K.get('partai'); _bahan(a); a.nama_partai = a.nama_partai or np; baca_ = lambda l: json.load(open(os.path.splitext(l)[0]+'.peta.json')) if os.path.exists(os.path.splitext(l)[0]+'.peta.json') else None; p = baca_(a.lagu)
    if p is None: p = suara.dengar(suara.baca(a.lagu)); json.dump(p, open(os.path.splitext(a.lagu)[0]+'.peta.json', 'w'))
    if p['lama'] > 95: sys.exit('Lagunya %.0f detik. Pilih dulu bagian terbaiknya: python buat.py bagian "%s"' % (p['lama'], a.lagu))
    lama = a.lama or 60.
    if not a.gaya and not p.get('putar') and (p['lama'] < .85*lama or p['lama'] > lama+18 or not a.pas):   # lagu disusun supaya panjangnya pas dan ujungnya menyambung
        o = os.path.splitext(a.lagu)[0]+'-panjang.mp3'; b = argparse.Namespace(naskah=a.lagu, lama=lama, keluar=o); q = baca_(o) if os.path.exists(o) else None
        if q is None or abs(q['lama']-lama) > 6: panjang(b)
        a.lagu = o; p = baca_(o)
    bh = a.bahasa or 'en'; galat = None; pilihan_ = []; dulu = I.lalu(a.naskah)
    try:
        from mesin import cocok, mainan as MA
        L, T = R.langkah_dari(a.pgn, a.fen); r = None; mn = dict(K.get('main') or {}); mn.update({k: v for k, v in ((d or {}).get('main') or {}).items() if k != 'cara'})
        if mn.get('cara') in MA.BUATAN and not str(a.fen).startswith('satu:'): mn['cara'] = 'penuh'
        for bn in range(a.benih or 0, (a.benih or 0)+60):   # benih yang tidak lolos pemeriksaan dilewati, jadi hasilnya selalu LULUS
            try: q = U.susun(p, L, a.asal, T, a.kunci, a.fen, a.ciri, a.warna, bn, bh, a.lawan, pandu.hindari(a.naskah), d, mn) if not a.gaya else R.rancang(p, L, a.asal, None, T, a.kunci, a.fen, a.ciri, a.warna, bn, bh, a.lawan, pandu.hindari(a.naskah), a.gaya)
            except ValueError as e:
                galat = galat or e
                if 'susunan' in str(e): continue
                raise
            if not R.lolos(q, p) and (a.gaya or not U.periksa_catur(q['adegan'], L, q['detik'], q['lama'])[0]):   # dari beberapa susunan yang lolos diambil yang paling berbeda dari video sebelumnya
                m_ = BD.terdekat(BD.sidik_teks(R.tulis(q, 'x', 'l', 120.)), dulu) if dulu and not a.gaya else None; ck = cocok.nilai(p, q['adegan'], q['detik'], q['puncak'])[0]; pilihan_.append(((m_[0] if m_ else 0.)-.012*(ck-70), bn, q))
                if a.gaya or len(pilihan_) >= 6: break
        if pilihan_: _, bn, r = min(pilihan_, key=lambda q: q[:2])
        if r is None: raise galat or ValueError('Tidak ada susunan yang lolos untuk lagu ini. Pakai potongan lagu lain: python buat.py bagian')
    except ValueError as e: sys.exit('Belum bisa dirancang. '+str(e))
    lg = os.path.relpath(os.path.abspath(a.lagu), os.path.dirname(os.path.abspath(a.naskah))).replace(os.sep, '/'); open(a.naskah, 'w', encoding='utf-8').write(R.tulis(r, a.judul or os.path.splitext(os.path.basename(a.naskah))[0].replace('-', ' ').replace('_', ' '), lg, p['bpm'], bh)); pandu.ingat(a.naskah, [R.tanda_tangan(n, o) for n, _, _, o in r['adegan']], a.nama_partai); MO.cetak(r['kisah']['motif']); print('Jadi: %s, %d adegan, %.0f detik, puncak di detik %s' % (a.naskah, len(r['adegan']), r['lama'], r['puncak'])); a.lagu = a.bahasa = None; h = cek(a); print('Berikutnya: python buat.py lanjut '+a.naskah); return h is not None
def otomatis(a):
    """Dari lagu sampai lembar gambar tanpa keputusan apa pun: merancang, memeriksa, dan membaiki sendiri. Bisa diulang kalau terputus."""
    from mesin import pandu
    if a.naskah == 'naskah.py': a.naskah = 'video.py'
    if not a.naskah.endswith('.py'): a.naskah += '.py'
    if not os.path.exists(a.naskah) or a.paksa:
        print('== 1 dari 3: merancang')
        if rancang(a) is None: return   # lembar idenya belum diisi atau belum lulus
    else: print('== 1 dari 3: naskah %s sudah ada, dilanjutkan' % a.naskah)
    a.lagu = a.bahasa = None; a.paksa = False; k = folder(a.naskah)
    if not cek(a): sys.exit('Naskahnya belum lulus cek. Kembalikan dengan: python buat.py pulih '+a.naskah)
    print('== 2 dari 3: memeriksa dan membaiki tata letak', flush=True)
    if not pandu.sudah(a.naskah, k, 'tata'): baiki(a)
    print('== 3 dari 3: menggambar tiap adegan', flush=True)
    for putaran in range(3):
        a.pilih = None; H = lembar(a)
        if not H: break
        if putaran == 2: print('Masih ada %d adegan bertanda. Itu penilaian angka, lihat sendiri atau tanyakan ke pengguna.' % len(H)); pandu.catat(a.naskah, k, 'lihat'); break
        if not _ganti(a, H, putaran, ('cahaya',)): pandu.catat(a.naskah, k, 'lihat'); break
        if not cek(a): pulih(a); break
        baiki(a)
    lanjut(a)
def _terangkan(ca, k=None):
    """Mengubah terangnya warna langit, atau rona cakrawalanya kalau k None."""
    import re, colorsys; O = []
    for i, h in enumerate(re.findall(r'#[0-9a-fA-F]{6}', ca)):
        x, s, v = colorsys.rgb_to_hsv(*(int(h[j:j+2], 16)/255 for j in (1, 3, 5))); x, v = ((x+.09) % 1, v) if k is None else (x, min(.95, max(.06, v)*k)); O.append('#%02x%02x%02x' % tuple(int(255*q+.5) for q in colorsys.hsv_to_rgb(x, s, v)))
    return ','.join(O)
def _ganti(a, H, ke, urut):
    """Mengganti satu pilihan di tiap adegan bermasalah. H = {nomor bidikan: [masalah]}. Mengembalikan jumlah yang diganti."""
    from mesin import pandu, rancang as R; from mesin import susun as U_; A = pandu.adegan_di(a.naskah); n = 0; W = dict(R.DUNIA)
    for i, m in H.items():
        nm, o = A[i][2], A[i][5]; d = {}; teks = ' '.join(m)
        for u in urut:
            if u == 'cahaya' and 'cahaya' in o and nm not in ('papan_atas', 'putar', 'buka_akhir', 'tutup_akhir'):
                if '#' in o['cahaya']: d['cahaya'] = _terangkan(o['cahaya'], 1.35+.25*ke if 'hitam' in teks else .7 if 'putih' in teks else None); continue
                p = [q for q in (('senja', 'fajar', 'emas', 'ungu', 'hijau') if 'hitam' in teks else ('malam', 'merah', 'ungu', 'hijau')) if q != o['cahaya'] and q not in [A[j][5].get('cahaya') for j in (i-1, i+1) if 0 <= j < len(A)]]; d['cahaya'] = p[ke % len(p)]
            elif u == 'kamera' and nm in ('dunia', 'laga'): p = [q for q in ([q for q in U_.KAMERA_ if q not in ('tegak', 'sumur')] if nm == 'dunia' else sorted(('orbit', 'sisi', 'elang', 'pusar', 'rendah', 'kejar')+(('atas',) if ke > 2 else ()), key=lambda q: sum(x[5].get('kamera') == q for x in A[max(0, i-3):i+4])*10+sum(x[5].get('kamera') == q for x in A))) if q != o.get('kamera')]; d['kamera'] = p[(i+ke*3) % len(p)] if nm == 'dunia' else p[ke % len(p)]
            elif u == 'kamera' and ke == 0: d['balik'] = '' if o.get('balik') else True
            elif u == 'kamera' and 'Kata' in teks and o.get('kecil') and o.get('besar'): d['kecil'] = ''
            elif u == 'kamera' and nm not in ('papan_atas', 'papan_kunci', 'putar', 'kurungan', 'hitung', 'buka_akhir', 'tutup_akhir', 'laga'):   # adegan tetap yang bandel diganti dunia rakitan
                w = [q[5] for q in A if q[2] == 'dunia' and '#' in str(q[5].get('cahaya'))]
                if w: d = dict({k: w[(i+ke) % len(w)][k] for k in ('tempat', 'cahaya', 'benda')}, _adegan='dunia', aksi='lompat', kamera='orbit', pukul='', balik='')
                else: d = dict(_adegan='dunia', tempat=W['tempat'][(i+ke) % 8], cahaya=W['cahaya'][(i+2*ke) % 8], benda='pilar', aksi='lompat', kamera='orbit', pukul='', balik='')
        if d:
            lama = open(a.naskah, encoding='utf-8').read()
            try: print('   mengganti adegan %d (%s): %s' % (i+1, nm, ' '.join('%s=%s' % q for q in d.items() if q[0] != '_adegan'))); pandu.ubah(a.naskah, i+1, **d); muat(a); n += 1
            except ValueError as e: open(a.naskah, 'w', encoding='utf-8').write(lama)
    return n
def baiki(a):
    """Memeriksa tata letak lalu mencoba pilihan lain untuk adegan yang bermasalah, paling banyak empat putaran."""
    from mesin import pandu; H = _tata_semua(a, None)
    for ke in range(4):
        if not H: break
        if not _ganti(a, H, ke, ('kamera',)): break
        B = _tata_semua(a, sorted(H)); H = B
    if not cek(a): pulih(a)
    k = folder(a.naskah); pandu.catat(a.naskah, k, 'tata'); pandu.catat(a.naskah, k, 'sisa', '; '.join('adegan %d %s' % (i+1, m[0].split('  ')[-1]) for i, m in H.items()))
    print('LULUS tata letak.' if not H else '%d adegan masih bertanda sesudah semua pilihan dicoba: %s. Boleh dilanjutkan, tapi sebutkan ke pengguna.' % (len(H), ', '.join(str(i+1) for i in H)))
    return not H
def adegan_(a):
    from mesin import adegan as D; import inspect
    for n, q in D.DAFTAR.items(): print('%-13s %s%s' % (n, q.__doc__, '  Pilihan khusus: '+', '.join(q.khusus) if q.khusus else ''))
    print('\nPilihan semua adegan: kecil, besar, pukul, masuk (kiri kanan atas bawah), balik, kuat')
def lanjut(a):
    from mesin import pandu; n = a.naskah if a.naskah != 'naskah.py' or os.path.exists(a.naskah) else None
    if n and not n.endswith('.py'): n += '.py'
    a.naskah = n or 'naskah.py'; pandu.lanjut(n, folder, lambda: cek(a))
def kata(a):
    from mesin import pandu
    if not os.path.exists(a.naskah): sys.exit('Naskah tidak ditemukan: '+a.naskah)
    if a.lain and a.lain[0].lower() in ('setuju', 'ok', 'oke'): pandu.catat(a.naskah, folder(a.naskah), 'cerita', 'setuju'); print('Cerita dipakai apa adanya. Berikutnya: python buat.py lanjut '+a.naskah); return
    if a.lain:
        try:
            if a.besar and len(a.besar) > 14: sys.exit('"%s" %d huruf, terlalu panjang. Paling banyak 14, lebih enak di bawah 12.' % (a.besar, len(a.besar)))
            print(pandu.ubah(a.naskah, int(a.lain[0]), kecil=a.kecil, besar=a.besar.upper() if a.besar else a.besar)); return
        except ValueError as e: sys.exit('Tidak jadi. '+str(e))
    pandu.daftar_kata(a.naskah); print('\nGanti dengan: python buat.py kata %s NOMOR --kecil "..." --besar "..."   (isi "" untuk mengosongkan)' % a.naskah)
def ubah(a):
    from mesin import pandu
    if len(a.lain) < 2: pandu.daftar_kata(a.naskah); sys.exit('\nTulis nomor adegan dan pilihannya: python buat.py ubah %s 4 tempat=gua cahaya=ungu' % a.naskah)
    lama = open(a.naskah, encoding='utf-8').read()
    def isi(v): return True if v == 'True' else False if v == 'False' else float(v) if v.replace('.', '', 1).isdigit() else v
    try: b = pandu.ubah(a.naskah, int(a.lain[0]), **{k: isi(v) for k, v in (q.split('=', 1) for q in a.lain[1:])}); muat(a); print(b)
    except ValueError as e: open(a.naskah, 'w', encoding='utf-8').write(lama); sys.exit('Tidak jadi, naskah dikembalikan. '+str(e))
def pulih(a):
    if not os.path.exists(a.naskah+'.lulus'): sys.exit('Belum ada versi yang pernah lulus. Jalankan rancang lagi dengan --paksa.')
    shutil.copyfile(a.naskah+'.lulus', a.naskah); print('Naskah dikembalikan ke versi terakhir yang LULUS cek. Berikutnya: python buat.py lanjut '+a.naskah)
def rapor(a):
    """Ringkasan apa yang benar benar terbukti, untuk membandingkan model."""
    from mesin import pandu; k = pandu._baca(pandu.KEMAMPUAN, {}); n = a.naskah; print('RAPOR'); print('  mata      : %s' % ('belum diuji' if 'mata' not in k else '%d dari 4%s' % (k.get('nilai', 0), ', bisa membaca gambar' if k['mata'] else ', tidak bisa membaca gambar')))
    if not os.path.exists(n): print('  naskah    : belum ada'); return
    from mesin import ide as I; v, m, _ = I.baru(n); d = I.baca(open(I.berkas(n), encoding='utf-8').read()) if os.path.exists(I.berkas(n)) else None; print('  idenya    : %s' % (d['cerita'] if d and d['cerita'] else 'tidak ada, memakai kocokan atau kata cadangan')); print('  mirip     : %s' % ('%d persen dengan %s' % (100*v, m) if m else 'belum ada pembanding'))
    A = pandu.adegan_di(n); B = pandu.pengisi(n); K = [q[5] for q in A if q[5].get('besar')]; lulus = os.path.exists(n+'.lulus') and open(n+'.lulus', 'rb').read() == open(n, 'rb').read()
    print('  cek       : %s' % ('LULUS' if lulus else 'belum lulus untuk naskah yang sekarang')); print('  tata      : %s' % ('LULUS' if pandu.sudah(n, folder(n), 'tata') else 'belum lulus untuk naskah yang sekarang')); print('  kata      : %d dari %d masih bawaan' % (len(B), len(K))); print('  dunia     : %s' % ('; '.join(' '.join(str(q[5].get(x)) for x in ('tempat', 'cahaya', 'benda', 'aksi', 'kamera')) for q in A if q[2] == 'dunia') or 'tidak ada')); print('  ceritanya : %s' % ' | '.join(' '.join(filter(None, (q.get('kecil'), q['besar']))) for q in K))
def dunia_(a):
    from mesin import rancang as R; from mesin.adegan import bpy
    if bpy: from mesin import gagasan as Q; T = dict(tempat=Q.TEMPAT, cahaya={k: '' for k in Q.CAHAYA}, benda=Q.BENDA, aksi=Q.AKSI, kamera=Q.KAMERA)
    else: T = {k: {q: '' for q in v} for k, v in R.DUNIA.items()}
    for k, v in T.items(): print('%s:' % k); [print('   %-14s %s' % q) for q in v.items()]
    print('\nContoh: D.dunia(film, 4.0, 6.0, tempat="gua", cahaya="ungu", benda="nisan", aksi="lompat", kamera="dorong", besar="ALONE")\nAtau ganti yang sudah ada: python buat.py ubah naskah.py 4 tempat=gua cahaya=ungu')
def cek(a, f=None):
    f = f or muat(a); M, I = f.periksa(peta(f))
    for g in f.pt: print(g.laporan())
    from mesin import ide as ID; v, n, r = ID.baru(a.naskah)
    if n: I.append('Paling mirip dengan %s, %d persen. Batasnya %d' % (n, 100*v, 100*ID.BATAS))
    if v > ID.BATAS: M.append('Terlalu mirip %s, %d persen, terutama %s. Kocok ide baru: python buat.py ide %s baru   lalu: python buat.py otomatis %s --paksa' % (n, 100*v, ' dan '.join(r[:2]), a.naskah, a.naskah))
    KT = [' / '.join(str(dict(q[2].resep[1]).get(n)) for n in ('kecil', 'besar') if dict(q[2].resep[1]).get(n)) for q in f.bd if getattr(q[2], 'resep', None)]; KT = [q for q in KT if q]; n = sum(len(q.replace(' / ', ' ').split()) for q in KT)
    if KT: I.append('%d kata di layar. Dibaca berurutan: %s' % (n, ' | '.join(KT)))
    from mesin import rancang as R_, pandu; tt = [(q[2].resep[4] if len(q[2].resep) > 4 else '', dict(q[2].resep[1])) for q in f.bd if getattr(q[2], 'resep', None)]; tt = [R_.tanda_tangan(x, o) for x, o in tt if x not in ('papan_atas', 'papan_dekat', 'papan_kunci', 'laga', 'kurungan', 'putar', 'rebah', 'hitung', 'buka_akhir', 'tutup_akhir')]
    if tt:
        lm = pandu.hindari(a.naskah); u = [q for q in tt if q in lm]; g = sum(isinstance(q, tuple) or q in R_.GAGASAN for q in tt); I.append('%d dari %d adegan di luar papan adalah gagasan atau dunia rakitan, %d pernah dipakai di video lain' % (g, len(tt), len(u)))
        if len(tt) >= 5 and len(u) > .6*len(tt): M.append('%d dari %d adegan sudah dipakai di video sebelumnya. Ganti beberapa dengan D.dunia(...), lihat: python buat.py dunia' % (len(u), len(tt)))
    bt = max(34, int(1.25*f.lama))
    if n > bt: M.append('%d kata di layar terlalu banyak. Paling banyak %d' % (n, bt))
    f.permainan = f.babak.get(0) if getattr(f, 'babak', None) else f.permainan
    if f.permainan and f.lagu:
        from mesin import cocok; nc, rc, sc = cocok.nilai(peta(f), [((q[2].resep[4] if getattr(q[2], 'resep', None) else q[2].__name__), q[0], q[1], dict(q[2].resep[1]) if getattr(q[2], 'resep', None) else {}) for q in f.bd], [t for t in f.permainan['detik']], next((dict(q[2].resep[1])['pukul'] for q in f.bd if getattr(q[2], 'resep', None) and q[2].resep[4] in ('laga', 'papan_kunci') and dict(q[2].resep[1]).get('besar') and not dict(q[2].resep[1]).get('babak') and q[0] > .3*f.lama and dict(q[2].resep[1]).get('pukul') == round(q[0]+.04, 2)), f.musik.get('ledakan', (f.lama*.6,))[0] if f.musik else f.lama*.6)); I.append('Cocok dengan lagu %d dari 100: %s' % (nc, ', '.join('%s %d' % q for q in rc.items())))
        if nc < 60: M.append('Videonya kurang menyatu dengan lagunya, nilainya %d. Yang lemah: %s' % (nc, ', '.join(sc)))
    if f.putaran and f.permainan:
        from mesin import susun as U_; mm, bg = U_.periksa_catur([((q[2].resep[4] if getattr(q[2], 'resep', None) else q[2].__name__), q[0], q[1], dict(q[2].resep[1]) if getattr(q[2], 'resep', None) else {}) for q in f.bd], f.permainan['langkah'], f.permainan['detik'], f.lama); M += mm; I.append('Semua %d langkah terlihat di papan, papan tampil %d persen video' % (len(f.permainan['langkah']), 100*bg) if not mm else 'Papan tampil %d persen video' % (100*bg))
    for i in I: print(' ', i)
    for i, (x, z, fn) in enumerate(f.bd): print('   %6.2f sampai %6.2f  %s' % (x, z, fn.__name__))
    for m in M: print('  BAIKI:', m)
    if not M: shutil.copyfile(a.naskah, a.naskah+'.lulus')
    print('LULUS pemeriksaan hitungan. Sekarang lihat lembar.png dengan mata.' if not M else '%d hal perlu dibaiki.' % len(M)); return not M
def render(a, f, lebar, sampel, kerja, hanya=None, pilih=None):
    """Satu proses per bidikan, supaya ingatan Blender selalu bersih. hanya = {i: [bingkai]}."""
    pl = pilihan(f, a.pilih) if pilih is None else pilih; out = {}
    for i in pl:
        d = os.path.join(kerja, '%d-%d' % (lebar, sampel), f.nama(i)+'-'+f.sidik(i)); out[i] = d; x, z = f.bingkai(i); h = hanya[i] if hanya else list(range(z-x))
        if a.ulang and f.bd[i][2].__name__ in a.ulang.split(','): shutil.rmtree(d, True)
        if all(os.path.exists(os.path.join(d, '%04d.png' % q)) for q in h): continue
        print(f.nama(i), flush=True); c = [sys.executable, os.path.abspath(__file__), '_satu', a.naskah, str(i), d, str(lebar), str(sampel), ','.join(map(str, h)) if hanya else '-']+(['--bahasa', a.bahasa] if a.bahasa else [])+(['--lagu', a.lagu, '--lagu-mulai', str(a.lagu_mulai or 0.)] if a.lagu else [])
        p = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); ekor = []
        for b in p.stdout:
            ekor = (ekor+[b])[-25:]
            if b.startswith('  '): print(b.rstrip(), flush=True)
        if p.wait(): sys.exit(''.join(ekor)+'\nBidikan %s gagal.' % f.nama(i))
    return out
def _satu(a):
    from mesin import bangun; f = muat(a); i, d, w, s, h = a.lain; bangun.jalankan(f, int(i), d, int(w), int(s), None if h == '-' else [int(q) for q in h.split(',')])
def _jadi(f, i, b, D, w, h):
    """Satu gambar mentah sesudah diberi warna akhir, sama seperti di video."""
    from PIL import Image; from mesin.pasca import olah, gaya_film; t = (f.bingkai(i)[0]+b)/f.fps; return Image.fromarray(olah(os.path.join(D[i], '%04d.png' % b), w, h, t, f.cahaya(t), terang=f.terang(t), rupa=gaya_film(f)))
def gambar(a):
    f = muat(a); w = a.lebar or 540; k = folder(a.naskah); H = {}
    for t in map(float, a.lain):
        i = max(j for j in range(len(f.bd)) if f.bd[j][0] <= t+1e-6); H.setdefault(i, []).append(min(f.bingkai(i)[1]-f.bingkai(i)[0]-1, max(0, round(t*f.fps)-f.bingkai(i)[0])))
    D = render(a, f, w, a.sampel or 8, k, H, sorted(H))
    for i, L in H.items():
        for q in L: t = (f.bingkai(i)[0]+q)/f.fps; p = os.path.join(k, 'gambar-%05.2f.png' % t); _jadi(f, i, q, D, w, int(w*f.rasio[1]/f.rasio[0]/2)*2).save(p); print(p)
def lembar(a):
    from PIL import Image, ImageDraw; f = muat(a); w = a.lebar or 252; k = folder(a.naskah); P = pilihan(f, a.pilih); H = {}
    for i in P: n = f.bingkai(i)[1]-f.bingkai(i)[0]; H[i] = sorted({int(n*.12), n//2, int(n*.88)})
    D = render(a, f, w, a.sampel or 4, k, H, P); h = int(w*f.rasio[1]/f.rasio[0]/2)*2; q = [(i, b) for i in P for b in H[i]]; kl = a.kolom; im = Image.new('RGB', (kl*w, -(-len(q)//kl)*h)); G_ = {(i, b): _jadi(f, i, b, D, w, h) for i, b in q}; dr = ImageDraw.Draw(im)
    for j, (i, b) in enumerate(q): x, y = j % kl*w, j//kl*h; im.paste(G_[i, b], (x, y)); dr.rectangle([x, y, x+110, y+13], fill=(0, 0, 0)); dr.text((x+3, y+1), '%.2f %s' % ((f.bingkai(i)[0]+b)/f.fps, f.bd[i][2].__name__), fill=(255, 230, 0))
    p = os.path.join(k, a.keluar or 'lembar.png'); im.save(p); print(p)
    from mesin import pandu; N = pandu.nilai_gambar([(f.nama(i), [G_[i, b] for b in H[i]]) for i in P]); m = 0; MS = {}; print('\nDinilai dengan angka (gelap, silau, rinci, gerak 0 sampai 1):')
    for i, (n, q, M) in zip(P, N): MS.update({i: M} if M else {}); print('  %-20s %-20s gelap %.2f silau %.2f rinci %.3f gerak %.3f' % (n, q['warna'], q['gelap'], q['silau'], q['rinci'], q['gerak'])); [print('      BAIKI: '+z) for z in M]; m += len(M)
    print('LULUS penilaian angka.' if not m else '%d hal perlu dibaiki.' % m)
    if not a.pilih:
        if f.putaran and not a.keluar: m += _putar(a, f, D, H)
        if not m: pandu.catat(a.naskah, k, 'lihat')
        print('Berikutnya: python buat.py lanjut '+a.naskah)
    return MS
def _putar(a, f, D, H):
    """Membandingkan gambar terakhir dengan gambar pertama. 0 kalau menyambung."""
    from PIL import Image; import numpy as np; n = len(f.bd)-1; w = a.lebar or 252; z = f.bingkai(n)[1]-f.bingkai(n)[0]-1; k = folder(a.naskah); E = render(a, f, w, a.sampel or 4, k, {0: [0], n: [z]}, [0, n]); A = [np.asarray(Image.open(os.path.join(E[i], '%04d.png' % b)).convert('RGB').resize((90, 160)), 'f4')/255 for i, b in ((0, 0), (n, z))]; d = float(np.abs(A[0]-A[1])[44:].mean()); gl = A[0].mean() < .03; print('BAIKI: gambar pertama hitam, ganti tempat= di adegan pertama dan terakhir') if gl else print('Putaran: gambar terakhir dan pertama beda %.3f. %s' % (d, 'Menyambung.' if d < .05 else 'BAIKI: belum menyambung, samakan tempat dan cahaya adegan pertama dan terakhir')); return int(d >= .05 or gl)
def video(a, coba=False):
    from mesin.pasca import rakit; f = muat(a); k = folder(a.naskah); w, s = (216, 3) if coba else MUTU[a.mutu]; w, s = a.lebar or w, a.sampel or s
    if not coba and not a.paksa and not cek(a, f): sys.exit('Baiki dulu, atau tambah --paksa kalau memang disengaja.')
    from mesin import pandu; b = pandu.pengisi(a.naskah)
    if len(b) > 2 and not a.paksa and not pandu._baca(os.path.join(k, 'jalan.json'), {}).get('cerita'): sys.exit('%d adegan masih memakai kata cadangan, jadi videonya akan terasa sama dengan video lain. Tulis katamu: python buat.py kata %s' % (len(b), a.naskah))
    D = render(a, f, w, s, k)
    if a.pilih: print('Bidikan pilihan selesai. Jalankan lagi tanpa --pilih untuk menggabungkan.'); return
    L = [os.path.join(D[i], '%04d.png' % q) for i in range(len(f.bd)) for q in range(f.bingkai(i)[1]-f.bingkai(i)[0])]; wav = f.suara(os.path.join(k, 'suara.wav')); o = a.keluar or os.path.join(k, 'coba.mp4' if coba else 'video.mp4'); print('Menggabungkan %d gambar' % len(L), flush=True); rakit(f, L, o, 360 if coba else 1080, wav, laju=a.laju); print('JADI:', o, '%.1f MB' % (os.path.getsize(o)/1e6))
    pandu.catat(a.naskah, k, 'coba' if coba else 'video')
    if not coba: from mesin import ide as ID; ID.ingat(a.naskah); print('Berikutnya: python buat.py lanjut '+a.naskah)
def _tata_semua(a, P=None):
    """Semua bidikan dibangun tanpa render, dua sampai tiga sekaligus. {nomor: [masalah]}."""
    from concurrent.futures import ThreadPoolExecutor
    f = muat(a); P = pilihan(f, a.pilih) if P is None else P; H = {}
    def satu(i): c = [sys.executable, os.path.abspath(__file__), '_tata', a.naskah, str(i)]+(['--bahasa', a.bahasa] if a.bahasa else []); return i, subprocess.run(c, capture_output=True, text=True, encoding='utf-8', errors='replace')
    with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2)-1))) as E:
        for i, r in E.map(satu, P):
            if r.returncode: print('  GALAT di %s:\n%s' % (f.nama(i), r.stdout[-300:]+r.stderr[-1200:])); H[i] = ['galat']; continue
            L = [q[7:] for q in r.stdout.splitlines() if q.startswith('TATA:: ')]; print('  %-20s %s' % (f.nama(i), 'baik' if not L else ''), flush=True); [print('      BAIKI: detik '+q) for q in L]
            if L: H[i] = L
    return H
def tata(a):
    from mesin import pandu; H = _tata_semua(a); print('LULUS tata letak.' if not H else '%d adegan perlu dibaiki. Biar dibaiki otomatis: python buat.py baiki %s' % (len(H), a.naskah))
    if not a.pilih:
        if not H: pandu.catat(a.naskah, folder(a.naskah), 'tata')
        print('Berikutnya: python buat.py lanjut '+a.naskah)
    return not H
def _tata(a):
    from mesin import tata as T; f = muat(a); [print('TATA:: '+q) for q in T.periksa(f, int(a.lain[0]))]
def status(a):
    f = muat(a); w, s = MUTU[a.mutu]; w, s = a.lebar or w, a.sampel or s; k = os.path.join(folder(a.naskah), '%d-%d' % (w, s)); J = T = 0
    for i in range(len(f.bd)): x, z = f.bingkai(i); n = len(glob.glob(os.path.join(k, f.nama(i)+'-'+f.sidik(i), '????.png'))); J += n; T += z-x; print('  %-24s %3d dari %3d' % (f.nama(i), n, z-x))
    print('%d dari %d gambar selesai' % (J, T))
if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('perintah'); P.add_argument('naskah', nargs='?', default='naskah.py'); P.add_argument('lain', nargs='*'); [P.add_argument('--'+q) for q in ('pgn', 'asal', 'kunci', 'fen', 'ciri', 'warna', 'judul', 'lawan', 'kecil', 'besar', 'gaya', 'main', 'tema')]; P.add_argument('--benih', type=int); P.add_argument('--dari', type=float); P.add_argument('--sampai', type=float); P.add_argument('--kolom', type=int, default=6); P.add_argument('--lebar', type=int); P.add_argument('--sampel', type=int); P.add_argument('--mutu', default='sedang', choices=list(MUTU)); P.add_argument('--mesin'); P.add_argument('--mulai', type=int, default=0); P.add_argument('--laju', type=int, default=12000, help='kbit per detik video jadi'); P.add_argument('--keluar'); P.add_argument('--bahasa'); P.add_argument('--lagu'); P.add_argument('--lagu-mulai', type=float); P.add_argument('--pilih'); P.add_argument('--ulang'); P.add_argument('--paksa', action='store_true'); P.add_argument('--acak', action='store_true', help='tanpa ide sendiri, untuk uji'); P.add_argument('--lama', type=float); P.add_argument('--partai'); P.add_argument('--pas', action='store_true', help='pakai lagu apa adanya'); P.add_argument('--sa', action='store_true'); P.add_argument('--nc', action='store_true'); P.add_argument('--api', help=argparse.SUPPRESS); a = P.parse_args()
    from mesin import bantu
    c = dict(siap=siap, otomatis=otomatis, panjang=lambda a: (setattr(a, 'lama', a.lama or 60.), panjang(a), print('Lanjut: python buat.py rancang judul.py --lagu "%s"' % (a.keluar or os.path.splitext(a.naskah)[0]+'-panjang.mp3'))), baiki=baiki, partai=lambda a: __import__('mesin.pandu', fromlist=['x']).partai_(), catur=catur_, nilai=bantu.nilai, ide=ide_, benda=benda_, mainan=lambda a: __import__('mesin.mainan', fromlist=['x']).cetak(), lihat=lihat, beda=beda_, baru=bantu.baru, dengar=dengar, bagian=bagian, rancang=rancang, adegan=adegan_, potong=potong, cari=cari, ambil=ambil, saring=saring, cek=cek, lanjut=lanjut, kata=kata, rapor=rapor, ubah=ubah, pulih=pulih, dunia=dunia_, mata=lambda a: __import__('mesin.pandu', fromlist=['x']).mata(([] if a.naskah == 'naskah.py' else [a.naskah])+a.lain), tokoh=lambda a: __import__('mesin.pandu', fromlist=['x']).tokoh(a.naskah, a.fen), lembar=lembar, gambar=gambar, coba=lambda a: video(a, True), video=video, status=status, tata=tata, _tata=_tata, _satu=_satu).get(a.perintah)
    if c is None:
        import difflib; q = difflib.get_close_matches(a.perintah, 'siap otomatis ide benda lihat beda baiki partai panjang mata bagian tokoh rancang kata ubah pulih rapor cek tata lembar coba video status adegan dunia catur dengar potong cari ambil saring gambar ide baru lanjut nilai'.split(), 1, .6)
        sys.exit('Perintah %r tidak ada.%s Tidak tahu harus apa? python buat.py lanjut' % (a.perintah, ' Maksudmu %r?' % q[0] if q else ''))
    if a.perintah not in ('partai', 'panjang', 'ide', 'benda', 'beda', 'baru', 'rancang', 'adegan', 'lanjut', 'kata', 'rapor', 'mata', 'tokoh', 'dunia', 'catur', 'nilai', 'dengar', 'bagian', 'potong', 'cari', 'ambil', 'saring'): perlu()
    c(a)
