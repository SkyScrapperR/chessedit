"""Robot tanpa akal: hanya menjalankan perintah yang dicetak "lanjut". Kalau robot ini sampai ke pratinjau, model apa pun bisa.
python uji/uji_pandu.py lagu.mp3 [--sampai lembar|coba]   Butuh Blender, sekitar 15 menit. Robotnya mengisi lembar ide dari bahan acak apa adanya."""
import os, re, subprocess, sys, shlex, tempfile, shutil, json, random
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'); lagu = os.path.abspath(sys.argv[1]); henti = sys.argv[-1] if '--sampai' in sys.argv else 'coba'
d = tempfile.mkdtemp(); S = os.path.join(d, 'skill'); shutil.copytree(A, S, ignore=shutil.ignore_patterns('kerja', 'kerja-uji', '__pycache__', '*.mp4')); shutil.copy(lagu, os.path.join(d, 'l.mp3'))
rd = random.Random(); n = None; langkah = 0
def karang(p):
    """Ide paling sederhana yang mungkin: bahan acak dari lembarnya dimasukkan ke satu kerangka kalimat, tanpa memahami apa pun."""
    K = json.load(open(p[:-3]+'.ide.json', encoding='utf-8')); b, u, g, t, bd = K['benda'], K['susun'], K['gerak'], K['tempat'], K['badan']; h = lambda: '#%02x%02x%02x' % tuple(rd.randrange(90, 250) for _ in 'rgb'); W = [q.upper() for q in rd.sample('spoon drawer ticket kettle window pocket ladder button carpet mirror basket hammer pillow candle bucket sweater teacup doorbell umbrella notebook shoelace receipt suitcase toaster raincoat mailbox'.split(), 26)]; n = rd.choice('MOLI PIPO TUTU RAGO NEMI DODO'.split()); w = W.pop
    I = {'lagu': 'rasanya seperti menunggu, lalu di hentakan terbesar pintunya terbuka dan semua jatuh', 'calon 1': '%s kecil mau pulang ke %s, tapi %s menutup jalannya, sampai ternyata yang ia cari sudah pindah' % (bd[0], b[0], b[1]), 'calon 2': 'seorang tukang pos mau mengantar hujan ke gurun, tapi amplopnya bocor, sampai bunga tumbuh di sepanjang jalan', 'calon 3': 'jam tua mau berhenti sebentar, tapi seluruh kota menunggu dentangnya, sampai seekor tikus menggantikannya', 'pilih': '1 karena paling dekat dengan bahan acaknya, dua yang lain tidak punya benda dari papan', 'tokoh': '%s %s mata=2 kaki=2' % (bd[0], K['warna']), 'nama': n, 'musuh': '%s #3a2030 mata=1 kaki=4' % bd[1], 'kenal': 'this is / '+n, 'mau': 'all he wants is / THE '+w(), 'halang': 'every red one / HIDES A '+w()[:6], 'tegang': 'someone moved / THE '+w(), 'puncak': 'behind the door / A '+w(), 'tebak': 'now you pick / A '+w(), 'salah': 'not under the / '+w(), 'balik 1': 'it was never / HIS '+w(), 'balik 2': 'they share one / '+w(), 'tanya': 'where is your / %s?' % w(), 'sambung': 'and the next day'}
    for i in range(4): I['dunia %d' % (i+1)] = '%s | %s %s | %s %s %s' % (t[i], h(), h(), b[i % 2] if i < 3 else b[2], u[i], g[i % 4])
    q = open(p[:-3]+'.ide.txt', encoding='utf-8').read().split('\n')
    for i, x in enumerate(q):
        k = x.split(':')[0]
        if k in I: q[i] = k+': '+I[k]
        elif k.startswith('langkah ') and x[0] != '#': q[i] = k+': he steps over / A '+w() if len(W) > 9 else x
    open(p[:-3]+'.ide.txt', 'w', encoding='utf-8').write('\n'.join(q))
def jalan(p):
    global langkah; langkah += 1; print('%2d $ %s' % (langkah, p), flush=True); c = shlex.split(p); c[0] = sys.executable; r = subprocess.run(c, cwd=S, env=dict(os.environ, CHESSEDIT_RIWAYAT=os.path.join(d, 'riwayat.json')), capture_output=True, text=True, encoding='utf-8', errors='replace'); return r.stdout+r.stderr
for _ in range(60):
    k = jalan('python buat.py lanjut '+(n or '')); blok = k[k.rfind('>>>'):]; print('     '+blok.splitlines()[0][:110]); m = re.search(r'python buat\.py (?!lanjut).*', blok)
    if 'SELESAI' in blok or not m: break
    p = m[0].strip()
    if p.endswith('buat.py mata'): jalan(p); p = 'python buat.py mata tidak'
    if ' ide ' in p and '[' in p: n = 'robot.py'; p = p.replace('judul.py', n).replace('[berkas lagu]', '../l.mp3')
    elif ' ide ' in p: karang(os.path.join(S, n)); p = 'python buat.py ide %s periksa' % n
    if ' coba ' in p and henti == 'lembar' or ' video ' in p: print('ROBOT SAMPAI:', p); break
    k = jalan(p); [print('     '+q) for q in k.splitlines() if 'BAIKI' in q or 'Error' in q or 'Tidak jadi' in q]
    b = re.search(r'^\s+\d\d-(\w+?)(\d+)\b.*\n(?:.*BAIKI.*warna|.*BAIKI)', k, re.M)
    if ' lembar ' in p and 'hal perlu dibaiki' in k:   # satu satunya perbaikan yang ia tahu: ganti cahaya adegan dunia
        print('     robot tidak bisa memperbaiki sendiri, berhenti'); break
else: print('ROBOT TERSESAT'); sys.exit(1)
print(d)
