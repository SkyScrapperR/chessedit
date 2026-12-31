#!/usr/bin/env python3
"""chess-edit: video chess edit 9:16 dari satu lagu dan satu partai.

BINGUNG HARUS APA? Jalankan ini. Ia selalu mencetak satu perintah berikutnya:
  python buat.py lanjut [naskah.py]

Utama, urut dipakai
  siap                      periksa pemasangan dan kecepatan render
  mata                      uji apakah kamu bisa membaca gambar
  bagian  lagu.mp3          3 potongan terbaik dari lagu utuh (--lama 30)
  partai                    30 gambit, jebakan, pengorbanan, dan partai terkenal yang langkahnya sudah dicek
  ide     judul.py --lagu l.mp3   lembar ide: partai, kejadian terkuatnya, dan usulan acak. Isi, lalu: ide judul.py periksa
          tambahan: --partai NAMA | --pgn "1. e4 ..." | --lama 75 | --bahasa en|id. Bahan lain: ide judul.py baru
  pilihan                   semua ruang, cahaya, kamera, pakaian, bahan buah, dan huruf, dengan artinya
  otomatis judul.py         dari ide yang lulus sampai lembar gambar
  kata    judul.py          daftar kata tiap adegan
  kata    judul.py 4 --kecil "so" --besar "ALONE"               ganti kata adegan nomor 4
  ubah    judul.py 4 cahaya=NILAI kamera=NILAI                   ganti pilihan adegan nomor 4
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
  catur "PGN atau FEN"      bukti langkah sah. nilai "PGN" --mesin stockfish  mutu langkah
  dengar lagu.mp3           peta ketukan.  potong lagu.mp3 1:12.5  potong sendiri
  cari "dark pop" / ambil 2 / saring acuan.mp3 folder          mencari lagu berlisensi bebas
  gambar judul.py 4.5 12    gambar di detik tertentu (--lebar 360)
  beda    a.py b.py         seberapa mirip videonya, dalam persen
Pilihan: --bahasa en|id, --lagu berkas, --pilih nama,nama, --ulang nama,nama, --mutu cepat|sedang|tinggi"""
import sys, os, json, time, glob, random, shutil, subprocess, argparse, importlib.util
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
for q in (sys.stdout, sys.stderr):
    try: q.reconfigure(encoding='utf-8', errors='replace')   # konsol Windows
    except Exception: pass
MUTU = dict(cepat=(432, 4), sedang=(648, 4), tinggi=(1080, 10))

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
    import bpy; from mesin import suara, Film, bangun, adegan as D
    print('Python', sys.version.split()[0]); print('Blender', bpy.app.version_string); print('ffmpeg:', suara.ffmpeg()); f = Film('uji', 4., musik=dict(bpm=120, ledakan=(2.,))); f.main('f3 e5 g4 Qh4#', [.5, 1., 1.5, 2.5]); D.papan(f, 0., 2., ruang='galeri'); D.peran(f, 2., 4., langkah=4, ruang='singgasana'); d = os.path.join(DIR, 'kerja-uji'); shutil.rmtree(d, True); w, s = MUTU['sedang']; T = []
    for i in (0, 1): bangun.jalankan(f, i, d+'/%d' % i, w, s, [10]); t = time.time(); bangun.jalankan(f, i, d+'/%d' % i, w, s, [20]); T.append(time.time()-t)
    shutil.rmtree(d, True); q = .6*T[0]+.4*T[1]-1.5   # pemasangan ruang tidak ikut dihitung
    print('Perkiraan video 60 detik: cepat %.1f jam, sedang %.1f jam, tinggi %.1f jam' % tuple(max(.3, q)*(.25+.75*(b/w)**2*(c/s))*1440/3600 for b, c in MUTU.values())); from mesin import pandu; k = pandu._baca(pandu.KEMAMPUAN, {}); k['siap'] = True; pandu._tulis(pandu.KEMAMPUAN, k); print('SIAP'); print('Berikutnya: python buat.py lanjut')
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
def _bahan(a, K):
    """Menyiapkan lagu dan partai. Yang tidak ditulis dipilihkan."""
    from mesin import pandu, ide as I
    from mesin.catur import papan_dari
    if not a.lagu: sys.exit('Butuh lagu: --lagu lagu.mp3. Belum punya? Baca panduan/lagu.md')
    if not os.path.exists(a.lagu): sys.exit('Lagu tidak ditemukan: '+a.lagu)
    p = _peta_lagu(a.lagu)
    if p['lama'] > 95: sys.exit('Lagunya %.0f detik. Pilih dulu bagian terbaiknya: python buat.py bagian "%s"' % (p['lama'], a.lagu))
    lama = a.lama or 60.
    if not p.get('putar') and (p['lama'] < .85*lama or p['lama'] > lama+18 or not a.pas):   # lagu disusun supaya panjangnya pas dan ujungnya menyambung
        o = os.path.splitext(a.lagu)[0]+'-panjang.mp3'
        if not os.path.exists(o) or abs(_peta_lagu(o)['lama']-lama) > 6: panjang(argparse.Namespace(naskah=a.lagu, lama=lama, keluar=o))
        a.lagu = o; p = _peta_lagu(o)
    if a.pgn:
        t = open(a.pgn, encoding='utf-8').read() if a.pgn.lower().endswith('.pgn') else a.pgn
        from mesin.catur import Partai
        try: g = Partai(pgn=t, fen=a.fen) if not a.fen else Partai(fen=a.fen, langkah=t)
        except ValueError as e: sys.exit('Partainya belum bisa dibaca. '+str(e))
        P = dict(nama='sendiri', judul=a.judul or 'Partai pengguna', langkah=' '.join(q['san'] for q in g.langkah), sumber='dari pengguna', **(dict(fen=a.fen) if a.fen else {}))
    else:
        try: P = I.pilih_partai(pandu.koleksi(), p['lama'], a.partai, a.benih, a.naskah)
        except ValueError as e: sys.exit(str(e))
        lain = (K.get('partai') or {}).get('nama')
        if lain == P['nama'] and not a.partai: P = I.pilih_partai([q for q in pandu.koleksi() if q['nama'] != lain], p['lama'], None, a.benih, a.naskah)
    n = len(P['langkah'].split())
    if n < p['lama']/6: print('CATATAN: partai ini cuma %d langkah, agak sedikit untuk %.0f detik. Bisa juga --lama %d.' % (n, p['lama'], max(20, round(n*3.4))))
    if n > p['lama']*1.0: sys.exit('Partai ini %d langkah, terlalu banyak untuk %.0f detik. Pakai partai lain, atau beri posisi tengahnya: --fen "..." --pgn "langkah sisanya"' % (n, p['lama']))
    return p, P
