#!/usr/bin/env python3
"""Perintah utama skill chess-edit 2, mesin Blender.
  python buat.py siap                       periksa pemasangan dan kecepatan render
  python buat.py catur "PGN atau FEN" ["langkah"]   periksa kebenaran posisi dan langkah
  python buat.py nilai "PGN" --mesin stockfish      mutu tiap langkah, kalau Stockfish terpasang
  python buat.py ide ["tema"]               kartu ide acak supaya video tidak meniru contoh
  python buat.py rancang judul.py --lagu l.mp3 --pgn "1. e4 ..." --asal d7   NASKAH LENGKAP otomatis, tinggal poles katanya
                                            pilihan: --kunci "Bxf2+" --ciri syal|jubah|lentera|panji|mahkota --warna "#d3141a" --judul --lawan q --benih 3 --fen
  python buat.py adegan                     daftar adegan siap pakai dan kegunaannya
  python buat.py baru naskah.py             kerangka naskah kosong
  python buat.py bagian  lagu-utuh.mp3      3 potongan terbaik dari lagu utuh, siap dengar dan siap pakai (--lama 30)
  python buat.py potong  lagu-utuh.mp3 1:12.5   potong sendiri mulai menit itu, dirapikan ke ketukan (--lama 30)
  python buat.py cari    "dark orchestral"  cari lagu berlisensi bebas (--sa, --nc menambah pilihan bersyarat)
  python buat.py ambil   2                  unduh nomor 2 dari hasil cari, lengkap dengan kreditnya (boleh beberapa nomor)
  python buat.py saring  acuan.mp3 folder   urutkan lagu di folder menurut kemiripan rasa dengan lagu acuan, 3 teratas dipotong
  python buat.py dengar  lagu.mp3           peta ketukan
  python buat.py cek     naskah.py          periksa naskah, partai, dan jatuhnya potongan di ketukan
  python buat.py tata    naskah.py          tanpa render: kata terpotong atau tertutup, tokoh hilang, kamera diam
  python buat.py gambar  naskah.py 4.5 12   gambar di detik tertentu (--lebar 360 cepat, 1080 halus)
  python buat.py lembar  naskah.py          kerja/<nama>/lembar.png, tiga gambar tiap bidikan
  python buat.py coba    naskah.py          pratinjau kecil bergerak dengan suara
  python buat.py video   naskah.py          video jadi 1080x1920, bisa dilanjutkan kalau terputus
  python buat.py status  naskah.py          kemajuan video
Pilihan: --bahasa en|id, --lagu berkas, --pilih nama,nama (hanya bidikan itu), --ulang nama,nama (buang gambar lama)"""
import sys, os, json, time, glob, shutil, subprocess, argparse, importlib.util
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
    print('Perkiraan video 30 detik: cepat %.1f jam, sedang %.1f jam, tinggi %.1f jam' % tuple(q*(w/270)**2*s/6*720/3600*1.5 for w, s in MUTU.values())); print('SIAP')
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
    from mesin import lagu, suara; x = suara.baca(a.naskah); n = len(x)/suara.SR
    if n < 40: sys.exit('Lagunya cuma %.0f detik, jadi sudah berupa potongan. Pakai langsung, atau beri lagu utuh.' % n)
    print('Lagu utuh %s, mencari potongan sekitar %.0f detik' % (lagu.mnt(n), a.lama)); H, p, kr = lagu.pilih(x, a.lama, min(15., a.lama), max(35., a.lama)); b = os.path.splitext(os.path.basename(a.naskah))[0]; d = a.keluar or os.path.join(os.path.dirname(os.path.abspath(a.naskah)), b+'-bagian'); os.makedirs(d, exist_ok=True)
    for h in H:
        o = os.path.join(d, 'bagian-%d.mp3' % h['nomor']); q = lagu.potong(a.naskah, h['mulai'], h['selesai'], o, ptl=p); h['berkas'] = os.path.basename(o); print('\n%d. Menit %s sampai %s' % (h['nomor'], lagu.mnt(h['mulai']), lagu.mnt(h['selesai']))); [print('   '+r) for r in h['alasan']]; _hasil(o, q)
    lagu.gambar(kr, p['ketukan'], H, n, os.path.join(d, 'letak.png')); json.dump(dict(lagu=os.path.basename(a.naskah), lama=n, tempo=p['bpm'], bagian=H), open(os.path.join(d, 'bagian.json'), 'w'), indent=1); print('\nPilihan ini hasil ukuran, bukan pendengaran. Kirim ketiganya, biar pengguna yang memilih.')
