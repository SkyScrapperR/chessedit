"""Robot tanpa akal: hanya menjalankan perintah yang dicetak "lanjut". Kalau robot ini sampai ke pratinjau, model apa pun bisa.
python uji/uji_pandu.py lagu.mp3 [--sampai lembar|coba]   Butuh Blender, sekitar 15 menit. Robotnya mengisi lembar ide dari bahan acak apa adanya."""
import os, re, subprocess, sys, shlex, tempfile, shutil, json, random
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'); lagu = os.path.abspath(sys.argv[1]); henti = sys.argv[-1] if '--sampai' in sys.argv else 'coba'
d = tempfile.mkdtemp(); S = os.path.join(d, 'skill'); shutil.copytree(A, S, ignore=shutil.ignore_patterns('kerja', 'kerja-uji', '__pycache__', '*.mp4')); shutil.copy(lagu, os.path.join(d, 'l.mp3'))
rd = random.Random(); n = None; langkah = 0
def karang(p):
    """Ide paling bodoh yang mungkin: mengambil bahan acak dari lembarnya apa adanya, dan kata benda sembarang."""
    K = json.load(open(p[:-3]+'.ide.json', encoding='utf-8')); b, u, g, t = K['benda'], K['susun'], K['gerak'], K['tempat']; h = lambda: '#%02x%02x%02x' % tuple(rd.randrange(90, 250) for _ in 'rgb'); W = rd.sample('spoon drawer ticket kettle window pocket ladder button carpet mirror basket hammer pillow candle bucket sweater teacup doorbell umbrella notebook shoelace receipt suitcase toaster raincoat mailbox'.split(), 26)
    k = lambda: '%s and / %s' % (W.pop(), W.pop().upper()); L = ['cerita: a %s waits for the person who dropped it and learns they never looked back' % b[0].replace('_', ' ')]+['dunia %d: %s | %s %s | %s %s %s' % (i+1, t[i], h(), h(), b[i], u[i], g[i % 4]) for i in range(5)]+['buka: '+k()]+['naik %d: %s' % (i+1, k()) for i in range(4)]+['tegang: '+k(), 'balik 1: '+k(), 'balik 2: '+k(), 'tanya: whose / %s?' % W.pop().upper(), 'sambung: and again the']; q = open(p[:-3]+'.ide.txt', encoding='utf-8').read().split('\n')
    for l in L: i = next(i for i, x in enumerate(q) if x.split(':')[0] == l.split(':')[0]); q[i] = l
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
