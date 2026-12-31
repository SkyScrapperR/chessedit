"""cocok: menghubungkan lagu dengan ide dan gambarnya. Mengukur SIFAT lagu sebelum ide ditulis, dan mengukur seberapa pas videonya sesudah jadi.

Mesin mengukur bunyi, bukan memahami lirik. Kalau lagunya bervokal, tanyakan ke pengguna lagunya tentang apa."""
import os, json, math
import numpy as np
from . import suara as S
_BESAR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); _KECIL = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def _tangga(x):
    """Nada mayor atau minor, dan seberapa yakin (0 sampai 1)."""
    from scipy import signal
    f, _, Z = signal.stft(x, S.SR, nperseg=8192, noverlap=4096, padded=False, boundary=None); P = np.abs(Z); g = (f > 80) & (f < 2000); kl = np.round(12*np.log2(f[g]/440.)).astype(int) % 12; c = np.array([np.sqrt(P[g][kl == i]).sum() for i in range(12)])
    r = lambda p: max(np.corrcoef(np.roll(c, -k), p)[0, 1] for k in range(12)); a, b = r(_BESAR), r(_KECIL); return ('mayor' if a > b else 'minor'), float(min(1., abs(a-b)/.12))
def babak(peta):
    """[(dari, sampai, tingkat)] tingkat sepi, sedang, keras. Panjangnya paling sedikit 1,6 detik."""
    e = np.array(peta['energi'], float); n = 13; h = np.convolve(np.pad(e, n//2, mode='edge'), np.ones(n)/n, 'valid')[:len(e)]; a, b = np.percentile(h, 25), np.percentile(h, 70); lb = a+.38*(b-a) if b-a > .12 else a-.05; at = a+.86*(b-a) if b-a > .12 else a+.02; t = ['sepi' if v < lb else 'keras' if v >= at else 'sedang' for v in h]; R = []
    for i, v in enumerate(t):
        if R and R[-1][2] == v: R[-1][1] = i+1
        else: R.append([i, i+1, v])
    while len(R) > 1:
        i = min(range(len(R)), key=lambda i: R[i][1]-R[i][0])
        if R[i][1]-R[i][0] >= 16: break
        j = i-1 if i and (i == len(R)-1 or R[i-1][1]-R[i-1][0] >= R[i+1][1]-R[i+1][0]) else i+1; k, l = min(i, j), max(i, j); R[k:l+1] = [[R[k][0], R[l][1], R[j][2]]]
        k = 0
        while k < len(R)-1:
            if R[k][2] == R[k+1][2]: R[k:k+2] = [[R[k][0], R[k+1][1], R[k][2]]]
            else: k += 1
    return [(round(a/10, 1), round(b/10, 1), v) for a, b, v in R]
def sifat(lagu, peta=None):
    """Ukuran rasa lagu dan artinya untuk video. Disimpan di samping peta ketukannya."""
    n = os.path.splitext(lagu)[0]+'.peta.json'; peta = peta or json.load(open(n))
    if peta.get('sifat', {}).get('versi') == 3: return peta['sifat']
    from . import lagu as L
    x = S.baca(lagu); r = L.rasa(x, peta); nd, yk = _tangga(x); e = np.array(peta['energi']); bpm = peta['bpm']; sp = [i/10 for i, v in enumerate(e) if v < .18]; J = []
    for t in sp:
        if J and t-J[-1][1] < .35: J[-1][1] = t
        else: J.append([t, t])
    J = [(round(a, 1), round(b+.1, 1)) for a, b in J if b-a >= .25 and a > .5]; bi = np.array(peta['birama']); naik = [(float(e[int(t*10):int(t*10)+12].mean()-e[max(0, int(t*10)-10):max(1, int(t*10))].mean()), float(t)) for t in bi if t*10 < len(e)-12 and t > 2]; pk = max(naik)[1] if naik else peta['lama']/2
    gelap = r['terang'] < 900; berat = r['warna'][0] > -5.5; tegas = r['padat'] > 2.6 or bpm >= 118; tenang = bpm < 95 and r['padat'] < 2.6 or r['warna'][0] < -14 and r['padat'] < 2.2
    d = (nd == 'minor')*min(1., yk*1.6)+gelap*1.+berat*.7; mood = 'gelap dan menekan' if d >= 1.5 else 'megah tapi berbayang' if d >= .8 else 'gagah dan percaya diri' if tegas and nd == 'mayor' and r['ayun'] < 8 else 'cerah dan ringan' if nd == 'mayor' else 'lembut dan rindu'
    K = ['%.0f ketukan per menit, %s' % (bpm, 'cepat' if bpm > 125 else 'lambat' if bpm < 92 else 'sedang'), 'Nadanya %s%s, rasanya %s' % (nd, '' if yk > .5 else ' (kurang yakin)', mood), 'Bunyinya %s, basnya %s, pukulannya %s' % ('gelap' if gelap else 'terang', 'tebal' if berat else 'tipis', 'rapat' if r['padat'] > 3 else 'jarang' if r['padat'] < 2 else 'sedang')]
    B = babak(peta); K.append('Jalannya: '+', '.join('%s %.0f sampai %.0f detik' % (v, a, b) for a, b, v in B)); K.append('Hentakan terbesar di detik %.1f' % pk+(', dan ada hening di detik %s' % ', '.join('%.1f' % a for a, b in J[:4]) if J else ''))
    P = dict(gaya=['mimpi', 'pudar', 'dingin', 'sinema'], huruf=['sunyi', 'koran', 'ukir'], gerak=['layang', 'selam', 'geser', 'sulap'], makan=['balon', 'hisap', 'lubang'], irama=['lambat', 'menanjak']) if tenang else dict(gaya=['sinema', 'malam', 'bara', 'dingin', 'satu_warna', 'kontras'], huruf=['gotik', 'ukir', 'poster', 'koran'], gerak=['terbang', 'geser', 'selam', 'guling', 'lompat'], makan=['pecah', 'lubang', 'pental', 'gepeng', 'hisap'], irama=['cepat', 'sedang', 'menanjak']) if d >= .8 else dict(gaya=['mimpi', 'pudar', 'sinema', 'malam', 'kontras'], huruf=['poster', 'neon', 'koran', 'ukir'], gerak=['lompat', 'layang', 'guling', 'sulap', 'terbang'], makan=['balon', 'pental', 'gepeng', 'hisap', 'pecah'], irama=['cepat', 'sedang', 'menanjak'])
    q = dict(versi=3, bpm=bpm, nada=nd, yakin=round(yk, 2), mood=mood, tenang=bool(tenang), tegas=bool(tegas), puncak=round(pk, 2), hening=J, babak=B, kalimat=K, saran=P); peta['sifat'] = q
    if os.path.exists(n): json.dump(peta, open(n, 'w'))
    return q
TENANG_AKSI = ('diam', 'muncul', 'terbang', 'maju', 'berputar'); KERAS_AKSI = ('hantam', 'goyah', 'lompat', 'seberang'); TENANG_KAMERA = ('dorong', 'orbit', 'naik', 'mundur', 'intip', 'samping'); KERAS_KAMERA = ('sumur', 'jungkir', 'susul', 'turun', 'tegak', 'orbit'); TENANG_LAGA = ('elang', 'siluet', 'atas', 'orbit', 'sisi'); KERAS_LAGA = ('sambar', 'kejar', 'rendah', 'bahu', 'pusar', 'mahkota', 'sisi')
def tingkat(peta, a, z):
    """sepi, sedang, atau keras untuk rentang a sampai z."""
    B = babak(peta); s = {}
    for x, y, v in B: o = min(z, y)-max(a, x); s[v] = s.get(v, 0)+max(0, o)
    return max(s, key=s.get) if s else 'sedang'
def nilai(peta, adegan, detik, puncak):
    """(nilai 0 sampai 100, rincian, saran). adegan = [(nama, dari, sampai, pilihan)]."""
    K = np.array(sorted(set(peta['ketukan']))); H = np.array(sorted(set(peta['ketukan']+peta.get('hentakan', [])))); e = np.array(peta['energi'], float); per = float(np.median(np.diff(K))); setengah = np.r_[H, K+per/2, K+per/4, K+3*per/4]; dk = lambda t, A: float(np.min(np.abs(A-t))); R = {}; M = []
    pt = [a for _, a, _, _ in adegan[1:]]; R['potongan di ketukan'] = np.mean([dk(t, H) < .07 for t in pt]) if pt else 1.
    R['langkah di ketukan'] = np.mean([dk(t, setengah) < .07 for t in detik]) if len(detik) else 1.
    pk = [o['pukul'] for *_, o in adegan if o.get('pukul') is not None]; R['kata dan hantaman di ketukan'] = np.mean([dk(t, H) < .07 for t in pk]) if pk else 1.
    lj = lambda t: float(e[int(t*10):int(t*10)+12].mean()-e[max(0, int(t*10)-10):max(1, int(t*10))].mean()) if int(t*10) < len(e) else 0.; J = sorted((lj(t) for t in peta['birama'] if .30*peta['lama'] <= t <= .85*peta['lama']), reverse=True); q = lj(puncak); R['puncak di hentakan besar'] = 1. if not J or q >= J[min(2, len(J)-1)]-.02 else max(0., q/max(.05, J[0]))
    B = babak(peta); s = []
    for n, a, z, o in adegan:
        v = tingkat(peta, a, z); x = o.get('aksi') if n == 'dunia' else o.get('kamera') if n == 'laga' else None
        if x: s.append({'sepi': x in (TENANG_AKSI if n == 'dunia' else TENANG_LAGA), 'keras': x in (KERAS_AKSI if n == 'dunia' else KERAS_LAGA)}.get(v, True))
    R['tenang saat lagu tenang, liar saat lagu keras'] = float(np.mean(s)) if s else 1.
    w = dict(zip(R, (.25, .20, .15, .25, .15))); n = 100*sum(w[k]*R[k] for k in R); M = [k for k in R if R[k] < .6]; return n, {k: round(100*float(v)) for k, v in R.items()}, M
