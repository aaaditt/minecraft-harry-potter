"""Measuring and writing audio: loudness after ITU-R BS.1770, a gentle limiter, Ogg Vorbis through ffmpeg."""
import os, shutil, subprocess, sys
import numpy as np
SR = 44100
if os.name == 'nt': # a long job must not take the computer away from whoever is using it
    import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
FF = os.environ.get('FFMPEG') or shutil.which('ffmpeg') or sys.exit('ffmpeg not found; set FFMPEG')

def kweight(x):
    """The ear's view of a signal (channels x samples): less bass, a little more above 1.5 kHz."""
    n = x.shape[-1]; k = 1
    while k < n + 2048: k *= 2
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(k, 1 / SR) / SR)
    def biquad(f, q, g):
        w = np.tan(np.pi * f / SR)
        if g: # shelf
            vh = 10 ** (g / 20); vb = vh ** .4996667741545416; a0 = 1 + w / q + w * w; return [(vh + vb * w / q + w * w) / a0, 2 * (w * w - vh) / a0, (vh - vb * w / q + w * w) / a0], [1, 2 * (w * w - 1) / a0, (1 - w / q + w * w) / a0]
        a0 = 1 + w / q + w * w; return [1, -2, 1], [1, 2 * (w * w - 1) / a0, (1 - w / q + w * w) / a0]
    H = 1
    for b, a in (biquad(1681.974450955533, .7071752369554196, 3.999843853973347), biquad(38.13547087602444, .5003270373238773, 0)): H = H * (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)
    return np.fft.irfft(np.fft.rfft(x, k) * H, k)[..., :n]

def blocks(x, win=.4, hop=.1):
    """Loudness of each window in LUFS."""
    x = np.atleast_2d(x); w = int(win * SR)
    if x.shape[1] < w: x = np.pad(x, ((0, 0), (0, w - x.shape[1])))
    p = (kweight(x) ** 2).sum(0); c = np.concatenate([[0], np.cumsum(p)]); s = np.arange(0, x.shape[1] - w + 1, int(hop * SR)); return -.691 + 10 * np.log10(np.maximum((c[s + w] - c[s]) / w, 1e-12))

def lufs(x):
    """Integrated, with both gates."""
    b = blocks(x); b = b[b > -70]
    if not len(b): return -99.0
    m = lambda v: 10 * np.log10(np.mean(10 ** (v / 10))); return float(m(b[b > m(b) - 10]))

def peak_loudness(x, win=.2):
    """How loud a short sound is at its loudest moment: the measure used for effects. Mono is counted as it is played, from one point."""
    return float(blocks(x, win, .02).max())

def limit(x, top=.84):
    """Turns down what would pass the top, slowly enough not to be noticed."""
    b = 64; n = x.shape[1]; p = np.abs(x).max(0); p = np.pad(p, (0, -n % b)).reshape(-1, b).max(1); g = np.minimum(1, top / np.maximum(p, 1e-9))
    if g.min() >= 1: return x
    k = 48; h = np.lib.stride_tricks.sliding_window_view(np.pad(g, k, mode='wrap'), 2 * k + 1).min(1); w = np.hanning(2 * k + 1); w /= w.sum(); g = np.convolve(np.pad(h, k, mode='wrap'), w, 'valid')
    return x * np.interp(np.arange(n), np.arange(len(g)) * b + b / 2, g)

def write(path, x, q=2.0, sr=SR):
    x = np.atleast_2d(x); cmd = [FF, '-y', '-loglevel', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[0]), '-i', '-', '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', '-ar', str(sr), '-c:a', 'libvorbis', '-q:a', str(q), str(path)]
    subprocess.run(cmd, input=x.T.astype('<f4').tobytes(), check=True)

def read(path):
    """Decoded audio as channels x samples at 44.1 kHz."""
    ch = int(subprocess.run([FF.replace('ffmpeg.exe', 'ffprobe.exe') if FF.endswith('.exe') else shutil.which('ffprobe') or 'ffprobe', '-v', 'error', '-show_entries', 'stream=channels', '-of', 'csv=p=0', str(path)], capture_output=True, text=True).stdout.strip().split('\n')[0] or 1)
    r = subprocess.run([FF, '-loglevel', 'error', '-i', str(path), '-f', 'f32le', '-ar', str(SR), '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, '<f4').reshape(-1, ch).T.astype(float)