def potong(a):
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
def rancang(a):
    from mesin import suara, rancang as R
    if a.naskah == 'naskah.py' and not a.pgn or not (a.lagu and a.pgn and a.asal): sys.exit('Butuh lagu, partai, dan petak awal tokohnya:\n  python buat.py rancang judul.py --lagu lagu.mp3 --pgn "1. e4 e5 ..." --asal e2')
    if os.path.exists(a.naskah) and not a.paksa: sys.exit('%s sudah ada. Pakai nama lain, atau --paksa untuk menimpanya.' % a.naskah)
    if not os.path.exists(a.lagu): sys.exit('Lagu tidak ditemukan: '+a.lagu)
    n = os.path.splitext(a.lagu)[0]+'.peta.json'
    if not os.path.exists(n): json.dump(suara.dengar(suara.baca(a.lagu)), open(n, 'w'))
    p = json.load(open(n)); bh = a.bahasa or 'en'; g = open(a.pgn, encoding='utf-8').read() if a.pgn.lower().endswith('.pgn') else a.pgn
    try: L, T = R.langkah_dari(g, a.fen); r = R.rancang(p, L, a.asal, None, T, a.kunci, a.fen, a.ciri, a.warna, a.benih or 0, bh, a.lawan)
    except ValueError as e: sys.exit('Belum bisa dirancang. '+str(e))
    lg = os.path.relpath(os.path.abspath(a.lagu), os.path.dirname(os.path.abspath(a.naskah))).replace(os.sep, '/'); open(a.naskah, 'w', encoding='utf-8').write(R.tulis(r, a.judul or os.path.splitext(os.path.basename(a.naskah))[0].replace('-', ' ').replace('_', ' '), lg, p['bpm'], bh)); print('Jadi: %s, %d adegan, puncak di detik %s' % (a.naskah, len(r['adegan']), r['puncak'])); a.lagu = a.bahasa = None; cek(a); print('Berikutnya: ganti kata kata bawaannya dengan ceritamu, lalu python buat.py lembar '+a.naskah)
def adegan_(a):
    from mesin import adegan as D; import inspect
    for n, q in D.DAFTAR.items(): print('%-13s %s%s' % (n, q.__doc__, '  Pilihan khusus: '+', '.join(q.khusus) if q.khusus else ''))
    print('\nPilihan semua adegan: kecil, besar, pukul, masuk (kiri kanan atas bawah), balik, kuat')
def cek(a, f=None):
    f = f or muat(a); M, I = f.periksa(peta(f))
    for g in f.pt: print(g.laporan())
    from mesin.bantu import mirip; c = mirip(a.naskah)
    if c: M.append('Naskah ini menyalin %s. Tulis dunia, kata, dan urutan sendiri.' % c)
    KT = [' / '.join(str(dict(q[2].resep[1]).get(n)) for n in ('kecil', 'besar') if dict(q[2].resep[1]).get(n)) for q in f.bd if getattr(q[2], 'resep', None)]; KT = [q for q in KT if q]; n = sum(len(q.replace(' / ', ' ').split()) for q in KT)
    if KT: I.append('%d kata di layar. Dibaca berurutan: %s' % (n, ' | '.join(KT)))
    if n > 34: M.append('%d kata di layar terlalu banyak. Paling banyak sekitar 30' % n)
    for i in I: print(' ', i)
    for i, (x, z, fn) in enumerate(f.bd): print('   %6.2f sampai %6.2f  %s' % (x, z, fn.__name__))
    for m in M: print('  BAIKI:', m)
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
def gambar(a):
    from PIL import Image; from mesin.pasca import olah; f = muat(a); w = a.lebar or 540; k = folder(a.naskah); H = {}
    for t in map(float, a.lain):
        i = max(j for j in range(len(f.bd)) if f.bd[j][0] <= t+1e-6); H.setdefault(i, []).append(min(f.bingkai(i)[1]-f.bingkai(i)[0]-1, max(0, round(t*f.fps)-f.bingkai(i)[0])))
    D = render(a, f, w, a.sampel or 8, k, H, sorted(H))
    for i, L in H.items():
        for q in L: t = (f.bingkai(i)[0]+q)/f.fps; p = os.path.join(k, 'gambar-%05.2f.png' % t); Image.fromarray(olah(os.path.join(D[i], '%04d.png' % q), w, int(w*f.rasio[1]/f.rasio[0]/2)*2, t, f.cahaya(t), terang=f.terang(t))).save(p); print(p)
