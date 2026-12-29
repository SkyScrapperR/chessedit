"""Robot tanpa akal: hanya menjalankan perintah yang dicetak "lanjut". Kalau robot ini sampai ke pratinjau, model apa pun bisa.
python uji/uji_pandu.py lagu.mp3 [--sampai lembar|coba]   Butuh Blender, sekitar 10 menit."""
import os, re, subprocess, sys, shlex, tempfile, shutil
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'); lagu = os.path.abspath(sys.argv[1]); henti = sys.argv[-1] if '--sampai' in sys.argv else 'coba'
d = tempfile.mkdtemp(); S = os.path.join(d, 'skill'); shutil.copytree(A, S, ignore=shutil.ignore_patterns('kerja', 'kerja-uji', '__pycache__', '*.mp4')); shutil.copy(lagu, os.path.join(d, 'l.mp3'))
KATA = 'nobody|LOOKED;so i|WENT;through|STONE;under|YOUR FEET;every|WALL;every|KING;one by|ONE;i was|SMALL;i was|EARLY;now|LOOK UP;it is|LATE;you had|A CASTLE;i had|A HORSE;still|LAUGHING?'.split(';'); ik = 0; n = None; langkah = 0
def jalan(p):
    global langkah; langkah += 1; print('%2d $ %s' % (langkah, p), flush=True); c = shlex.split(p); c[0] = sys.executable; r = subprocess.run(c, cwd=S, capture_output=True, text=True, encoding='utf-8', errors='replace'); return r.stdout+r.stderr
for _ in range(60):
    k = jalan('python buat.py lanjut '+(n or '')); blok = k[k.rfind('>>>'):]; print('     '+blok.splitlines()[0][:110]); m = re.search(r'python buat\.py (?!lanjut).*', blok)
    if 'SELESAI' in blok or not m: break
    p = m[0].strip()
    if p.endswith('buat.py mata'): jalan(p); p = 'python buat.py mata tidak'
    if ' rancang ' in p: n = 'robot.py'; p = p.replace('judul.py', n).replace('[berkas lagu]', '../l.mp3').replace('[partai]', '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3#').replace('[petak awal tokoh]', 'b8')
    if ' kata ' in p: a, b = KATA[ik % len(KATA)].split('|'); ik += 1; p = p.replace('kata sambung', a).replace('KATA UTAMA', b)
    if ' coba ' in p and henti == 'lembar' or ' video ' in p: print('ROBOT SAMPAI:', p); break
    k = jalan(p); [print('     '+q) for q in k.splitlines() if 'BAIKI' in q or 'Error' in q or 'Tidak jadi' in q]
    b = re.search(r'^\s+\d\d-(\w+?)(\d+)\b.*\n(?:.*BAIKI.*warna|.*BAIKI)', k, re.M)
    if ' lembar ' in p and 'hal perlu dibaiki' in k:   # satu satunya perbaikan yang ia tahu: ganti cahaya adegan dunia
        print('     robot tidak bisa memperbaiki sendiri, berhenti'); break
else: print('ROBOT TERSESAT'); sys.exit(1)
print(d)
