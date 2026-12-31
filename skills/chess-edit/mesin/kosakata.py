"""kosakata: semua kata untuk merakit dunia baru, dan pembacanya. Jalan tanpa Blender.

Satu gugus benda ditulis bebas urutan: NAMA SUSUNAN [JUMLAH] [UKURAN] [BAHAN] [GERAK] [#warna]. Beberapa gugus disambung tanda +."""
import re, difflib
APA = dict(pion='buah pion', kuda='buah kuda', gajah='buah gajah', benteng='buah benteng', ratu='buah ratu', raja='buah raja', petak='lempeng satu petak papan', mahkota='mahkota',
    jam='muka jam dengan jarum', gigi='roda gigi', jam_pasir='jam pasir', bandul='bandul jam', pintu='kusen dan daun pintu terbuka', jendela='jendela lengkung', gerbang='gerbang lengkung', tangga='anak tangga pendek', kursi='kursi bersandaran tinggi', meja='meja kayu', buku='buku tebal', surat='amplop tertutup', lilin='lilin', lentera='lentera', payung='payung terbuka', kunci='anak kunci', gembok='gembok', rantai='mata rantai', lonceng='lonceng', sangkar='sangkar burung', cermin='cermin bingkai', topeng='topeng', kartu='kartu', koin='koin', dadu='dadu', timbangan='timbangan', pedang='pedang tertancap', perisai='perisai', panah='panah', tiang='tiang batu', bendera='bendera', perahu='perahu', jangkar='jangkar', layang='layang layang', pohon='pohon gundul', bunga='bunga', daun='daun', jamur='jamur', batu='batu', kristal='kristal', telur='telur', bulu='bulu', bola='bola', kubus='kubus', cincin='cincin', piramida='piramida', bintang='bintang', bulan='bulan sabit', awan='gumpal awan', tetes='tetes air', api='lidah api', roda='roda kereta', tuts='tuts piano', senar='senar vertikal', rel='bantalan rel', lampu_jalan='lampu jalan', corong='corong', tenda='tenda', menara='menara', jembatan='potongan jembatan', kompas='kompas', gulungan='gulungan kertas', spidol='pena', gelas='gelas piala', botol='botol', benang='gulungan benang', boneka='boneka kayu', kancing='kancing', gunting='gunting', panggung='tirai panggung')
