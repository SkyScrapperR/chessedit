"""Lagu: memilih bagian paling mantap dari lagu utuh, memotongnya tepat di ketukan, dan mencari lagu berlisensi bebas."""
import os, re, json, math, subprocess, urllib.request, urllib.parse, urllib.error
import numpy as np
from scipy import signal
from . import suara as S

def mnt(t): t = max(0., t); return '%d:%04.1f' % (int(round(t, 1)//60), round(t, 1) % 60)
def detik(s):
    """'1:12.4' atau '72.4' menjadi detik."""
    p = [float(q) for q in str(s).replace(',', '.').split(':')]; return sum(q*60**i for i, q in enumerate(reversed(p)))
z = lambda x: (x-np.mean(x))/(np.std(x)+1e-9)

# ---------- memilih bagian ----------
def ciri(x, k):
    """Ciri tiap ketukan: keras (dB), bas (dB), ramai (serangan), nada (12 kelas)."""
    H = 1024; f, t, Z = signal.stft(x, S.SR, nperseg=4096, noverlap=4096-H, padded=False, boundary=None); A = np.abs(Z); P = A**2
    kr = P[(f > 40) & (f < 12000)].sum(0); bs = P[(f > 30) & (f < 150)].sum(0); fl = np.maximum(0, np.diff(np.log1p(300*A), axis=1, prepend=0)).sum(0)
    g = (f > 110) & (f < 2000); kl = np.round(12*np.log2(f[g]/440.)).astype(int) % 12; N = np.stack([np.sqrt(P[g][kl == i]).sum(0) for i in range(12)])
    b = np.searchsorted(t, np.r_[k, k[-1]+np.median(np.diff(k))]); r = lambda v: np.array([v[..., p:max(p+1, q)].mean(-1) if p < v.shape[-1] else v[..., -1] for p, q in zip(b, b[1:])])
    dB = lambda v: 10*np.log10(v+1e-9); n = r(N); n = n-n.mean(1, keepdims=True); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-9
    kr = dB(r(kr)); bs = dB(r(bs)); at = np.percentile(kr, 95); return np.maximum(kr, at-45), np.maximum(bs, np.percentile(bs, 95)-40), r(fl), n
def ulangan(n, w=16):
    """Seberapa sering 16 ketukan mulai dari sini terdengar lagi di tempat lain. Bagian yang berulang biasanya reff."""
    m = len(n)-w
    if m < 2*w: return np.zeros(len(n)), np.zeros(len(n), int)
    D = n@n.T; C = np.zeros((m, m))
    for i in range(w): C += D[i:i+m, i:i+m]
    C /= w; a = np.arange(m); C[np.abs(a[:, None]-a[None]) < w] = -1; u = np.sort(C, 1)[:, -3:].mean(1); btk = np.zeros(m, int)
    amb = max(.55, np.percentile(C[C > -1], 97))
    for i in range(m):
        j = 0
        while j < m:
            if C[i, j] > amb: btk[i] += 1; j += w
            else: j += 1
    q = np.zeros(len(n)); q[:m] = u; q[m:] = u[-1]; h = np.zeros(len(n), int); h[:m] = btk; return q, h
def pilih(x, lama=30., paling_sedikit=15., paling_lama=35., jumlah=3):
    """Kandidat bagian terbaik dari lagu utuh x (mono). Tiap kandidat mulai di awal birama dan panjangnya birama utuh."""
    p = S.dengar(x); k = np.array(p['ketukan']); n = len(x)/S.SR; ph = int(np.argmin(np.abs(k-p['birama'][0]))) % 4
    if len(k) < 24: raise ValueError('Lagunya terlalu pendek atau ketukannya tidak terbaca')
    kr, bs, rm, nd = ciri(x, k); ul, brp = ulangan(nd); per = float(np.median(np.diff(k))); m = len(k)
    c = lambda v: np.r_[0., np.cumsum(v)]; ck, cb, cr = c(kr), c(bs), c(rm); rt = lambda q, a, b: (q[np.minimum(b, m)]-q[np.maximum(a, 0)])/np.maximum(1, np.minimum(b, m)-np.maximum(a, 0)); i = np.arange(m)
    naik = np.where((i >= 4) & (i <= m-8), (rt(ck, i, i+8)-rt(ck, i-4, i))+.6*(rt(cb, i, i+8)-rt(cb, i-4, i))+4*(rt(cr, i, i+8)-rt(cr, i-4, i))/(rm.std()+1e-9)*.5, -9.)   # lonjakan di ketukan ini
    naik = np.where(np.minimum(rt(ck, i-4, i), 0) > np.percentile(kr, 95)-44, naik, naik*.35)   # bangkit dari hening total bukan drop, itu awal lagu
    lb = sorted({b for b in range(2, 60) if b*4*per >= min(paling_sedikit, lama) and b*4*per <= paling_lama+.01}, key=lambda b: (abs(b*4*per-lama)+(0 if b % 4 == 0 else 1.5 if b % 2 == 0 else 4), b))[:3]
    if not lb: raise ValueError('Tidak ada panjang birama utuh yang cocok')
    K = []; top = np.percentile(kr, 90)
    for a in range(ph, m, 4):
        for b in lb:
            e = a+4*b
            if e > m or k[a]+4*b*per > n+.05: continue
            d1, d2 = a+int(round(2.6/per)), a+max(int(round(2.6/per))+1, int(4*b*.42)); d = d1+int(np.argmax(naik[d1:d2+1])); j = naik[d]
            isi = rt(ck, d, e)-top; awal = rt(ck, a, d); dip = max(0, rt(ck, d, e)-min(rt(ck, q, q+2) for q in range(d+4, max(d+5, e-2)))) if e-d > 8 else 0; sepi = np.mean(kr[a:e] < top-26); u = ul[d:min(m, d+16)].mean()
            ekor = rt(ck, e-8, e)-rt(ck, d, e); keras = float(np.mean(kr <= isi+top)*100)
            nl = -.30*max(0, -ekor-2)-.05*max(0, 62-keras)+1.0*min(j, 16)/4+.30*isi+1.3*np.interp(u, np.percentile(ul, [20, 90]), [0, 1])+.45*np.clip(z(rm)[d:e].mean(), -1.5, 1.5)+.10*min(dip, 10)-5*sepi-.35*(lb.index(b))-.6*max(0, (d-a)*per-9)/3
            K.append(dict(a=a, e=e, d=d, nilai=float(nl), naik=float(rt(ck, d, d+8)-rt(ck, d-4, d)), keras=keras, ulang=int(brp[d]), dip=float(dip), birama=b))
    K.sort(key=lambda q: -q['nilai']); O = []
    for q in K:   # kandidat berikutnya harus benar benar bagian lain
        if all(min(q['e'], r['e'])-max(q['a'], r['a']) < .15*min(q['e']-q['a'], r['e']-r['a']) and abs(q['d']-r['d']) > 8 for r in O): O.append(q)
        if len(O) == jumlah: break
    kk = np.r_[k, k[-1]+per]; sr = [serangan(x, float(kk[q])) for r in O for q in (r['a'], r['e'])]; H = []
    for r, q in enumerate(O):
        s, f = sr[2*r], min(sr[2*r+1], n); al = []
        w = (kk[q['d']]-s, mnt(kk[q['d']])); al.append('drop di detik %.1f potongan, menit %s lagu, naik %.0f dB' % (*w, q['naik']) if q['naik'] >= 4 else 'hentakan masuk di detik %.1f potongan, menit %s lagu, tanpa lonjakan keras' % w)
        al.append('sesudah itu lebih keras dari %d%% isi lagu' % q['keras'])
        if 2 <= q['ulang'] <= 6 and q['keras'] > 60: al.append('nadanya muncul lagi %d kali di lagu, kemungkinan reff' % q['ulang'])
        elif q['ulang'] > 6: al.append('polanya berulang di sepanjang lagu')
        if q['dip'] > 6: al.append('ada jeda sepi di tengah untuk napas')
        H.append(dict(nomor=r+1, mulai=round(s, 3), selesai=round(f, 3), lama=round(f-s, 3), drop=round(float(kk[q['d']]-s), 3), birama=q['birama'], nilai=round(q['nilai'], 2), naik=round(q['naik'], 1), alasan=al))
    return H, p, kr
def serangan(x, t, jarak=.065):
    """Geser t ke awal bunyi yang benar benar terdengar di dekatnya, kalau ada, supaya potongan tidak memenggal atau mengintip pukulan."""
    a = max(0, int((t-4)*S.SR)); H = 240; f, u, Z = signal.stft(x[a:int((t+4)*S.SR)], S.SR, nperseg=1024, noverlap=1024-H, padded=False, boundary=None)
    if Z.shape[1] < 40: return t
    fl = np.maximum(0, np.diff(np.log1p(200*np.abs(Z)), axis=1)).sum(0); u = u[1:]+a/S.SR; m = np.flatnonzero(np.abs(u-t) < jarak)
    if not len(m): return t
    i = m[np.argmax(fl[m])]
    if fl[i] < np.percentile(fl, 82): return t
    j = i; b = np.median(fl)
    while j > 0 and i-j < 8 and fl[j-1] > b+.3*(fl[i]-b): j -= 1
    return float(u[j])
def potong(berkas, mulai, selesai, keluar, awalan=.012, ptl=None):
    """Potong tepat di ketukan. ptl = peta lagu utuhnya. Mulai 12 milidetik sebelum ketukan supaya serangannya utuh, selesai tepat sebelum ketukan berikutnya."""
    a = max(0., mulai-awalan); L = selesai-a-.004; x = S.baca(berkas, max(0., a-.5) , L+.5+.2, True); i = int(round((a-max(0., a-.5))*S.SR)); x = x[i:i+int(L*S.SR)].copy(); p, q = int(.006*S.SR), int(.045*S.SR); x[:p] *= np.linspace(0, 1, p)[:, None]; x[-q:] *= np.cos(np.linspace(0, math.pi/2, q))[:, None]**1.2
    t = keluar+'.wav'; S.tulis_wav(t, x*min(1., .985/(np.abs(x).max()+1e-9))); r = subprocess.run([S.ffmpeg(), '-y', '-v', 'error', '-i', t, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '320k', keluar], capture_output=True); os.remove(t)
    if r.returncode: raise RuntimeError(r.stderr.decode()[-300:])
    d = S.dengar(S.baca(keluar))
    if ptl:   # ketukan dari lagu utuh lebih terpercaya daripada menebak ulang dari potongan pendek
        for q in ('ketukan', 'birama'): d[q] = [round(t-a, 3) for t in ptl[q] if mulai-.07 <= t < selesai-.08]
        d['bpm'] = ptl['bpm']
    json.dump(d, open(os.path.splitext(keluar)[0]+'.peta.json', 'w')); return d
def gambar(kr, k, H, n, berkas):
    """Bentuk lagu utuh dengan letak tiap kandidat, supaya mudah dibayangkan."""
    from PIL import Image, ImageDraw
    W, T = 1200, 300; im = Image.new('RGB', (W, T), '#101318'); d = ImageDraw.Draw(im); X = lambda t: int(t/n*(W-1)); a, b = np.percentile(kr, 2)-2, kr.max(); w = ['#e8483f', '#f0a83a', '#4aa8ff']
    for h in H: d.rectangle([X(h['mulai']), 30, X(h['selesai']), T-24], fill='#262c36')
    for t, v, t2 in zip(k, kr, np.r_[k[1:], n]):
        y = (v-a)/(b-a)*(T-80); h = next((h for h in H if h['mulai']-.01 <= t < h['selesai']-.01), None); d.rectangle([X(t), T-24-max(1, y), max(X(t), X(t2)-1), T-24], fill=w[(h['nomor']-1) % 3] if h else '#59626f')
    for h in H: d.text((X(h['mulai'])+4, 34), '%d' % h['nomor'], fill='#ffffff'); q = X(h['mulai']+h['drop']); d.line([q, 30, q, T-24], fill='#ffffff')
    for q in range(0, int(n)+1, 30): d.text((X(q)+2, T-18), mnt(q)[:-2], fill='#9aa4b2')
    im.save(berkas)

# ---------- kemiripan dengan lagu acuan ----------
PITA = ((30, 120), (120, 350), (350, 1000), (1000, 3000), (3000, 8000), (8000, 16000))
def rasa(x, p=None):
    """Ukuran rasa sebuah potongan: tempo, warna suara, jarak keras dan sepi, hening sebelum hentakan, kepadatan pukulan, terang."""
    p = p or S.dengar(x); f, t, Z = signal.stft(x, S.SR, nperseg=4096, noverlap=2048, padded=False, boundary=None); P = np.abs(Z)**2; w = np.array([P[(f >= a) & (f < b)].sum() for a, b in PITA]); w = 10*np.log10(w/w.sum()+1e-5)
    h = int(.1*S.SR); e = 10*np.log10(np.array([np.mean(x[i:i+h]**2) for i in range(0, len(x)-h, h)])+1e-9); e -= np.percentile(e, 95); fl = np.maximum(0, np.diff(np.log1p(200*np.abs(Z)), axis=1)).sum(0); at = signal.find_peaks(fl, height=np.percentile(fl, 75), distance=3)[0]
    n = sum(1 for i in range(8, len(e)-8) if e[i:i+4].mean()-e[i-8:i].min() > 12 and e[i:i+4].mean() > -8 and e[i-1] < e[i])/max(1, len(x)/S.SR)*30
    return dict(tempo=p['bpm'], warna=[round(float(q), 2) for q in w], ayun=round(float(np.percentile(e, 90)-np.percentile(e, 10)), 2), hening=round(float(n), 2), padat=round(len(at)/(len(x)/S.SR), 2), terang=round(float((f[:, None]*P).sum()/P.sum()), 1))
def jarak(a, b):
    """0 berarti rasanya sama. Tempo setengah atau dua kali dianggap sama. Mengembalikan jumlah dan rinciannya."""
    t = min(abs(math.log2(a['tempo']/b['tempo']*k)) for k in (.5, 1, 2)); r = dict(tempo=t/.12, warna=float(np.sqrt(np.mean((np.clip(a['warna'], -35, 0)-np.clip(b['warna'], -35, 0))**2)))/5, ayun=abs(a['ayun']-b['ayun'])/5, hening=abs(a['hening']-b['hening'])/5, padat=abs(a['padat']-b['padat'])/1.2, terang=abs(math.log2(a['terang']/b['terang']))/.8)
    b_ = dict(tempo=1., warna=1.6, ayun=1.1, hening=.7, padat=.7, terang=.8); return sum(min(3., r[q])*b_[q] for q in r)/sum(b_.values()), r

# ---------- mencari lagu berlisensi bebas ----------
API = 'https://api.openverse.org/v1/audio/'
ARTI = dict(cc0='bebas tanpa syarat', pdm='domain publik', by='boleh dipakai, WAJIB tulis kredit', **{'by-sa': 'WAJIB kredit, dan videomu ikut berlisensi sama', 'by-nc': 'WAJIB kredit, tidak boleh untuk video yang menghasilkan uang'})
def _buka(u, batas=None, waktu=40):
    r = urllib.request.Request(u, headers={'User-Agent': 'chess-edit-skill', 'Accept': '*/*'}); h = urllib.request.urlopen(r, timeout=waktu)
    if not h.geturl().startswith(('https://', 'http://127.0.0.1')): h.close(); raise ValueError('Alamatnya tidak aman')
    if batas and int(h.headers.get('Content-Length') or 0) > batas: h.close(); raise ValueError('Berkasnya terlalu besar')
    return h
BUATAN_AI = re.compile(r'\b(ai[ _-]?(generated|music|song|made|created|vocals?|singer)|(generated|made|created) (by|with) ai|suno|udio|musicgen|riffusion|stable audio)\b', re.I)
def buatan_ai(r):
    """Benar kalau judul, pembuat, tag, atau genrenya menyebut lagu ini buatan AI. Yang tidak menyebut tetap harus diperiksa di halamannya."""
    t = [q.get('name') if isinstance(q, dict) else q for q in (r.get('tags') or [])]; return bool(BUATAN_AI.search(' | '.join(str(q) for q in [r.get('title'), r.get('creator'), *t, *(r.get('genres') or [])] if q)))
def lisensi_boleh(l, sa=False, nc=False): return l in ('cc0', 'pdm', 'by') or (sa and l == 'by-sa') or (nc and l == 'by-nc')
def cari(kata, sa=False, nc=False, api=None, banyak=20):
    """Lagu berlisensi bebas dari Openverse. ND selalu ditolak: memasang lagu ke video dihitung mengubah karya."""
    l = ['cc0', 'pdm', 'by']+(['by-sa'] if sa else [])+(['by-nc'] if nc else []); u = (api or API)+'?'+urllib.parse.urlencode(dict(q=kata, license=','.join(l), category='music', page_size=banyak))
    with _buka(u) as h: d = json.load(h)
    o = []
    for r in d.get('results', []):
        s = (r.get('duration') or 0)/1000
        if not r.get('url') or not lisensi_boleh(r.get('license'), sa, nc) or not (45 <= s <= 900 or not s) or buatan_ai(r): continue
        o.append({q: r.get(q) for q in ('id', 'title', 'creator', 'license', 'license_version', 'license_url', 'foreign_landing_url', 'url', 'attribution', 'genres', 'source', 'filetype')} | dict(lama=s))
    return o
def ambil(r, folder, sa=False, nc=False, api=None, batas=60_000_000):
    """Unduh satu hasil cari, periksa ulang lisensinya, dan tulis berkas kreditnya."""
    try:
        with _buka((api or API)+r['id']+'/') as h: r = {**r, **{q: v for q, v in json.load(h).items() if q in r}}
    except urllib.error.HTTPError as e: raise ValueError('Lagunya sudah tidak ada di katalog (%d)' % e.code)
    if not lisensi_boleh(r['license'], sa, nc): raise ValueError('Lisensinya sekarang %s, tidak cocok' % r['license'])
    os.makedirs(folder, exist_ok=True); s = re.sub(r'[^a-z0-9]+', '-', ('%s %s' % (r['title'] or 'lagu', r['creator'] or '')).lower()).strip('-')[:60] or 'lagu'; t = os.path.join(folder, s+'.unduh')
    with _buka(r['url'], batas, 120) as h, open(t, 'wb') as f:
        n = 0
        while b := h.read(1 << 16):
            n += len(b); f.write(b)
            if n > batas: break
    if n > batas: os.remove(t); raise ValueError('Berkasnya terlalu besar')
    try: x = S.baca(t)
    except RuntimeError: os.remove(t); raise ValueError('Yang terunduh bukan suara')
    e = (r.get('filetype') or 'mp3').lower(); p = os.path.join(folder, s+'.'+(e if e in ('mp3', 'ogg', 'oga', 'flac', 'wav', 'opus', 'm4a') else 'mp3')); os.replace(t, p)
    k = '%s\n\nJudul    : %s\nPembuat  : %s\nLisensi  : %s %s (%s)\nHalaman  : %s\nPerubahan: dipotong dan dipudarkan di ujungnya untuk video catur\n' % (r.get('attribution') or '"%s" by %s' % (r['title'], r['creator']), r['title'], r['creator'], r['license'].upper(), r.get('license_version') or '', r.get('license_url'), r.get('foreign_landing_url')); open(os.path.splitext(p)[0]+'.kredit.txt', 'w', encoding='utf-8').write(k); return p, k, len(x)/S.SR

# ---------- memanjangkan potongan dan membuatnya berputar ----------
def panjangkan(berkas, target, keluar, dalam=.72):
    """Menyusun ulang birama lagu yang sama sampai sekitar target detik, tanpa meregangkan tempo. Sambungannya dipilih di birama yang
    bunyinya paling mirip, dan birama terakhir dipilih supaya masuk lagi ke birama pertama tanpa terasa. Mengembalikan (peta, laporan)."""
    x2 = S.baca(berkas, stereo=True) if 'stereo' in S.baca.__code__.co_varnames else S.baca(berkas, 0., None, True); x = x2.mean(1); n = len(x)/S.SR; n_ = os.path.splitext(berkas)[0]+'.peta.json'; p = json.load(open(n_)) if os.path.exists(n_) else S.dengar(x)
    k = np.array(p['ketukan']); per = float(np.median(np.diff(k))); i0 = int(np.argmin(np.abs(k-p['birama'][0]))) % 4; B = [i for i in range(i0, len(k), 4) if k[i]+4*per <= n+.06]; m = len(B)
    if m < 6: raise ValueError('Lagunya terlalu pendek untuk disambung. Butuh paling sedikit 6 birama')
    kr, bs, rm, nd = ciri(x, k); J = range(len(k)); F = np.array([np.r_[np.concatenate([nd[min(b+q, len(k)-1)] for q in range(4)])*1.4, [(kr[min(b+q, len(k)-1)])/7 for q in range(4)], [(bs[min(b+q, len(k)-1)])/11 for q in range(4)], [rm[min(b+q, len(k)-1)]/(rm.std()+1e-9)*.35 for q in range(4)]] for b in B]); d = lambda a, b: float(np.linalg.norm(F[a]-F[b]))
    def sambung(a, b):   # dari akhir birama a melompat ke awal birama b
        r = [d(a+1, b)] if a+1 < m else []
        if b > 0: r.append(d(a, b-1))
        return min(r)*.6+max(r)*.4 if r else 6.
    W = np.array([[sambung(a, b) for b in range(m)] for a in range(m)]); bl = 4*per; N = max(m//2, int(round(target/bl))); naik = [np.mean(kr[B[i]:B[i]+4])-np.mean(kr[max(0, B[i]-4):max(1, B[i])]) for i in range(m)]; puncak = int(np.argmax([v if i >= 3 else -9 for i, v in enumerate(naik)])); T = []
    def nilai(sg):
        u = [q for a, b in sg for q in range(a, b+1)]; L = len(u); c = 2.2*sum(W[a[1], b[0]] for a, b in zip(sg, sg[1:]))+1.6*W[u[-1], 0]+.35*abs(L-N)+(.5 if L % 2 else 0); w = [i/L for i, q in enumerate(u) if q == puncak]; return c+(0 if w and .45 <= w[-1] <= .82 else 2.2)+.5*max(0, len(w)-2), sg
    for l in range(3, m):
        if abs(l+1-N) <= 2: T.append(nilai([(0, l)]))
    for e in range(3, m):
        for s in range(0, m-3):
            if s == e+1: continue
            for l in range(max(s+3, m-7), m):
                if abs(e+1+l-s+1-N) <= 3: T.append(nilai([(0, e), (s, l)]))
    if N > 1.35*m or not T:
        A = sorted((W[e, s], e, s) for e in range(3, m) for s in range(0, m-3) if s != e+1)[:60]
        for _, e, s in A:
            for _, e2, s2 in A:
                if e2 < s+3: continue
                for l in range(max(s2+3, m-6), m):
                    if abs(e+1+e2-s+1+l-s2+1-N) <= 3: T.append(nilai([(0, e), (s, e2), (s2, l)]))
    if not T: raise ValueError('Lagu %.0f detik ini tidak bisa disambung sampai %.0f detik. Pakai potongan yang lebih panjang' % (n, target))
    c, sg = min(T, key=lambda q: q[0]); H = int(.018*S.SR); fl = int(.012*S.SR); O = []; K = []; Bi = []; t = 0.
    awal = lambda i: serangan(x, float(k[B[i]])) if i < m else min(n, float(k[B[m-1]]+bl))
    for a, b in sg:
        ka = [float(k[min(q, len(k)-1)]) if q < len(k) else float(k[-1]+per*(q-len(k)+1)) for q in range(B[a], B[b]+5)]; x0, x1 = awal(a), awal(b+1) if b+1 < m else ka[-1]; q = x2[max(0, int(x0*S.SR)-fl-H):int(min(n, x1)*S.SR)-fl].copy(); dpn = min(int(x0*S.SR)-fl, H); O.append((q, dpn, x1-x0)); K += [t+v-ka[0] for v in ka[:-1]]; Bi += [t+v-ka[0] for v in ka[:-1:4]]; t += x1-x0
    y = np.zeros((int(round(t*S.SR)), 2)); pos = 0.; r = np.linspace(0, 1, H)[:, None]
    for q, dpn, L in O:   # 18 milidetik sebelum serangan dipakai untuk silang, yang pertama silang dengan ujung akhir
        i = int(round(pos*S.SR)); g = np.ones((len(q), 1))
        if dpn > 0: g[:dpn] = np.sin(r[-dpn:]*math.pi/2)
        for j0, bag in ((i-dpn, slice(0, dpn)), (i, slice(dpn, None))):
            w = (q*g)[bag]; idx = (np.arange(len(w))+j0) % len(y)
            if bag.stop == dpn and dpn > 0: y[idx] = y[idx]*np.cos(r[-dpn:]*math.pi/2)+w
            else: idx = idx[:int(round(L*S.SR))+2]; y[idx] = w[:len(idx)]
        pos += L
    q = O[0][0][:max(1, O[0][1])]; h = len(q); idx = np.arange(len(y)-h, len(y)); y[idx] = y[idx]*np.cos(r[-h:]*math.pi/2)**.5+0*q   # ujung akhir siap disambung ke awal
    tp = keluar+'.wav'; S.tulis_wav(tp, y*min(1., .985/(np.abs(y).max()+1e-9))); r_ = subprocess.run([S.ffmpeg(), '-y', '-v', 'error', '-i', tp, '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', '320k', keluar], capture_output=True); os.remove(tp)
    if r_.returncode: raise RuntimeError(r_.stderr.decode()[-300:])
    P = S.dengar(y.mean(1)); P['ketukan'] = [round(v, 3) for v in K]; P['birama'] = [round(v, 3) for v in Bi]; P['bpm'] = p['bpm']; P['lama'] = round(t, 3); P['putar'] = True; json.dump(P, open(os.path.splitext(keluar)[0]+'.peta.json', 'w'))
    acak = float(np.median(W)); return P, dict(lama=t, birama=sum(b-a+1 for a, b in sg), potongan=[(float(k[B[a]]), float(k[B[b]]+bl)) for a, b in sg], sambungan=[round(float(W[a[1], b[0]]), 2) for a, b in zip(sg, sg[1:])], putar=round(float(W[sg[-1][1], 0]), 2), acak=round(acak, 2), puncak=puncak)
