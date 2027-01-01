"""Robot tanpa akal: hanya menjalankan perintah yang dicetak "lanjut". Kalau robot ini sampai ke pratinjau, model apa pun bisa.
python uji/uji_pandu.py lagu.mp3 [--sampai lembar|coba]   Butuh Blender, sekitar 20 menit. Robotnya mengisi lembar ide dari usulan apa adanya."""
import os, re, subprocess, sys, shlex, tempfile, shutil, json, random
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'); lagu = os.path.abspath(sys.argv[1]); henti = sys.argv[-1] if '--sampai' in sys.argv else 'coba'
d = tempfile.mkdtemp(); S = os.path.join(d, 'skill'); shutil.copytree(A, S, ignore=shutil.ignore_patterns('kerja', 'kerja-uji', '__pycache__', '*.mp4')); shutil.copy(lagu, os.path.join(d, 'l.mp3'))
rd = random.Random(); n = None; langkah = ulang = 0; lama = ''
def karang(p):
    """Isian paling sederhana yang mungkin: usulan di lembarnya dipakai begitu saja dan katanya dari satu kerangka, tanpa memahami apa pun."""
    K = json.load(open(p[:-3]+'.ide.json', encoding='utf-8')); k = K['kocok']; W = [q.upper() for q in rd.sample('spoon drawer ticket kettle window pocket ladder button carpet mirror basket hammer pillow candle bucket sweater teacup doorbell umbrella notebook shoelace receipt suitcase toaster raincoat mailbox'.split(), 26)]; w = W.pop; a = b = None
    sys.path.insert(0, A); from mesin import peristiwa as PE; NM = dict(k='raja', q='ratu', r='benteng', b='gajah', n='kuda', p='pion'); T_ = PE.tokoh_utama(K['partai']['langkah'], K['partai'].get('fen'))[0]
    I = {'tokoh': '%s merah' % T_[0], 'cerita': NM[T_[1]]+' mau pulang ke rumahnya sendiri, tapi semua pintunya dijaga orang lain, sampai tamu terakhir masuk membawa kabar', 'papan': ' '.join(v[0] for v in k['papan'].values()), 'buah': k['buah'][0], 'huruf': k['huruf'][0], 'kostum': '; '.join('%s = %s' % (n, v[0]) for n, v in list(k['kostum'].items())[:3]), 'buka': 'he kept / A '+w(), 'tanya': 'would you / TAKE IT?', 'sambung': 'and yet / A '+w(), 'caption': 'uji'}; cs = []
    for n, v in k['adegan'].items():
        r = next(q for q in v['ruang'] if q != a); m = next(q for q in v['kamera'] if q != b); c = min(v['cahaya'], key=cs.count); a, b = r, m; cs.append(c); I['adegan '+n] = '%s %s %s' % (r, c, m); I['kata '+n] = 'then they / A '+w()
    q = open(p[:-3]+'.ide.txt', encoding='utf-8').read().split('\n')
    for i, x in enumerate(q):
        n = x.split(':')[0]
        if n in I: q[i] = n+': '+I[n]
    open(p[:-3]+'.ide.txt', 'w', encoding='utf-8').write('\n'.join(q))
def jalan(p):
    global langkah; langkah += 1; print('%2d $ %s' % (langkah, p), flush=True); c = shlex.split(p); c[0] = sys.executable; r = subprocess.run(c, cwd=S, env=dict(os.environ, CHESSEDIT_RIWAYAT=os.path.join(d, 'riwayat.json')), capture_output=True, text=True, encoding='utf-8', errors='replace'); return r.stdout+r.stderr
for _ in range(60):
    k = jalan('python buat.py lanjut '+(n or '')); blok = k[k.rfind('>>>'):]; print('     '+blok.splitlines()[0][:110]); m = re.search(r'python buat\.py (?!lanjut).*', blok)
    if 'SELESAI' in blok or not m: break
    ulang = ulang+1 if blok == lama else 0; lama = blok
    if ulang > 4: print('ROBOT BERPUTAR DI TEMPAT'); sys.exit(1)
    p = m[0].strip()
    if p.endswith('buat.py mata'): jalan(p); p = 'python buat.py mata tidak'
    if ' ide ' in p and '[' in p: n = 'robot.py'; p = p.replace('video.py', n).replace('[berkas lagu]', '../l.mp3')
    elif ' ide ' in p: karang(os.path.join(S, n)); p = 'python buat.py ide %s periksa' % n
    if ' coba ' in p and henti == 'lembar' or ' video ' in p: print('ROBOT SAMPAI:', p); break
    k = jalan(p); [print('     '+q) for q in k.splitlines() if 'BAIKI' in q or 'DITAHAN' in q or 'Mutu' in q or 'Bunyi bidak' in q or 'Error' in q or 'Tidak jadi' in q]
else: print('ROBOT TERSESAT'); sys.exit(1)
print(d)