def _peta_lagu(l):
    from mesin import suara; n = os.path.splitext(l)[0]+'.peta.json'
    if not os.path.exists(n): json.dump(suara.dengar(suara.baca(l)), open(n, 'w'))
    return json.load(open(n))
def _siapkan(a, K):
    """Mengukur lagu, memilih partai, mengocok usulan, dan menulis lembar ide kosong."""
    from mesin import ide as I, cocok, sutradara as SU
    for k in ('lagu', 'lama', 'bahasa', 'judul'): setattr(a, k, getattr(a, k) or K.get(k))
    if (K.get('partai') or {}).get('nama') == 'sendiri' and not a.pgn and not a.partai: a.pgn, a.fen = K['partai']['langkah'], K['partai'].get('fen')
    p, P = _bahan(a, K); sf = cocok.sifat(a.lagu); bn = a.benih if a.benih is not None else random.SystemRandom().randrange(10**6)
    K = dict(lagu=os.path.abspath(a.lagu), lama=a.lama, bahasa=a.bahasa or 'en', judul=a.judul, partai=P, benih=bn); U = I.susunan(K); K['kocok'] = I.kocok(a.naskah, U, P['langkah'].split(), P.get('fen'), a.benih, sf['saran']); I.simpan(a.naskah, K); open(I.berkas(a.naskah), 'w', encoding='utf-8').write(I.formulir(a.naskah, K, U, sf['kalimat'], K['bahasa'])); return K
def ide_(a):
    """Lembar ide: membuat, mengisi per baris, memeriksa, atau mengocok ulang."""
    from mesin import ide as I
    if a.naskah == 'naskah.py': sys.exit('Tulis nama naskahnya: python buat.py ide judul.py --lagu lagu.mp3')
    if not a.naskah.endswith('.py'): a.naskah += '.py'
    p = I.berkas(a.naskah); K = I.bahan(a.naskah); x = [q for q in a.lain if ':' in q]; kata = [q.lower() for q in a.lain if ':' not in q]
    if not K or 'baru' in kata or a.partai and a.partai != K['partai']['nama'] or a.pgn: K = _siapkan(a, K); print(open(p, encoding='utf-8').read())
    if x:   # mengisi tanpa editor: tiap argumen satu baris
        B = open(p, encoding='utf-8').read().split('\n')
        for q in x:
            k = q.split(':', 1)[0].strip().lower(); i = next((i for i, l in enumerate(B) if not l.startswith('#') and l.split(':', 1)[0].strip().lower() == k), None)
            if i is None: B.append(q)
            else: B[i] = q
        open(p, 'w', encoding='utf-8').write('\n'.join(B))
    d = I.baca(open(p, encoding='utf-8').read())
    if not d['cerita'] and not d['kata'] and not d['adegan'] and not d['galat']: print('\n>>> Isi %s dengan ceritamu sendiri. Lalu jalankan:\n    python buat.py ide %s periksa' % (p, a.naskah)); return None
    M, C = I.periksa(d, K, I.susunan(K), a.naskah, K['bahasa']); [print('  '+q) for q in C]; [print('  BAIKI: '+q) for q in M]
    print('IDE LULUS. Berikutnya: python buat.py otomatis '+a.naskah if not M else '%d hal perlu dibaiki di %s. Sesudah itu: python buat.py ide %s periksa' % (len(M), p, a.naskah)); return None if M else d