SUSUN = dict(tunggal='satu, raksasa, di belakang tokoh', lingkaran='mengelilingi tokoh', spiral='spiral yang menanjak ke langit', barisan='baris berbaris ke belakang', lorong='dua deret di kiri dan kanan', terowongan='cincin cincin yang dilewati kamera', tumpukan='menumpuk jadi menara', hujan='berserakan di udara', ladang='tersebar di tanah', dinding='dinding rapat di belakang', kubah='menaungi dari atas', undakan='menanjak menjauh', gantung='bergantung dari langit', ombak='hamparan yang naik turun', busur='setengah lingkaran di belakang', dua='sepasang mengapit tokoh')
GERAK = dict(diam='tidak bergerak', putar='berputar di tempat', naik='terus terangkat', jatuh='terus berjatuhan', ayun='berayun', denyut='membesar di tiap ketukan', detak='memutar sedikit di tiap ketukan', keliling='semuanya mengitari tokoh', gelombang='naik turun berombak', pecah='terlempar ke luar saat pukulan', tumbuh='muncul satu per satu dari tanah', runtuh='rebah beruntun sesudah pukulan', tatap='menoleh ke tokoh')
BAHAN = dict(marmer='', gelap='batu hitam mengilap', emas='', perak='', besi='', karat='', kaca='', es='', kayu='', kertas='', kain='', cadas='batu kasar', neon='menyala penuh', lilinan='tembus cahaya lembut', porselen='', perunggu='', karet='halus mengilap seperti mainan', beludru='lembut berbulu halus')
UKURAN = dict(mungil=.32, kecil=.6, sedang=1., besar=2., raksasa=4.4)
BAKU = dict(tunggal=1, lingkaran=12, spiral=40, barisan=36, lorong=14, terowongan=9, tumpukan=24, hujan=60, ladang=40, dinding=48, kubah=36, undakan=16, gantung=26, ombak=80, busur=9, dua=2)
BATAS = dict(tunggal=1, lingkaran=30, spiral=120, barisan=80, lorong=40, terowongan=16, tumpukan=60, hujan=160, ladang=120, dinding=120, kubah=90, undakan=40, gantung=80, ombak=160, busur=20, dua=2)
TEMPAT_BARU = dict(hampa='tidak ada apa apa selain lantai cermin dan warna langit', kabut='tanah hilang ditelan kabut tebal', laut='permukaan laut tenang di malam atau senja', ruang='ruangan kosong berdinding tinggi dengan satu sorot dari atas', salju='padang salju dengan butiran turun')
SEMUA = dict(benda=APA, susunan=SUSUN, gerak=GERAK, bahan=BAHAN, ukuran={k: '' for k in UKURAN})
_KE = {**{k: 'apa' for k in APA}, **{k: 'susun' for k in SUSUN}, **{k: 'gerak' for k in GERAK}, **{k: 'bahan' for k in BAHAN}, **{k: 'ukuran' for k in UKURAN}}
_LAIN = dict(piano='tuts', gear='gigi', clock='jam', door='pintu', mirror='cermin', key='kunci', chair='kursi', tree='pohon', bell='lonceng', sword='pedang', crown='mahkota', book='buku', candle='lilin', wheel='roda', ring='cincin', cube='kubus', ball='bola', stair='tangga', stairs='tangga', window='jendela', cage='sangkar', umbrella='payung', card='kartu', coin='koin', dice='dadu', mask='topeng', boat='perahu', star='bintang', stone='batu', gold='emas', silver='perak', iron='besi', glass='kaca', ice='es', wood='kayu', paper='kertas', fabric='kain', marble='marmer', small='kecil', big='besar', giant='raksasa', huge='raksasa', tiny='mungil', medium='sedang', falling='jatuh', still='diam', spin='putar', circle='lingkaran', rain='hujan', wall='dinding', tunnel='terowongan', tower='tumpukan', menara_benda='tumpukan')
def baca(teks, bentuk=()):
    """'jam spiral 40 emas detak + pintu tunggal raksasa' jadi daftar dict. Salah ketik yang dekat dibetulkan. Benda buatan sendiri dikenal dari `bentuk`."""
    H = []
    for g in str(teks).split('+'):
        if not g.strip(): continue
        d = {}; asing = []
        for w in re.findall(r'#[0-9a-fA-F]{6}\b|[A-Za-z_]+|\d+', g):
            if w[0] == '#': d['warna'] = w.lower(); continue
            if w.isdigit(): d['jumlah'] = int(w); continue
            w = w.lower(); w = _LAIN.get(w, w)
            if w in bentuk and 'apa' not in d: d['apa'] = w; continue
            if w not in _KE:
                q = difflib.get_close_matches(w, _KE, 1, .8)
                if not q: asing.append(w); continue
                w = q[0]
            k = _KE[w]
            if k == 'apa' and 'apa' in d:
                if w != d['apa']: raise ValueError('Di "%s" ada dua benda, %s dan %s. Pisahkan dengan tanda +, dan tiap benda punya susunannya sendiri' % (g.strip(), d['apa'], w))
                continue   # benda yang sama ditulis dua kali, misalnya "lilin ... lilin"
            d.setdefault(k, w)
        if 'apa' not in d: raise ValueError('Di "%s" tidak ada benda yang dikenal%s. Lihat: python buat.py benda   atau buat sendiri dengan baris bentuk' % (g.strip(), '. Tidak dikenal: '+', '.join(asing) if asing else ''))
        if asing: raise ValueError('Di "%s" ada kata yang tidak dikenal: %s. Daftar kata: python buat.py benda' % (g.strip(), ', '.join(asing)))
        d.setdefault('susun', 'tunggal'); d['jumlah'] = max(1, min(BATAS[d['susun']], d.get('jumlah', BAKU[d['susun']]))); d.setdefault('ukuran', 'raksasa' if d['susun'] == 'tunggal' else 'besar' if d['susun'] in ('dua', 'busur') else 'sedang' if d['susun'] in ('lorong', 'lingkaran', 'terowongan', 'undakan', 'tumpukan', 'dinding') or d['jumlah'] <= 24 and d['susun'] != 'hujan' else 'kecil'); d.setdefault('gerak', 'diam'); H.append(d)
    if len(H) > 4: raise ValueError('Paling banyak 4 gugus benda dalam satu dunia, supaya tokohnya tetap terlihat')
    return H
