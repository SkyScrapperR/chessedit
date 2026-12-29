"""Pasca: mekar, warna, vinyet, bulir, kilat, lalu gabung dengan suara."""
import os, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as nd
def blur(x, s):
    k = max(1, int(s/4)); y = x[::k, ::k]; y = nd.gaussian_filter(y, (s/k, s/k, 0)); 
    if k > 1: y = nd.zoom(y, (x.shape[0]/y.shape[0], x.shape[1]/y.shape[1], 1), order=1)[:x.shape[0], :x.shape[1]]
    return y
def olah(p, W, H, t, kilat=0., gerak=(0, 0), i=0, terang=1.):
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS); x = np.asarray(im, 'f4')/255.; k = W/1080
    # sedikit tajam
    x = np.clip(x+.35*(x-nd.gaussian_filter(x, (1.4*k, 1.4*k, 0))), 0, 1); L = x**2.2; T = np.maximum(0, L-.50)*1.6
    B = .50*blur(T, 9*k)+.35*blur(T, 34*k)+.30*blur(T, 110*k); L = L+B*np.array([1.05, .95, .95], 'f4'); L = L*terang*(1+3.2*kilat)+.16*kilat*np.array([1, .95, .86], 'f4')
    x = np.clip(L, 0, None)**(1/2.2); x = x/(1+np.maximum(0, x-.86)*.6)
    l = x.mean(2, keepdims=True); x = x+(np.array([-.012, .0, .022], 'f4')*(1-l)**2+np.array([.03, .010, -.022], 'f4')*l**1.5)*1.; x = l+(x-l)*1.12; x = x+.10*(x-.5)*(1-np.abs(2*x-1))
    yy, xx = np.mgrid[-1:1:H*1j, -1:1:W*1j]; r2 = (xx**2*.8+yy**2*.75); x *= (1-.42*np.clip(r2-.35, 0, 2)**1.3)[..., None]
    q = 1.0*k*1.6; x[..., 0] = nd.shift(x[..., 0], (0, q), order=1, mode='nearest'); x[..., 2] = nd.shift(x[..., 2], (0, -q), order=1, mode='nearest')
    g = np.random.RandomState(i).randn(H, W).astype('f4'); g = nd.gaussian_filter(g, .6*max(1, k))*1.5; x += .020*g[..., None]*(1-.5*l)
    return (np.clip(x, 0, 1)*255+.5).astype('u1')

def _satu(q): p, W, H, t, kl, i, tr = q; return olah(p, W, H, t, kl, i=i, terang=tr).tobytes()
def rakit(film, daftar, keluar, lebar, wav, crf='19', laju=12000):
    """daftar = berkas png tiap bingkai film, berurutan."""
    from multiprocessing import get_context
    from .suara import ffmpeg
    W, H = lebar, int(round(lebar*film.rasio[1]/film.rasio[0]/2)*2); fps = film.fps
    c = [ffmpeg(), '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(fps), '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-maxrate', '%dk' % laju, '-bufsize', '%dk' % (laju*2), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', keluar]
    p = subprocess.Popen(c, stdin=subprocess.PIPE); T = [(q, W, H, i/fps, film.cahaya(i/fps), i, film.terang(i/fps)) for i, q in enumerate(daftar)]
    with get_context('spawn').Pool(max(1, min(8, (os.cpu_count() or 2)))) as pool:
        for b in pool.imap(_satu, T): p.stdin.write(b)
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg gagal menggabungkan video')