def pilihan_(a):
    """Semua nilai yang boleh dipakai di lembar ide, dengan artinya."""
    from mesin import panggung as PG, rupa as RU, juru as JR
    for k, D in (('ruang', PG.RUANG), ('cahaya', {q: PG.ARTI_CAHAYA[q] for q in PG.CAHAYA}), ('kamera adegan peran', PG.KAMERA), ('pakaian', PG.PAKAIAN), ('warna kain', PG.KAIN), ('warna papan', PG.PAPAN), ('buah', RU.BUAH), ('huruf', RU.HURUF), ('gaya kamera papan, diatur mesin', JR.GAYA)):
        print('\n%s:' % k); print('\n'.join('   %-12s %s' % q for q in D.items()) if isinstance(D, dict) else '   '+', '.join(D))
def beda_(a):
    """Seberapa mirip naskah naskah ini satu sama lain, atau satu naskah dengan semua video sebelumnya."""
    from mesin import beda as B, ide as I; F = [q for q in [a.naskah]+a.lain if os.path.exists(q)]
    if not F: sys.exit('Tulis satu atau beberapa naskah: python buat.py beda a.py b.py')
    if len(F) > 1: B.tabel([(os.path.basename(q)[:-3], B.sidik(q)) for q in F]); return
    v, n, r = I.baru(F[0]); print('Paling mirip dengan %s, %d persen. Yang paling mirip: %s' % (n, 100*v, ', '.join(r)) if n else 'Belum ada video lain untuk dibandingkan')
def rancang(a):
    """Lembar ide yang lulus menjadi naskah."""
    from mesin import ide as I, sutradara as SU
    if a.naskah == 'naskah.py': sys.exit('Tulis nama naskahnya: python buat.py otomatis judul.py --lagu lagu.mp3')
    K = I.bahan(a.naskah)
    if a.acak: K = K or _siapkan(a, {}); d = I.acak(K, I.susunan(K), K['bahasa']); print('Mode acak: ruang dan katanya dari kocokan mesin, hanya untuk menguji pemasangan. Untuk video sungguhan, isi lembar idenya.')
    else:
        d = ide_(argparse.Namespace(**dict(vars(a), lain=[])))
        if d is None: return None
        K = I.bahan(a.naskah)
    U = I.susunan(K); P = K['partai']; k = K['kocok']; Q = dict(papan=d['papan'], adegan=d['adegan'], kostum=d['kostum'], kata=d['kata'], cerita=d['cerita'], buka_gaya=k['buka_gaya'], tokoh=d['tokoh'], rupa=dict(tokoh=d['tokoh'], buah=d['buah'], huruf=d['huruf'], gaya=k['gaya'])); R = SU.rinci(U, P['langkah'], P.get('fen'), Q, K['benih']); lama = _peta_lagu(K['lagu'])['lama']
    open(a.naskah, 'w', encoding='utf-8').write(SU.tulis(K.get('judul') or os.path.splitext(os.path.basename(a.naskah))[0].replace('_', ' '), K['lagu'], lama, P, U, R, Q, K['bahasa'])); print('Naskah jadi: %s, %d adegan, %.0f detik, langkah terakhir di detik %.1f' % (a.naskah, len(R), lama, U['puncak'])); return a.naskah
def otomatis(a):
    """Dari ide yang lulus sampai lembar gambar: menyusun, memeriksa, dan membaiki sendiri. Bisa diulang kalau terputus."""
    from mesin import pandu
    if a.naskah == 'naskah.py': a.naskah = 'video.py'
    if not a.naskah.endswith('.py'): a.naskah += '.py'
    if not os.path.exists(a.naskah) or a.paksa:
        print('== 1 dari 3: menyusun')
        if rancang(a) is None: return   # lembar idenya belum diisi atau belum lulus
    else: print('== 1 dari 3: naskah %s sudah ada, dilanjutkan. Mau disusun ulang dari lembar ide? Tambah --paksa' % a.naskah)
    a.lagu = a.bahasa = None; a.paksa = False; k = folder(a.naskah)
    if not cek(a): sys.exit('Naskahnya belum lulus cek. Baiki lembar idenya, lalu: python buat.py otomatis %s --paksa' % a.naskah)
    print('== 2 dari 3: memeriksa dan membaiki tata letak', flush=True)
    if not pandu.sudah(a.naskah, k, 'tata'): baiki(a)
    print('== 3 dari 3: menggambar tiap adegan', flush=True)
    d = pandu._baca(os.path.join(k, 'jalan.json'), {}); mulai = int(d.get('putaran', 0))   # dijalankan ulang berarti mencoba pilihan berikutnya, bukan yang sama
    for putaran in range(mulai, mulai+4):
        a.pilih = None; H = lembar(a); pandu.catat(a.naskah, k, 'putaran', putaran+1)
        if not H: break
        if putaran == mulai+3 or not _ganti(a, H, putaran, 'gambar'): break
        if not cek(a): pulih(a); break
        baiki(a)
    if H: _tahan(a, H)
    lanjut(a)
