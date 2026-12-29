#!/usr/bin/env python3
"""Perintah utama skill chess-edit.
  python buat.py siap                       periksa pemasangan dan kecepatan
  python buat.py catur "PGN atau FEN" ["langkah"]   periksa kebenaran posisi dan langkah
  python buat.py nilai "PGN" --mesin stockfish      mutu tiap langkah, kalau Stockfish terpasang
  python buat.py ide ["tema"]               kartu ide acak supaya video tidak meniru contoh
  python buat.py baru naskah.py             kerangka naskah kosong
  python buat.py dengar lagu.mp3            peta ketukan
  python buat.py cek     naskah.py          periksa naskah tanpa menggambar
  python buat.py lembar  naskah.py          kerja/<nama>/lembar.png, satu gambar tiap setengah detik
  python buat.py gambar  naskah.py 4.5      satu gambar mutu penuh
  python buat.py coba    naskah.py          pratinjau bergerak dengan suara
  python buat.py video   naskah.py          video jadi 1080x1920, bisa dilanjutkan kalau terputus
  python buat.py status  naskah.py          kemajuan video"""
import sys, os, json, time, hashlib, subprocess, argparse, importlib.util
DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, DIR)
for q in (sys.stdout, sys.stderr):
    try: q.reconfigure(encoding='utf-8', errors='replace')   # konsol Windows
    except Exception: pass

def perlu():
    k = []
    for m, p in (('numpy', 'numpy'), ('scipy', 'scipy'), ('PIL', 'pillow'), ('skimage', 'scikit-image'), ('moderngl', 'moderngl'), ('chess', 'chess'), ('mapbox_earcut', 'mapbox_earcut'), ('imageio_ffmpeg', 'imageio-ffmpeg')):
        if importlib.util.find_spec(m) is None: k.append(p)
    if k: sys.exit('Paket belum lengkap. Jalankan:\n  python -m pip install '+' '.join(k))
