"""Suara: membaca ketukan lagu, membuat bunyi hantaman sendiri, dan menggabungkan ke video. Tidak menyertakan lagu siapa pun."""
import os, json, math, subprocess, wave
import numpy as np
from scipy import signal
SR = 48000
def ffmpeg():
    import shutil
    p = shutil.which('ffmpeg')
    if p: return p
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def baca(berkas, mulai=0., lama=None, stereo=False):
    a = [ffmpeg(), '-v', 'error']+(['-ss', str(mulai)] if mulai else [])+(['-t', str(lama)] if lama else [])+['-i', berkas, '-vn', '-ac', '2' if stereo else '1', '-ar', str(SR), '-f', 'f32le', '-']; r = subprocess.run(a, capture_output=True)
    if r.returncode or not r.stdout: raise RuntimeError('Suara tidak terbaca: '+r.stderr.decode()[-300:])
    x = np.frombuffer(r.stdout, 'f4'); return x.reshape(-1, 2) if stereo else x
def tulis_wav(berkas, x):
    x = np.clip(x, -1, 1); x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x
    with wave.open(berkas, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())

def dengar(x):
    """Peta suara: bpm, ketukan, birama, ledakan (naik paling besar), hentakan terkuat, energi per 0.1 detik."""
    H = 512; f, t, Z = signal.stft(x, SR, nperseg=2048, noverlap=2048-H, padded=False, boundary=None); M = np.log1p(200*np.abs(Z)); d = np.maximum(0, np.diff(M, axis=1)); fl = d.sum(0); lo = d[f < 160].sum(0); fps = SR/H; t = t[1:]
    fl = fl/(signal.medfilt(fl, 31)+fl.mean()*.3+1e-9); lo = lo/(lo.mean()+1e-9); o = fl/fl.std()+.7*lo/(lo.std()+1e-9); o -= o.mean(); ac = np.correlate(o, o, 'full')[len(o)-1:]; L = np.arange(len(ac)); bpm = 60*fps/np.maximum(L, 1); w = np.exp(-.5*(np.log2(np.maximum(bpm, 1)/115)/.75)**2)*((bpm > 60) & (bpm < 190)); sk = ac.copy()
    for k in (2, 3, 4): q = np.minimum(L*k, len(ac)-1); sk += ac[q]*(L*k < len(ac))/k
    p = int(np.argmax(sk*w)); p = max(p, 2); a, b, c = sk[p-1], sk[p], sk[min(p+1, len(sk)-1)]; pp = p+.5*(a-c)/(a-2*b+c-1e-9)
    C = np.zeros(len(o)); P = -np.ones(len(o), int)                      # pelacakan ketukan
    for i in range(len(o)):
        j0, j1 = int(i-2*pp), int(i-pp/2)
        if j1 > 0: j = np.arange(max(0, j0), j1); q = C[j]-100*np.log(np.maximum(1, i-j)/pp)**2; k = int(np.argmax(q)); C[i] = o[i]+max(0, q[k]); P[i] = j[k] if q[k] > 0 else -1
        else: C[i] = o[i]
    i = int(len(C)-pp+np.argmax(C[int(len(C)-pp):])) if len(C) > pp else int(np.argmax(C)); K = []
    while i >= 0: K.append(i); i = P[i]
    K = np.array(K[::-1]); kt = t[K]; e = np.sqrt(np.convolve(x**2, np.ones(4800)/4800, 'same'))[::4800]; e = e/(e.max()+1e-9)
    ph = int(np.argmax([lo[K[q::4]].mean() if len(K[q::4]) else 0 for q in range(4)])); n = len(x)/SR; J = [(np.log10((e[int(q*10):int(q*10)+12]**2).mean()+1e-4)-np.log10((e[max(0, int(q*10)-12):int(q*10)]**2).mean()+1e-4), q) for q in kt if 1.2 < q < n-1.2]
    kuat = sorted(((float(o[k]), float(t[k])) for k in signal.find_peaks(o, distance=int(fps*.18))[0]), reverse=True)[:max(8, int(n*1.2))]
    return dict(lama=round(n, 3), bpm=round(float(60*fps/pp), 2), ketukan=[round(float(q), 3) for q in kt], birama=[round(float(q), 3) for q in kt[ph::4]], ledakan=round(float(max(J)[1]), 3) if J else None, hentakan=sorted(round(float(q), 3) for _, q in kuat), energi=[round(float(q), 3) for q in e])