def lembar(a):
    from PIL import Image, ImageDraw; f = muat(a); w = a.lebar or 252; k = folder(a.naskah); P = pilihan(f, a.pilih); H = {}
    for i in P: n = f.bingkai(i)[1]-f.bingkai(i)[0]; H[i] = sorted({int(n*.12), n//2, int(n*.88)})
    D = render(a, f, w, a.sampel or 4, k, H, P); h = int(w*f.rasio[1]/f.rasio[0]/2)*2; q = [(i, b) for i in P for b in H[i]]; kl = a.kolom; im = Image.new('RGB', (kl*w, -(-len(q)//kl)*h)); dr = ImageDraw.Draw(im)
    for j, (i, b) in enumerate(q): x, y = j % kl*w, j//kl*h; im.paste(Image.open(os.path.join(D[i], '%04d.png' % b)).convert('RGB').resize((w, h)), (x, y)); dr.rectangle([x, y, x+110, y+13], fill=(0, 0, 0)); dr.text((x+3, y+1), '%.2f %s' % ((f.bingkai(i)[0]+b)/f.fps, f.bd[i][2].__name__), fill=(255, 230, 0))
    p = os.path.join(k, a.keluar or 'lembar.png'); im.save(p); print(p)
def video(a, coba=False):
    from mesin.pasca import rakit; f = muat(a); k = folder(a.naskah); w, s = (216, 3) if coba else MUTU[a.mutu]; w, s = a.lebar or w, a.sampel or s
    if not coba and not a.paksa and not cek(a, f): sys.exit('Baiki dulu, atau tambah --paksa kalau memang disengaja.')
    D = render(a, f, w, s, k)
    if a.pilih: print('Bidikan pilihan selesai. Jalankan lagi tanpa --pilih untuk menggabungkan.'); return
    L = [os.path.join(D[i], '%04d.png' % q) for i in range(len(f.bd)) for q in range(f.bingkai(i)[1]-f.bingkai(i)[0])]; wav = f.suara(os.path.join(k, 'suara.wav')); o = a.keluar or os.path.join(k, 'coba.mp4' if coba else 'video.mp4'); print('Menggabungkan %d gambar' % len(L), flush=True); rakit(f, L, o, 360 if coba else 1080, wav, laju=a.laju); print('JADI:', o, '%.1f MB' % (os.path.getsize(o)/1e6))
def tata(a):
    """Semua bidikan dibangun tanpa render, dua sampai tiga sekaligus."""
    from concurrent.futures import ThreadPoolExecutor
    f = muat(a); P = pilihan(f, a.pilih); n = 0
    def satu(i): c = [sys.executable, os.path.abspath(__file__), '_tata', a.naskah, str(i)]+(['--bahasa', a.bahasa] if a.bahasa else []); return i, subprocess.run(c, capture_output=True, text=True, encoding='utf-8', errors='replace')
    with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2)-1))) as E:
        for i, r in E.map(satu, P):
            if r.returncode: print('  GALAT di %s:\n%s' % (f.nama(i), r.stdout[-300:]+r.stderr[-1200:])); n += 1; continue
            L = [q[7:] for q in r.stdout.splitlines() if q.startswith('TATA:: ')]; n += len(L); print('  %-20s %s' % (f.nama(i), 'baik' if not L else ''), flush=True); [print('      BAIKI: detik '+q) for q in L]
    print('LULUS tata letak.' if not n else '%d hal perlu dibaiki.' % n); return not n
def _tata(a):
    from mesin import tata as T; f = muat(a); [print('TATA:: '+q) for q in T.periksa(f, int(a.lain[0]))]
def status(a):
    f = muat(a); w, s = MUTU[a.mutu]; w, s = a.lebar or w, a.sampel or s; k = os.path.join(folder(a.naskah), '%d-%d' % (w, s)); J = T = 0
    for i in range(len(f.bd)): x, z = f.bingkai(i); n = len(glob.glob(os.path.join(k, f.nama(i)+'-'+f.sidik(i), '????.png'))); J += n; T += z-x; print('  %-24s %3d dari %3d' % (f.nama(i), n, z-x))
    print('%d dari %d gambar selesai' % (J, T))
if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('perintah'); P.add_argument('naskah', nargs='?', default='naskah.py'); P.add_argument('lain', nargs='*'); [P.add_argument('--'+q) for q in ('pgn', 'asal', 'kunci', 'fen', 'ciri', 'warna', 'judul', 'lawan')]; P.add_argument('--benih', type=int); P.add_argument('--dari', type=float); P.add_argument('--sampai', type=float); P.add_argument('--kolom', type=int, default=6); P.add_argument('--lebar', type=int); P.add_argument('--sampel', type=int); P.add_argument('--mutu', default='sedang', choices=list(MUTU)); P.add_argument('--mesin'); P.add_argument('--mulai', type=int, default=0); P.add_argument('--laju', type=int, default=12000, help='kbit per detik video jadi'); P.add_argument('--keluar'); P.add_argument('--bahasa'); P.add_argument('--lagu'); P.add_argument('--lagu-mulai', type=float); P.add_argument('--pilih'); P.add_argument('--ulang'); P.add_argument('--paksa', action='store_true'); P.add_argument('--lama', type=float, default=30.); P.add_argument('--sa', action='store_true'); P.add_argument('--nc', action='store_true'); P.add_argument('--api', help=argparse.SUPPRESS); a = P.parse_args()
    from mesin import bantu
    c = dict(siap=siap, catur=catur_, nilai=bantu.nilai, ide=bantu.ide, baru=bantu.baru, dengar=dengar, bagian=bagian, rancang=rancang, adegan=adegan_, potong=potong, cari=cari, ambil=ambil, saring=saring, cek=cek, lembar=lembar, gambar=gambar, coba=lambda a: video(a, True), video=video, status=status, tata=tata, _tata=_tata, _satu=_satu).get(a.perintah)
    if c is None: sys.exit(__doc__)
    if a.perintah not in ('ide', 'baru', 'rancang', 'adegan', 'catur', 'nilai', 'dengar', 'bagian', 'potong', 'cari', 'ambil', 'saring'): perlu()
    c(a)