def muat(p):
    if not os.path.isfile(p): sys.exit('Naskah tidak ditemukan: '+p)
    s = importlib.util.spec_from_file_location('naskah', p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    if not hasattr(m, 'film'): sys.exit('Naskah harus punya variabel film = Film(...)')
    return m.film
def folder(p): d = os.path.join(os.path.dirname(os.path.abspath(p)), 'kerja', os.path.splitext(os.path.basename(p))[0]); os.makedirs(d, exist_ok=True); return d
def ukuran(f, lebar): a, b = f.rasio; return lebar, int(round(lebar*b/a/2)*2)
def siapkan(f, m):
    for fn in f.siapkan: fn(m)

def siap(a):
    from mesin import Mesin, suara; import mesin as X, numpy as np
    print('Python', sys.version.split()[0]); print('ffmpeg:', suara.ffmpeg()); m = Mesin(1080, 1920, 1); print('Penggambar:', m.info)
    def f(s):
        s.lampu((-3, 6, 4), '#ffe2c0', 90, .4, arah=(0, 0, 0), bayang=True); s.panel((1, 1, 1), '#ffffff', 1.); X.lantai_catur(s); s.gambar(X.bidak3d('q'), None, X.bahan(**X.GADING)); s.gambar(X.bidak3d('n'), X.geser(1, 0, -1), X.bahan(**X.EBONI)); s.kamera((0, 2, 5), (0, .8, 0), 35)
    m.gambar(f, 0, 1); t = time.time(); m.gambar(f, 0, 4); d = (time.time()-t)/4; print('Satu sub gambar 1080x1920: %.2f detik. Perkiraan video 25 detik mutu sedang: %.0f menit.' % (d, d*2.2*8*750/60)); print('SIAP')
def catur_(a):
    from mesin import Partai
    try: g = Partai(fen=a.naskah, langkah=a.lain[0] if a.lain else '') if '/' in a.naskah else Partai(pgn=a.naskah, mulai=a.mulai)
    except ValueError as e: sys.exit('TIDAK SAH. '+str(e))
    print(g.laporan())
def dengar(a):
    from mesin import suara; x = suara.baca(a.naskah, a.dari or 0, (a.sampai-(a.dari or 0)) if a.sampai else None); p = suara.dengar(x); n = os.path.splitext(a.naskah)[0]+'.peta.json'; json.dump(p, open(n, 'w')); print('Lama %.1f dtk, tempo %.1f, ledakan sekitar detik %s' % (p['lama'], p['bpm'], p['ledakan'])); print('Ketukan :', p['ketukan']); print('Hentakan:', p['hentakan']); b = '▁▂▃▄▅▆▇█'; print('Energi  :', ''.join(b[min(7, int(q*8))] for q in p['energi'][::5]), '(satu balok = setengah detik)'); print('Tersimpan:', n)
def cek(a, f=None):
    f = f or muat(a.naskah); M, I = f.periksa(*ukuran(f, 1080))
    for q in f.partai: print(q.g.laporan())
    from mesin.bantu import mirip; c = mirip(a.naskah)
    if c: M.append('Naskah ini menyalin %s. Tulis adegan, kata, dan urutan sendiri.' % c)
    for i in I: print(' ', i)
    for m in M: print('  BAIKI:', m)
    print('LULUS pemeriksaan hitungan. Sekarang lihat lembar.png dengan mata.' if not M else '%d hal perlu dibaiki.' % len(M)); return not M
def lembar(a):
    from mesin import Mesin; from PIL import Image, ImageDraw; import numpy as np
    f = muat(a.naskah); d = folder(a.naskah); w, h = ukuran(f, a.lebar or 270); m = Mesin(w, h, 4, 768, fps=f.fps); siapkan(f, m); dt = a.jarak; A, Z = a.dari or 0, a.sampai or f.lama; T = np.arange(A, Z-1e-6, dt); k = a.kolom; r = (len(T)+k-1)//k; im = Image.new('RGB', (k*w, r*h)); dr = ImageDraw.Draw(im); t0 = time.time()
    for i, t in enumerate(T): im.paste(Image.fromarray(m.gambar(f.isi, float(t), f.sub(t, 4))), (i % k*w, i//k*h)); dr.rectangle([i % k*w, i//k*h, i % k*w+44, i//k*h+13], fill=(0, 0, 0)); dr.text((i % k*w+3, i//k*h+1), '%.2f' % t, fill=(255, 230, 0))
    p = os.path.join(d, a.keluar or 'lembar.png'); im.save(p); print('%s  (%d gambar, %.0f detik)' % (p, len(T), time.time()-t0))
def gambar(a):
    from mesin import Mesin; from PIL import Image
    f = muat(a.naskah); d = folder(a.naskah); m = Mesin(*ukuran(f, a.lebar or 1080), a.sampel or 16, 2048, fps=f.fps); siapkan(f, m)
    for t in map(float, a.lain): p = os.path.join(d, 'gambar-%.2f.png' % t); Image.fromarray(m.gambar(f.isi, t, f.sub(t, m.n))).save(p); print(p)
def video(a, coba=False):
    from mesin import Mesin, suara; import numpy as np
    f = muat(a.naskah); d = folder(a.naskah); mutu = dict(cepat=(720, 6, 1024), sedang=(1080, 8, 1536), tinggi=(1080, 16, 2048))[a.mutu]; lb, n, by = (360, 3, 768) if coba else mutu; lb = a.lebar or lb; n = a.sampel or n; w, h = ukuran(f, lb); fps = f.fps
    if not coba and not a.paksa and not cek(a, f): sys.exit('Baiki dulu, atau tambah --paksa kalau memang disengaja.')
    tanda = hashlib.sha1(open(a.naskah, 'rb').read()+b''.join(open(os.path.join(DIR, 'mesin', q), 'rb').read() for q in sorted(os.listdir(os.path.join(DIR, 'mesin'))) if q.endswith('.py') and q not in ('bantu.py', 'suara.py'))+repr((w, h, n)).encode()).hexdigest()[:10]
    b = os.path.join(d, ('coba-' if coba else 'video-')+tanda); os.makedirs(b, exist_ok=True); N = int(round(f.lama*fps)); K = [(i, min(N, i+fps)) for i in range(0, N, fps)]; ff = suara.ffmpeg(); m = None; t0 = time.time(); jd = 0
    bagian = lambda i: os.path.join(b, '%05d.mp4' % i); sisa = [k for k in K if not os.path.exists(bagian(k[0]))]
    if a.bagi: x, y = map(int, a.bagi.split('/')); sisa = [k for j, k in enumerate(sisa) if j % y == x-1]
    for i0, i1 in sisa:
        if m is None: m = Mesin(w, h, n, by, fps=fps); siapkan(f, m); print('Penggambar:', m.info, '%dx%d, %d sub gambar' % (w, h, n), flush=True)
        tmp = bagian(i0)+'.part.mp4'; p = subprocess.Popen([ff, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '24' if coba else '15', '-pix_fmt', 'yuv420p', '-g', str(fps), '-bf', '0', tmp], stdin=subprocess.PIPE)
        for i in range(i0, i1): p.stdin.write(m.gambar(f.isi, i/fps, f.sub(i/fps, n)).tobytes())
        p.stdin.close()
        if p.wait(): sys.exit('ffmpeg gagal')
        os.replace(tmp, bagian(i0)); jd += i1-i0; l = (time.time()-t0)/jd; tt = sum(y-x for x, y in sisa)-jd; print('detik %d dari %d selesai, %.1f detik per gambar, sisa kira-kira %.0f menit' % (i1//fps, N//fps, l, l*tt/60), flush=True)
    if any(not os.path.exists(bagian(i)) for i, _ in K): print('Bagian lain belum selesai, jalankan lagi tanpa --bagi untuk menggabungkan.'); return
    open(os.path.join(b, 'daftar.txt'), 'w').write(''.join("file '%05d.mp4'\n" % i for i, _ in K)); wv = f.suara(os.path.join(b, 'suara.wav')); o = a.keluar or os.path.join(d, 'coba.mp4' if coba else 'video.mp4')
    subprocess.run([ff, '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(b, 'daftar.txt'), '-i', wv, *(['-c:v', 'copy'] if coba else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '%dk' % a.laju, '-bufsize', '%dk' % (a.laju*2), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709']), '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', o], check=True); print('JADI:', o, '%.1f MB' % (os.path.getsize(o)/1e6))
def status(a):
    import glob; f = muat(a.naskah); d = folder(a.naskah)
    for b in sorted(glob.glob(os.path.join(d, 'video-*')), key=os.path.getmtime)[-1:]: n = len(glob.glob(os.path.join(b, '?????.mp4'))); print('%d dari %d detik selesai' % (n, -(-int(f.lama*f.fps)//f.fps)))
if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('perintah'); P.add_argument('naskah', nargs='?', default='naskah.py'); P.add_argument('lain', nargs='*'); P.add_argument('--dari', type=float); P.add_argument('--sampai', type=float); P.add_argument('--jarak', type=float, default=.5); P.add_argument('--kolom', type=int, default=8); P.add_argument('--lebar', type=int); P.add_argument('--sampel', type=int); P.add_argument('--mutu', default='sedang', choices=['cepat', 'sedang', 'tinggi']); P.add_argument('--mesin'); P.add_argument('--mulai', type=int, default=0); P.add_argument('--laju', type=int, default=8000, help='kbit per detik video jadi'); P.add_argument('--bagi'); P.add_argument('--keluar'); P.add_argument('--paksa', action='store_true'); a = P.parse_args(); perlu()
    from mesin import bantu
    c = dict(siap=siap, catur=catur_, nilai=bantu.nilai, ide=bantu.ide, baru=bantu.baru, dengar=dengar, cek=cek, lembar=lembar, gambar=gambar, coba=lambda a: video(a, True), video=video, status=status).get(a.perintah)
    if c is None: sys.exit(__doc__)
    c(a)