LEGA = ('senja', 'badai', 'hujan', 'katedral', 'awan')   # ruang yang hampir selalu menghasilkan gambar kuat
def _tahan(a, H):
    """Hasil yang masih lemah tidak boleh diteruskan ke render penuh. Satu dua adegan yang cacatnya ringan masih boleh lewat, asal disebutkan."""
    from mesin import pandu; n = len(pandu.adegan_di(a.naskah)); berat = {i: m for i, m in H.items() if any(q in ' '.join(m) for q in ('terlalu gelap', 'menyatu', 'sulit dibaca', 'hitam', 'menyala', 'tidak ada di layar'))}; k = folder(a.naskah); mutu = round(100*(1-(len(berat)+.4*(len(H)-len(berat)))/n))
    pandu.catat(a.naskah, k, 'mutu', mutu); pandu.catat(a.naskah, k, 'sisa', '; '.join('adegan %d %s' % (i+1, m[0]) for i, m in H.items()))
    if not berat and mutu >= 92: print('Mutu gambar %d dari 100. %d adegan masih kurang mulus, sebutkan ke pengguna.' % (mutu, len(H))); return pandu.catat(a.naskah, k, 'lihat')
    print('DITAHAN. Mutu gambar %d dari 100, belum boleh dirender penuh. Yang lemah:' % mutu)
    for i, m in H.items(): print('  adegan %d: %s' % (i+1, m[0]))
    print('Jalankan lagi perintah ini, ia mencoba pilihan lain: python buat.py otomatis '+a.naskah)