def tulis(H): return ' + '.join(' '.join(str(d[k]) for k in ('apa', 'susun', 'jumlah', 'ukuran', 'bahan', 'gerak', 'warna') if d.get(k)) for d in H)
def bentuk(teks):
    """Benda buatan sendiri, beberapa bagian disambung +. Tiap bagian boleh ditutup @#rrggbb untuk warnanya sendiri dan diawali kata kembar supaya dicerminkan ke sisi lain.
    putar R,T R,T ...            garis samping yang diputar
    kotak X,Y,Z,LEBAR,DALAM,TINGGI ...   balok, X,Y,Z titik tengah alasnya
    pipa TEBAL X,Y,Z X,Y,Z ...   pipa melengkung
    bola X,Y,Z,R ...             bola, atau X,Y,Z,LEBAR,DALAM,TINGGI untuk yang lonjong. X,Y,Z titik tengahnya
    kerucut X,Y,Z,R,TINGGI ...   kerucut tegak, X,Y,Z titik tengah alasnya
    Mengembalikan [(jenis, angka, warna atau None, kembar)]."""
    H = []
    for g in str(teks).split('+'):
        w = re.search(r'@\s*(#[0-9a-fA-F]{6})', g); q = re.sub(r'@\s*#[0-9a-fA-F]{6}', ' ', g).split(); kb = bool(q) and q[0].lower() == 'kembar'; q = q[1:] if kb else q
        if not q: continue
        j = q[0].lower(); A = []
        try: A = [tuple(float(v) for v in p.split(',')) for p in q[1:]]
        except ValueError: raise ValueError('Bentuk "%s": angkanya tidak terbaca. Pisahkan titik dengan spasi dan angka dengan koma tanpa spasi' % g.strip())
        if j == 'putar' and (len(A) < 2 or any(len(p) != 2 or p[0] < 0 for p in A)): raise ValueError('putar butuh paling sedikit 2 titik jari_jari,tinggi dan jari jarinya tidak minus')
        if j == 'kotak' and (not A or any(len(p) != 6 or min(p[3:]) <= 0 for p in A)): raise ValueError('kotak butuh x,y,z,lebar,dalam,tinggi. x,y,z titik tengah alasnya')
        if j == 'pipa' and (len(A) < 3 or len(A[0]) != 1 or not 0 < A[0][0] < 1 or any(len(p) != 3 for p in A[1:])): raise ValueError('pipa butuh tebal lalu paling sedikit 2 titik x,y,z')
        if j == 'bola' and (not A or any(len(p) not in (4, 6) or min(p[3:]) <= 0 for p in A)): raise ValueError('bola butuh x,y,z,jari_jari atau x,y,z,lebar,dalam,tinggi')
        if j == 'kerucut' and (not A or any(len(p) != 5 or min(p[3:]) <= 0 for p in A)): raise ValueError('kerucut butuh x,y,z,jari_jari,tinggi')
        if j not in ('putar', 'kotak', 'pipa', 'bola', 'kerucut'): raise ValueError('Bentuk harus diawali putar, kotak, pipa, bola, atau kerucut')
        if len(A) > 60: raise ValueError('Paling banyak 60 titik atau balok tiap bagian')
        H.append((j, A, w[1].lower() if w else None, kb))
    if not H: raise ValueError('Bentuknya kosong')
    return H
