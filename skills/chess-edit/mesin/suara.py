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
        if j1 > 0: j = np.arange(max(0, j0), j1); q = C[j]-60*np.log(np.maximum(1, i-j)/pp)**2/10; k = int(np.argmax(q)); C[i] = o[i]+max(0, q[k]); P[i] = j[k] if q[k] > 0 else -1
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
    """hantam, geser, desing, ketuk, detak, kaca, naik, dentum, lonceng, air, jantung, jatuh. Hasil stereo."""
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
    if nama == 'jatuh':
        q = bunyi('ketuk', benih).mean(1)
        for a, v in ((0, 1), (.28, .55), (.46, .33), (.58, .2), (.66, .13)): i = int(a*SR); w = q[:len(x)-i]; x[i:i+len(w)] += w*v
        return gema(x, 1.2, .2)
    raise KeyError('Bunyi tidak dikenal: '+nama)

def campur(lama, lagu=None, daftar=(), keras_lagu=.9, mulai=0.):
    """daftar: (detik, nama, keras, {pilihan}). Mengembalikan stereo."""
    n = int(lama*SR); x = np.zeros((n, 2))
    if lagu is not None: q = baca(lagu, mulai, lama, True) if isinstance(lagu, str) else lagu; q = q[:n]; x[:len(q)] += q*keras_lagu/(np.abs(q).max()+1e-9)*.8
    for d in daftar:
        q = bunyi(d[1], int(d[0]*10) % 97, **(d[3] if len(d) > 3 else {})); i = int(d[0]*SR)
        if i < 0: q = q[-i:]; i = 0
        q = q[:max(0, n-i)]; x[i:i+len(q)] += q*d[2]
    p = np.abs(x).max(); x = np.tanh(x*1.1)/np.tanh(1.1) if p > .9 else x; x = x/max(.95, np.abs(x).max())*.95; k = int(.02*SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; return x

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