# ---------- bunyi buatan ----------
_r = lambda n, b=0: np.random.RandomState(b).randn(n)
def _t(d): return np.arange(int(d*SR))/SR
def _lp(x, f, o=2): return signal.sosfilt(signal.butter(o, min(f, SR*.45), fs=SR, output='sos'), x)
def _hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'high', fs=SR, output='sos'), x)
def _bp(x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def gema(x, d=2.2, basah=.3, b=3):
    t = _t(d); n = len(t); ir = [_lp(_r(n, b+i)*np.exp(-t*6.9/d), 5200)*np.minimum(1, t/.012) for i in (0, 1)]; y = np.stack([signal.fftconvolve(np.r_[x, np.zeros(n)], q)[:len(x)+n] for q in ir], 1); y /= np.abs(y).max()+1e-9; k = np.r_[x, np.zeros(n)][:, None]; return k*(1-basah)+y*basah*np.abs(x).max()
def bunyi(nama, benih=0, **k):
    """hantam, geser, desing, runtuh, logam, ketuk, detak, kaca, naik, dentum, lonceng, air, jantung, jatuh. Hasil stereo."""
    r = lambda n: _r(n, benih+11)
    if nama == 'hantam': t = _t(1.6); x = np.sin(6.283*(38*t+70*(1-np.exp(-t*22))/22*1.6))*np.exp(-t*4.2)+_lp(r(len(t)), 900)*np.exp(-t*26)*.9+_bp(r(len(t)), 1800, 5200)*np.exp(-t*60)*.8; return gema(np.tanh(x*1.6)*.8, 2.4, .28)
    if nama == 'ketuk': t = _t(.35); x = sum(a*np.sin(6.283*f*t)*np.exp(-t*d) for f, a, d in ((410, 1, 48), (905, .6, 70), (1730, .35, 95), (190, .8, 40)))+_bp(r(len(t)), 1500, 7000)*np.exp(-t*220)*.8; return gema(x*.55, .9, .16)
    if nama == 'geser': t = _t(k.get('lama', .6)); u = t/t[-1]; return gema(_bp(r(len(t)), 500, 3200)*np.sin(math.pi*u)**1.3*.3, .8, .2)
    if nama == 'desing':
        d = k.get('lama', .7); t = _t(d); u = t/d; n = r(len(t)); y = np.zeros(len(t)); B = 1024
        for i in range(0, len(t), B): f = 300+5200*math.sin(math.pi*min(1, (i/len(t))**1.4))**2; q = _bp(n[max(0, i-B):i+B], f*.6, f*1.5)[-min(B, len(t)-i)-0:] if i+B <= len(t) else _bp(n[max(0, i-B):], f*.6, f*1.5)[-(len(t)-i):]; y[i:i+len(q)] = q
        x = _lp(y, 7000)*np.sin(math.pi*u**1.6)**1.5; z = gema(x/(np.abs(x).max()+1e-9)*.55, 1., .22); p = np.clip(np.linspace(-.8, .8, len(z)), -1, 1); return z*np.c_[1-np.maximum(0, p)*.6, 1+np.minimum(0, p)*.6]
    if nama == 'detak': t = _t(.12); return gema((np.sin(6.283*2900*t)*np.exp(-t*170)+.5*np.sin(6.283*1250*t)*np.exp(-t*120))*.4, .6, .2)
    if nama == 'kaca':
        t = _t(2.); x = _hp(r(len(t)), 3000)*np.exp(-t*30)*.8; q = np.random.RandomState(benih+2)
        for _ in range(46): a = q.exponential(.22); f = q.uniform(2200, 9500); i = int(min(a, 1.7)*SR); u = t[:len(t)-i]; x[i:] += np.sin(6.283*f*u)*np.exp(-u*q.uniform(14, 60))*q.uniform(.05, .28)
        return gema(x*.55, 1.8, .3)
    if nama == 'naik': d = k.get('lama', 2.); t = _t(d); u = t/d; f = 90*2**(u*3.2); x = _bp(r(len(t)), 700, 9000)*u**2.6*.55+np.sin(6.283*np.cumsum(f)/SR)*u**2*.22+np.sign(np.sin(6.283*np.cumsum(f*1.007)/SR))*u**3*.05; return gema(x*.7, .5, .12)
    if nama == 'dentum': t = _t(2.6); x = np.tanh(2.2*np.sin(6.283*(31*t+55*(1-np.exp(-t*9))/9))*np.exp(-t*1.7)); return gema(x*.8, 2.4, .2)
    if nama == 'lonceng': t = _t(4.); f0 = k.get('nada', 220.); x = sum(a*np.sin(6.283*f0*m*t)*np.exp(-t*d) for m, a, d in ((.5, .5, .7), (1, 1, 1.0), (1.19, .5, 1.4), (1.5, .35, 1.7), (2, .5, 2.2), (2.74, .3, 3.2), (4.1, .16, 5))); return gema(x*.28, 3., .35)
    if nama == 'air': t = _t(1.4); f = 520+900*np.exp(-t*7)*np.sin(t*60)*.25+700*t; x = np.sin(6.283*np.cumsum(f)/SR)*np.exp(-t*9)*np.minimum(1, t/.01)+_bp(r(len(t)), 600, 3000)*np.exp(-t*7)*.35; return gema(x*.5, 2.4, .45)
    if nama == 'jantung': t = _t(.7); g = lambda q: np.sin(6.283*(46*q+22*(1-np.exp(-q*30))/30))*np.exp(-q*13)*(q >= 0); return gema((g(t)+.75*g(np.maximum(0, t-.24))*(t > .24))*.95, .6, .1)
    if nama == 'jatuh': t = _t(1.3); x = np.zeros(len(t))
    if nama == 'runtuh':   # buah batu pecah berantakan
        d = np.random.RandomState(benih+5); t = _t(1.5); x = (_bp(r(len(t)), 900, 5200)*np.exp(-t*34)*1.3+np.sin(6.283*(62*t+50*(1-np.exp(-t*20))/20))*np.exp(-t*11)*.8)
        for _ in range(34): a = min(1.25, d.exponential(.26)+.02); i = int(a*SR); q = _tok(d.uniform(.25, .8), d, d.uniform(.10, .42)*math.exp(-a*1.4), 1.3, .10); q = q[:len(x)-i]; x[i:i+len(q)] += q
        return gema(x*.5, 1.3, .22)
    if nama == 'logam':   # mahkota jatuh, memantul, menggelinding
        d = np.random.RandomState(benih+9); x = np.zeros(int(2.*SR))
        for a, v in ((0, 1.), (.24, .6), (.41, .42), (.53, .3), (.62, .22), (.70, .16), (.77, .12), (.84, .09)): i = int(a*SR); m = int(.6*SR); t = np.arange(m)/SR; q = sum(k*np.sin(6.283*f*d.uniform(.99, 1.01)*t)*np.exp(-t*w) for f, k, w in ((1510, .5, 7), (2377, .6, 9), (3620, .5, 12), (5105, .4, 16), (7340, .2, 24)))*v; q = q[:len(x)-i]; x[i:i+len(q)] += q
        return gema(x*.4, 1.6, .28)
    if nama == 'jatuh':
        q = bunyi('ketuk', benih).mean(1)
        for a, v in ((0, 1), (.28, .55), (.46, .33), (.58, .2), (.66, .13)): i = int(a*SR); w = q[:len(x)-i]; x[i:i+len(w)] += w*v
        return gema(x, 1.2, .2)
    raise KeyError('Bunyi tidak dikenal: '+nama)

# ---------- bunyi bidak: kayu dan batu yang mendarat di papan ----------
BERAT = dict(p=.72, n=.95, b=.92, r=1.10, q=1.22, k=1.30)
def _ragam(n, F, r):
    """Jumlah getar yang meredam: F = [(frekuensi, keras, redam per detik)]."""
    t = np.arange(n)/SR; return sum(a*np.sin(6.283*f*t+r.uniform(0, 1.2))*np.exp(-t*d) for f, a, d in F)
def _tok(berat, r, keras=1., cerah=1., n=.30):
    """Satu sentuhan buah ke papan: klik permukaan, badan buah, lalu papan yang ikut bergetar."""
    m = int(n*SR); s = 1/berat**.55*r.uniform(.96, 1.04); t = np.arange(m)/SR
    x = _ragam(m, [(1180*s, 1., 62), (1870*s, .62, 88), (2960*s, .44*cerah, 120), (4350*s, .26*cerah, 170), (640*s, .55, 46)], r)
    x += _ragam(m, [(148, .85*berat, 21), (236, .60*berat, 27), (392, .42, 34)], r)
    x += _bp(r.randn(m), 1800, 8200)*np.exp(-t*420)*1.5*cerah; return x*np.minimum(1, t/.0006)*keras
def bidak(jenis='langkah', buah='p', benih=0):
    """Bunyi buah catur. jenis: langkah, makan, skak, mat, rokade, promosi, mundur. Detik nol = saat buahnya menyentuh papan, kecuali geserannya yang mendahului.
    Mengembalikan (stereo, detik awalan)."""
    r = np.random.RandomState(benih*7+3); w = BERAT.get(buah, 1.); aw = .17; n = int((aw+(2.6 if jenis == 'mat' else 1.5))*SR); x = np.zeros(n)
    def isi(t0, q, v=1.): i = int((aw+t0)*SR); q = np.array(q[:max(0, n-i)]); e = min(len(q), int(.03*SR)); q[len(q)-e:] *= np.linspace(1, 0, e); x[i:i+len(q)] += q*v
    if jenis != 'mundur': g = int(.13*SR); u = np.linspace(0, 1, g); isi(-.15, _bp(r.randn(g), 700, 3600)*np.sin(np.pi*u)**1.6, .10 if buah != 'n' else .04)   # alasnya menyapu papan sebelum mendarat
    k = dict(langkah=1., makan=1.15, skak=1.15, mat=1.5, rokade=1., promosi=1.1, mundur=.55)[jenis]; isi(0, _tok(w, r, k))
    for d, v in ((.027, .30), (.049, .13)): isi(d*r.uniform(.9, 1.15), _tok(w, r, k, 1.1, .12), v)   # goyah sebentar sebelum diam
    if jenis in ('makan', 'mat'):   # beradu dengan buah lain, lalu yang kalah terguling keluar
        m = int(.5*SR); isi(-.045, _ragam(m, [(2350, .9, 40), (3620, .7, 52), (5240, .5, 70), (7100, .26, 95)], r)*np.minimum(1, np.arange(m)/SR/.0005), .72)
        for d in ((.17, .30, .40, .47, .52) if jenis == 'makan' else (.34, .52, .66, .76, .83, .88, .92)): isi(d*r.uniform(.95, 1.05), _tok(.7 if jenis == 'makan' else 1.25, r, .42*math.exp(-d*1.5), 1.2, .14))
    if jenis == 'rokade': isi(.135, _tok(BERAT['r'], r, .95))
    if jenis in ('skak', 'mat'): m = int(1.3*SR); t = np.arange(m)/SR; f0 = 293.7 if jenis == 'skak' else 146.8; isi(0, sum(a*np.sin(6.283*f0*h*t)*np.exp(-t*d) for h, a, d in ((1, .5, 3.4), (2.01, .42, 4.4), (2.76, .34, 6), (5.4, .22, 9), (8.9, .10, 14))), .42)
    if jenis == 'mat': m = int(1.9*SR); t = np.arange(m)/SR; isi(0, np.tanh(2.*np.sin(6.283*(36*t+60*(1-np.exp(-t*11))/11))*np.exp(-t*2.1)), 1.15)
    if jenis == 'promosi': isi(.05, sum(a*np.sin(6.283*f*np.arange(SR)/SR)*np.exp(-np.arange(SR)/SR*3.6) for f, a in ((587.3, .5), (880, .4), (1174.7, .3), (1760, .16))), .34)
    x = x/(np.abs(x).max()+1e-9); return gema(x, .55 if jenis not in ('mat', 'skak') else 1.7, .10 if jenis != 'mat' else .18)[:n+int(.4*SR)], aw
def _tegas(x): return _hp(_lp(x, 7500), 900)   # daerah yang membuat ketukan buah terdengar di pengeras suara ponsel
def dengar_bidak(m, e):
    """Seberapa jauh bunyi bidak (e) di atas lagunya (m) di daerah yang terdengar, dalam desibel."""
    q = lambda v: float(np.sqrt((_tegas(v)**2).mean())+1e-7); return 20*math.log10(q(e)/q(m))
def campur(lama, lagu=None, daftar=(), keras_lagu=.9, mulai=0., catat=None):
    """daftar: (detik, nama, keras, {pilihan}). nama 'bidak' punya aturan sendiri: lagunya menunduk sekejap dan bunyinya dikuatkan sampai pasti terdengar di atas lagu.
    catat: daftar kosong yang diisi (detik, jenis, desibel di atas lagu). Mengembalikan stereo."""
    n = int(lama*SR); x = np.zeros((n, 2))
    if lagu is not None: q = baca(lagu, mulai, lama, True) if isinstance(lagu, str) else lagu; q = q[:n]; x[:len(q)] += q*keras_lagu/(np.abs(q).max()+1e-9)*.8
    B = [d for d in daftar if d[1] == 'bidak']; E = np.zeros((n, 2))
    if B:
        g = np.zeros(n)   # tundukan lagu dalam desibel
        for d in B:
            j = d[3].get('jenis', 'langkah'); dl, l = dict(mat=(11., .62), skak=(8., .24), makan=(8., .26), promosi=(7., .24), mundur=(2.5, .08)).get(j, (6.5, .16)); i = int((d[0]-.030)*SR); m = int((l+.45)*SR); t = np.arange(m)/SR; k = dl*np.minimum(1, t/.022)*np.where(t < l, 1., np.exp(-(t-l)/.10)); a = max(0, i); k = k[a-i:][:max(0, n-a)]; g[a:a+len(k)] = np.maximum(g[a:a+len(k)], k)
        x *= (10**(-g/20))[:, None]
    for d in B:
        o = dict(d[3]); q, aw = bidak(o.get('jenis', 'langkah'), o.get('buah', 'p'), int(d[0]*10) % 97); i = int((d[0]-aw)*SR); a = int(d[0]*SR); w = int(.085*SR); ls = x[max(0, a-int(.01*SR)):a+w].mean(1); ps = q[int(aw*SR)-int(.01*SR):int(aw*SR)+w].mean(1)
        if len(ls) < 100: continue
        tuju = dict(mat=9., skak=8., makan=8., promosi=7., mundur=1.).get(o.get('jenis'), 6.5)+20*math.log10(max(.05, d[2])/.7); v = min(1.25, max(.16, 10**((tuju-dengar_bidak(ls, ps))/20)))
        if i < 0: q = q[-i:]; i = 0
        q = q[:max(0, n-i)]*v; E[i:i+len(q)] += q
        if catat is not None: catat.append((round(d[0], 2), o.get('jenis', 'langkah'), round(dengar_bidak(ls, ps*v), 1)))
    for d in daftar:
        if d[1] == 'bidak': continue
        q = bunyi(d[1], int(d[0]*10) % 97, **(d[3] if len(d) > 3 else {})); i = int(d[0]*SR)
        if i < 0: q = q[-i:]; i = 0
        q = q[:max(0, n-i)]; x[i:i+len(q)] += q*d[2]
    x = x+E; p = np.abs(x).max(); x = np.tanh(x*1.1)/np.tanh(1.1) if p > .9 else x; x = x/max(.95, np.abs(x).max())*.95; k = int(.02*SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; return x

# ---------- musik buatan untuk contoh atau saat pengguna tidak punya sound ----------
def musik(lama, bpm=120, ledakan=(6., 22.), sepi=((14., 18.),), nada=57, benih=1, mode='minor'):
    """Musik asli sederhana: pad, piano, bas, drum setengah tempo. ledakan = detik drum masuk, sepi = rentang tanpa drum."""
    n = int(lama*SR); L = np.zeros(n); R = np.zeros(n); D = np.zeros(n); S = np.zeros(n); b = 60/bpm; hz = lambda m: 440*2**((m-69)/12); rs = np.random.RandomState(benih); ak = [(0, 3, 7), (-4, 0, 3), (-7, -4, 0), (-2, 2, 5)] if mode == 'minor' else [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)]; bar = 4*b
    def isi(Y, t0, x, v=1.):
        i = int(t0*SR)
        if i < n and i >= 0: x = x[:n-i]; Y[i:i+len(x)] += x*v
    drum = lambda t: t >= ledakan[0]-1e-6 and not any(a <= t < z for a, z in sepi); inten = lambda t: 1. if any(q <= t < q+8 for q in ledakan[1:]) else .8
    for i in range(int(lama/bar)+1):
        t0 = i*bar; c = ak[i % 4]; t = _t(bar*1.25); env = np.minimum(1, t/.5)*np.minimum(1, (t[-1]-t)/.6); q = np.zeros(len(t)); w = np.zeros(len(t))
        for m in c+(c[0]+12,):
            for dt in (-.08, .07, .0): f = hz(nada+m+dt); s = 2*((f*t+rs.rand()) % 1)-1; (q if dt < 0 else w).__iadd__(s)
        k = 500+1500*(drum(t0)); v = .055*(1.2 if drum(t0) else .8); isi(L, t0, _lp(q+.4*w, k)*env, v); isi(R, t0, _lp(w+.4*q, k)*env, v)
        vo = sum(np.sin(6.283*hz(nada+12+m)*t+.25*np.sin(6.283*5.1*t)) for m in c)*env; isi(L, t0, vo, .022); isi(R, t0, vo, .022)
    def piano(f, d=1.8): t = _t(d); return sum(a*np.sin(6.283*f*h*(1+.0004*h*h)*t)*np.exp(-t*(1.6+h*.9)) for h, a in ((1, 1), (2, .55), (3, .32), (4, .2), (5, .1), (6, .06)))*np.minimum(1, t/.004)
    pola = [0, 2, 1, 2, 3, 2, 1, 2]; j = 0; t = 0.
    while t < lama:
        c = ak[int(t/bar+1e-6) % 4]; c4 = c+(c[0]+12,); m = nada+12+c4[pola[j % 8]]+(12 if drum(t) and j % 8 in (4,) else 0); isi(L if j % 2 else R, t, piano(hz(m)), .13); isi(R if j % 2 else L, t, piano(hz(m)), .07); j += 1; t = j*b/2
    kick = np.sin(6.283*(43*_t(.6)+120*(1-np.exp(-_t(.6)*38))/38))*np.exp(-_t(.6)*6.5); ts = _t(.5); sn = _bp(_r(len(ts), 4), 900, 6500)*np.exp(-ts*13)+.6*np.sin(6.283*190*ts)*np.exp(-ts*26); th = _t(.07); hh = _hp(_r(len(th), 6), 7500)*np.exp(-th*75)
    k = 0
    while k*b/4 < lama:
        t = k*b/4; z = k % 32
        if drum(t):
            if z in (0, 6, 20, 26): isi(D, t, kick, .95)
            if z in (8, 24): isi(S, t, sn, .5*inten(t))
            if z % 2 == 0 or z in (13, 29, 30, 31): isi(L, t, hh, .11 if z % 4 else .16); isi(R, t, hh, .13 if z % 4 else .10)
            if z in (0, 6, 16, 20): c = ak[int(t/bar+1e-6) % 4]; tt = _t(b*1.6); f = hz(nada-24+c[0]); isi(D, t, np.tanh(2.4*np.sin(6.283*f*tt))*np.exp(-tt*2.1)*np.minimum(1, tt/.006), .42)
        elif z % 8 == 0 and t < ledakan[0]: isi(S, t, hh, .25)
        k += 1
    x = np.stack([L, R], 1); g = gema(x.mean(1)+S*.5, 2.6, 1.)[:n]; x = x+g/(np.abs(g).max()+1e-9)*.22*np.abs(x).max(); duck = np.ones(n)
    kk = np.convolve(np.abs(D), np.ones(2400)/2400, 'same'); duck -= .45*np.minimum(1, kk/(kk.max()+1e-9)*1.6); x = x*duck[:, None]+(D+S)[:, None]; x /= np.abs(x).max(); return np.tanh(x*1.5)/np.tanh(1.5)*.9