def _ganti(a, H, ke, soal='tata'):
    """Mengganti satu pilihan di tiap adegan bermasalah. H = {nomor bidikan: [masalah]}. Mengembalikan jumlah yang diganti."""
    from mesin import pandu, panggung as PG; A = pandu.adegan_di(a.naskah); n = 0
    for i, m in H.items():
        nm, o = A[i][2], A[i][5]; d = {}; teks = ' '.join(m); tt = [A[j][5].get('kamera') for j in (i-1, i+1) if 0 <= j < len(A)]
        if nm == 'papan':
            if o.get('mundur') or i == 0 and soal == 'gambar': continue
            g = [q for q in (('ayun', 'dekat', 'tarik', 'atas') if soal == 'gambar' else ('utuh', 'ayun', 'atas', 'tarik')) if q != o.get('gaya')]; d = dict(gaya=g[(ke//2) % len(g)], akhir='') if ke % 2 == 0 else dict(ruang=[q for q in LEGA if q != o.get('ruang')][(ke//2+i) % 4]) if soal == 'gambar' else dict(pandang='hitam' if o.get('pandang') != 'hitam' else 'putih')
        elif soal == 'gambar' and any(q in teks for q in ('gelap', 'menyatu', 'hitam', 'menyala', 'dibaca', 'nyaris sama')): q = [c for c in ('emas', 'dingin', 'lilin') if c != o.get('cahaya')]; d = dict(cahaya=q[(ke//2) % len(q)]) if ke % 2 == 0 and 'dibaca' not in teks and 'sama' not in teks else dict(ruang=[q for q in LEGA if q != o.get('ruang')][(ke//2+i) % 4])   # cahaya dulu, lalu ruangnya
        elif ke % 2 == 0: q = [c for c in ('dorong', 'mundur', 'geser', 'atas', 'putar') if c != o.get('kamera') and c not in tt]; d = dict(kamera=q[(ke//2) % len(q)])
        else: d = dict(benih=int(o.get('benih', 1))+1+ke)
        lama = open(a.naskah, encoding='utf-8').read()
        try: print('   mengganti adegan %d (%s): %s' % (i+1, nm, ' '.join('%s=%s' % q for q in d.items()))); pandu.ubah(a.naskah, i+1, **d); muat(a); n += 1
        except ValueError: open(a.naskah, 'w', encoding='utf-8').write(lama)
    return n
def baiki(a):
    """Memeriksa tata letak lalu mencoba pilihan lain untuk adegan yang bermasalah, paling banyak empat putaran."""
    from mesin import pandu; H = _tata_semua(a, None)
    for ke in range(4):
        if not H or not _ganti(a, H, ke): break
        H = _tata_semua(a, sorted(H))
    if not cek(a): pulih(a)
    k = folder(a.naskah); pandu.catat(a.naskah, k, 'tata'); pandu.catat(a.naskah, k, 'sisa', '; '.join('adegan %d %s' % (i+1, m[0].split('  ')[-1]) for i, m in H.items()))
    print('LULUS tata letak.' if not H else '%d adegan masih bertanda sesudah semua pilihan dicoba: %s. Boleh dilanjutkan, tapi sebutkan ke pengguna.' % (len(H), ', '.join(str(i+1) for i in H)))
    return not H
def adegan_(a):
    from mesin import adegan as D; import inspect
    for n, q in D.DAFTAR.items(): print('%-13s %s%s' % (n, q.__doc__, '  Pilihan khusus: '+', '.join(q.khusus) if q.khusus else ''))
    print('\nPilihan semua adegan: kecil, besar, pukul, masuk (kiri kanan atas bawah), kuat')
def lanjut(a):
    from mesin import pandu; n = a.naskah if a.naskah != 'naskah.py' or os.path.exists(a.naskah) else None
    if n and not n.endswith('.py'): n += '.py'
    a.naskah = n or 'naskah.py'; pandu.lanjut(n, folder, lambda: cek(a))
def kata(a):
    from mesin import pandu
    if not os.path.exists(a.naskah): sys.exit('Naskah tidak ditemukan: '+a.naskah)
    if a.lain:
        try:
            if a.besar and len(a.besar) > 14: sys.exit('"%s" %d huruf, terlalu panjang. Paling banyak 14, lebih enak di bawah 12.' % (a.besar, len(a.besar)))
            print(pandu.ubah(a.naskah, int(a.lain[0]), kecil=a.kecil, besar=a.besar.upper() if a.besar else a.besar)); return
        except ValueError as e: sys.exit('Tidak jadi. '+str(e))
    pandu.daftar_kata(a.naskah); print('\nGanti dengan: python buat.py kata %s NOMOR --kecil "..." --besar "..."   (isi "" untuk mengosongkan)' % a.naskah)
def ubah(a):
    from mesin import pandu
    if len(a.lain) < 2: pandu.daftar_kata(a.naskah); sys.exit('\nTulis nomor adegan dan pilihannya: python buat.py ubah %s 4 cahaya=NILAI kamera=NILAI' % a.naskah)
    lama = open(a.naskah, encoding='utf-8').read()
    def isi(v): return True if v == 'True' else False if v == 'False' else float(v) if v.replace('.', '', 1).isdigit() else v
    try: b = pandu.ubah(a.naskah, int(a.lain[0]), **{k: isi(v) for k, v in (q.split('=', 1) for q in a.lain[1:])}); muat(a); print(b)
    except ValueError as e: open(a.naskah, 'w', encoding='utf-8').write(lama); sys.exit('Tidak jadi, naskah dikembalikan. '+str(e))
def pulih(a):
    if not os.path.exists(a.naskah+'.lulus'): sys.exit('Belum ada versi yang pernah lulus. Jalankan otomatis lagi dengan --paksa.')
    shutil.copyfile(a.naskah+'.lulus', a.naskah); print('Naskah dikembalikan ke versi terakhir yang LULUS cek. Berikutnya: python buat.py lanjut '+a.naskah)
def rapor(a):
    """Ringkasan apa yang benar benar terbukti, untuk membandingkan model."""
    from mesin import pandu; k = pandu._baca(pandu.KEMAMPUAN, {}); n = a.naskah; print('RAPOR'); print('  mata      : %s' % ('belum diuji' if 'mata' not in k else '%d dari 4%s' % (k.get('nilai', 0), ', bisa membaca gambar' if k['mata'] else ', tidak bisa membaca gambar')))
    if not os.path.exists(n): print('  naskah    : belum ada'); return
    from mesin import ide as I; v, m, _ = I.baru(n); d = I.baca(open(I.berkas(n), encoding='utf-8').read()) if os.path.exists(I.berkas(n)) else None; print('  ceritanya : %s' % (d['cerita'] if d and d['cerita'] else 'tidak ada, memakai kocokan')); print('  partai    : %s' % (I.bahan(n).get('partai') or {}).get('judul')); print('  mirip     : %s' % ('%d persen dengan %s' % (100*v, m) if m else 'belum ada pembanding'))
    A = pandu.adegan_di(n); lulus = os.path.exists(n+'.lulus') and open(n+'.lulus', 'rb').read() == open(n, 'rb').read(); print('  cek       : %s' % ('LULUS' if lulus else 'belum lulus untuk naskah yang sekarang')); print('  tata      : %s' % ('LULUS' if pandu.sudah(n, folder(n), 'tata') else 'belum lulus untuk naskah yang sekarang')); print('  adegan    : %s' % '; '.join(' '.join(str(q[5].get(x)) for x in ('langkah', 'ruang', 'cahaya', 'kamera')) for q in A if q[2] == 'peran')); print('  kata      : %s' % ' | '.join(' '.join(filter(None, (q[5].get('kecil'), q[5].get('besar')))) for q in A if q[5].get('kecil') or q[5].get('besar')))
def cek(a, f=None):
    f = f or muat(a); M, I = f.periksa(peta(f))
    for g in f.pt: print(g.laporan())
    from mesin import ide as ID; v, n, r = ID.baru(a.naskah)
    if n: I.append('Paling mirip dengan %s, %d persen. Batasnya %d' % (n, 100*v, 100*ID.BATAS))
    if v > ID.BATAS: M.append('Terlalu mirip %s, %d persen, terutama %s. Kocok ide baru: python buat.py ide %s baru   lalu: python buat.py otomatis %s --paksa' % (n, 100*v, ' dan '.join(r[:2]), a.naskah, a.naskah))
    KT = [' / '.join(str(getattr(q[2], 'o', {}).get(n)) for n in ('kecil', 'besar') if getattr(q[2], 'o', {}).get(n)) for q in f.bd]; KT = [q for q in KT if q]; n = sum(len(q.replace(' / ', ' ').split()) for q in KT)
    if KT: I.append('%d kata di layar. Dibaca berurutan: %s' % (n, ' | '.join(KT)))
    bt = max(34, int(1.25*f.lama))
    if n > bt: M.append('%d kata di layar terlalu banyak. Paling banyak %d' % (n, bt))
    O = [(q[2].jenis, q[0], q[1], q[2].o) if hasattr(q[2], 'jenis') else (q[2].__name__, q[0], q[1], {}) for q in f.bd]
    if f.permainan and f.lagu:
        from mesin import cocok; nc, rc, sc = cocok.nilai(peta(f), O, f.permainan['detik'], f.permainan['detik'][-1]); I.append('Cocok dengan lagu %d dari 100: %s' % (nc, ', '.join('%s %d' % q for q in rc.items())))
        if nc < 60: M.append('Videonya kurang menyatu dengan lagunya, nilainya %d. Yang lemah: %s' % (nc, ', '.join(sc)))
    if f.permainan:
        G = f.permainan; pp = [q for q in O if q[0] == 'papan' and not q[3].get('mundur')]; tak = [str(i+1) for i, t in enumerate(G['detik']) if not any(x-.02 <= t < z-.08 for _, x, z, _ in pp)]; bg = sum(z-x for n_, x, z, _ in O if n_ == 'papan')/f.lama
        from mesin import juru as JR, adegan as AD_
        for i, q in enumerate(O):
            if q[0] != 'papan' or q[3].get('mundur'): continue
            for n_, kt, _ in JR.cacat(JR.ukur(G['langkah'], G['detik'], G['fen'], q[1], q[2], AD_.jalur_papan(f, q[1], q[2], q[3])['jalur'], q[3].get('pandang', 'putih'))): (M if 'luar' in kt else I).append('Adegan %d, langkah %d: %s. Ganti gaya= atau benih= adegan itu' % (i+1, n_, kt))
        if tak: M.append('Langkah %s tidak terlihat di papan. Tiap langkah harus mendarat saat papannya tampil' % ', '.join(tak[:8]))
        I.append('%d langkah terlihat di papan, papan tampil %d persen video' % (len(G['langkah'])-len(tak), 100*bg))
        if bg < .38: M.append('Papannya cuma %d persen video. Penonton catur mau melihat langkahnya' % (100*bg))
        if f.putaran and not O[-1][3].get('mundur'): M.append('Adegan terakhir harus papan(..., mundur=True) supaya ujungnya menyambung ke awal')
        J_ = [min(b-c for b, c in zip(G['detik'][1:], G['detik']))] if len(G['detik']) > 1 else [1]
        if J_[0] < .15: M.append('Ada dua langkah yang jaraknya cuma %.2f detik, terlalu cepat untuk mata' % J_[0])
        rg = [q[3].get('ruang') for q in O if q[0] == 'peran']; I.append('%d adegan peran di %d ruang' % (len(rg), len(set(rg))))
    for i in I: print(' ', i)
    for i, (x, z, fn) in enumerate(f.bd): print('   %6.2f sampai %6.2f  %s' % (x, z, fn.__name__))
    for m in M: print('  BAIKI:', m)
    if not M: shutil.copyfile(a.naskah, a.naskah+'.lulus')
    print('LULUS pemeriksaan hitungan. Sekarang lihat lembar.png dengan mata.' if not M else '%d hal perlu dibaiki.' % len(M)); return not M
def render(a, f, lebar, sampel, kerja, hanya=None, pilih=None):
    """Satu proses per bidikan, supaya ingatan Blender selalu bersih. hanya = {i: [bingkai]}. Kalau cuma beberapa bingkai, dua sampai tiga bidikan dikerjakan sekaligus."""
    from concurrent.futures import ThreadPoolExecutor
    pl = pilihan(f, a.pilih) if pilih is None else pilih; out = {}
    def satu(i):
        d = os.path.join(kerja, '%d-%d' % (lebar, sampel), f.nama(i)+'-'+f.sidik(i)); out[i] = d; x, z = f.bingkai(i); h = hanya[i] if hanya else list(range(z-x))
        if a.ulang and f.bd[i][2].__name__ in a.ulang.split(','): shutil.rmtree(d, True)
        if all(os.path.exists(os.path.join(d, '%04d.png' % q)) for q in h): return
        print(f.nama(i), flush=True); c = [sys.executable, os.path.abspath(__file__), '_satu', a.naskah, str(i), d, str(lebar), str(sampel), ','.join(map(str, h)) if hanya else '-']+(['--bahasa', a.bahasa] if a.bahasa else [])+(['--lagu', a.lagu, '--lagu-mulai', str(a.lagu_mulai or 0.)] if a.lagu else [])
        p = subprocess.Popen(c, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); ekor = []
        for b in p.stdout:
            ekor = (ekor+[b])[-25:]
            if b.startswith('  ') and not hanya: print(b.rstrip(), flush=True)
        if p.wait(): raise RuntimeError(''.join(ekor)+'\nBidikan %s gagal.' % f.nama(i))
    try:
        with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2)-1)) if hanya else 1) as E: list(E.map(satu, pl))
    except RuntimeError as e: sys.exit(str(e))
    return out
def _satu(a):
    from mesin import bangun; f = muat(a); i, d, w, s, h = a.lain; bangun.jalankan(f, int(i), d, int(w), int(s), None if h == '-' else [int(q) for q in h.split(',')])
def _jadi(f, i, b, D, w, h):
    """Satu gambar mentah sesudah diberi warna akhir, sama seperti di video."""
    from PIL import Image; from mesin.pasca import olah, gaya_film, kuat_sinar; import glob; t = (f.bingkai(i)[0]+b)/f.fps; return Image.fromarray(olah(os.path.join(D[i], '%04d.png' % b), w, h, t, f.cahaya(t), terang=f.terang(t), rupa=gaya_film(f), sinar=kuat_sinar(sorted(q for q in glob.glob(os.path.join(D[i], '[0-9]*.png')) if 'sementara' not in q))))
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
    from mesin import pandu, pasca; N = pandu.nilai_gambar([(f.nama(i), [G_[i, b] for b in H[i]], [pasca.kotak(os.path.join(D[i], '%04d.png' % b)) for b in H[i]]) for i in P]); m = 0; MS = {}; print('\nDinilai dengan angka (gelap, silau, rinci, gerak, tokoh 0 sampai 1):')
    for i, (n, q, M) in zip(P, N): MS.update({i: M} if M else {}); print('  %-20s %-20s gelap %.2f silau %.2f rinci %.3f gerak %.3f tokoh %s' % (n, q['warna'], q['gelap'], q['silau'], q['rinci'], q['gerak'], q['tokoh'])); [print('      BAIKI: '+z) for z in M]; m += len(M)
    print('LULUS penilaian angka.' if not m else '%d hal perlu dibaiki.' % m)
    if not a.pilih:
        if f.putaran and not a.keluar: m += _putar(a, f, D, H)
        if f.lagu and f.permainan:
            f.suara(os.path.join(k, 'suara.wav')); q = [x[2] for x in getattr(f, 'dengaran', []) if x[1] != 'mundur']
            if q: print('Bunyi bidak: %d pendaratan, yang paling pelan %.1f dB di atas lagunya.' % (len(q), min(q)))
        if not MS: pandu.catat(a.naskah, k, 'lihat'); pandu.catat(a.naskah, k, 'mutu', 100); pandu.catat(a.naskah, k, 'sisa', 'ujung videonya belum menyambung mulus' if m else '')
        print('Berikutnya: python buat.py lanjut '+a.naskah)
    return MS
def _putar(a, f, D, H):
    """Membandingkan gambar terakhir dengan gambar pertama. 0 kalau menyambung."""
    from PIL import Image; import numpy as np; n = len(f.bd)-1; w = a.lebar or 252; z = f.bingkai(n)[1]-f.bingkai(n)[0]-1; k = folder(a.naskah); E = render(a, f, w, a.sampel or 4, k, {0: [0], n: [z]}, [0, n]); A = [np.asarray(Image.open(os.path.join(E[i], '%04d.png' % b)).convert('RGB').resize((90, 160)), 'f4')/255 for i, b in ((0, 0), (n, z))]; d = float(np.abs(A[0]-A[1])[44:].mean()); gl = A[0].mean() < .03; print('BAIKI: gambar pertama hitam, ganti tempat= di adegan pertama dan terakhir') if gl else print('Putaran: gambar terakhir dan pertama beda %.3f. %s' % (d, 'Menyambung.' if d < .10 else 'BAIKI: belum menyambung, samakan tempat dan cahaya adegan pertama dan terakhir')); return int(d >= .10 or gl)
def video(a, coba=False):
    from mesin.pasca import rakit; f = muat(a); k = folder(a.naskah); w, s = (216, 3) if coba else MUTU[a.mutu]; w, s = a.lebar or w, a.sampel or s
    from mesin import pandu
    if not coba and not a.paksa:
        if not cek(a, f): sys.exit('Baiki dulu, atau tambah --paksa kalau memang disengaja.')
        if not a.pilih and not pandu.sudah(a.naskah, k, 'lihat'): sys.exit('Gambarnya belum lulus penilaian mutu, jadi belum dirender penuh. Jalankan: python buat.py otomatis '+a.naskah)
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
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('perintah'); P.add_argument('naskah', nargs='?', default='naskah.py'); P.add_argument('lain', nargs='*'); [P.add_argument('--'+q) for q in ('pgn', 'fen', 'judul', 'kecil', 'besar')]; P.add_argument('--benih', type=int); P.add_argument('--dari', type=float); P.add_argument('--sampai', type=float); P.add_argument('--kolom', type=int, default=6); P.add_argument('--lebar', type=int); P.add_argument('--sampel', type=int); P.add_argument('--mutu', default='sedang', choices=list(MUTU)); P.add_argument('--mesin'); P.add_argument('--mulai', type=int, default=0); P.add_argument('--laju', type=int, default=12000, help='kbit per detik video jadi'); P.add_argument('--keluar'); P.add_argument('--bahasa'); P.add_argument('--lagu'); P.add_argument('--lagu-mulai', type=float); P.add_argument('--pilih'); P.add_argument('--ulang'); P.add_argument('--paksa', action='store_true'); P.add_argument('--acak', action='store_true', help='tanpa ide sendiri, untuk uji'); P.add_argument('--lama', type=float); P.add_argument('--partai'); P.add_argument('--pas', action='store_true', help='pakai lagu apa adanya'); P.add_argument('--sa', action='store_true'); P.add_argument('--nc', action='store_true'); P.add_argument('--api', help=argparse.SUPPRESS); a = P.parse_args()
    from mesin import bantu
    c = dict(siap=siap, otomatis=otomatis, panjang=lambda a: (setattr(a, 'lama', a.lama or 60.), panjang(a), print('Lanjut: python buat.py ide judul.py --lagu "%s"' % (a.keluar or os.path.splitext(a.naskah)[0]+'-panjang.mp3'))), baiki=baiki, partai=lambda a: __import__('mesin.pandu', fromlist=['x']).partai_(), catur=catur_, nilai=bantu.nilai, ide=ide_, pilihan=pilihan_, beda=beda_, dengar=dengar, bagian=bagian, rancang=rancang, adegan=adegan_, potong=potong, cari=cari, ambil=ambil, saring=saring, cek=cek, lanjut=lanjut, kata=kata, rapor=rapor, ubah=ubah, pulih=pulih, mata=lambda a: __import__('mesin.pandu', fromlist=['x']).mata(([] if a.naskah == 'naskah.py' else [a.naskah])+a.lain), lembar=lembar, gambar=gambar, coba=lambda a: video(a, True), video=video, status=status, tata=tata, _tata=_tata, _satu=_satu).get(a.perintah)
    if c is None:
        import difflib; q = difflib.get_close_matches(a.perintah, 'siap otomatis ide pilihan beda baiki partai panjang mata bagian rancang kata ubah pulih rapor cek tata lembar coba video status adegan catur dengar potong cari ambil saring gambar lanjut nilai'.split(), 1, .6)
        sys.exit('Perintah %r tidak ada.%s Tidak tahu harus apa? python buat.py lanjut' % (a.perintah, ' Maksudmu %r?' % q[0] if q else ''))
    if a.perintah not in ('partai', 'panjang', 'ide', 'pilihan', 'beda', 'rancang', 'lanjut', 'kata', 'rapor', 'mata', 'catur', 'nilai', 'dengar', 'bagian', 'potong', 'cari', 'ambil', 'saring'): perlu()
    c(a)
