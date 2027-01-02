#!/usr/bin/env python3
"""Pictures of sounds for those who cannot hear them: python gen/look.py out.png file.ogg ... (spectrogram on a pitch scale with the loudness curve below)."""
import sys
from pathlib import Path
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sound

def spectro(x, n=4096, hop=None, width=900):
    x = np.atleast_2d(x).mean(0); hop = hop or max(64, len(x) // width); x = np.pad(x, (n // 2, n // 2)); s = np.arange(0, len(x) - n, hop); w = np.hanning(n); return 20 * np.log10(np.abs(np.array([np.fft.rfft(x[i:i + n] * w) for i in s])).T / n * 4 + 1e-7), s / sound.SR

def main(out, files, cols=1):
    rows = -(-len(files) // cols); fig, ax = plt.subplots(rows * 2, cols, figsize=(13 / (1 if cols < 3 else .8), rows * (3.6 if cols == 1 else 2.6)), squeeze=False, gridspec_kw=dict(height_ratios=[3.2, 1] * rows))
    for i, f in enumerate(files):
        x = sound.read(f); d = x.shape[1] / sound.SR; n = 8192 if d > 20 else 1024; S, t = spectro(x, n); fr = np.fft.rfftfreq(n, 1 / sound.SR); a, b = ax[i // cols * 2][i % cols], ax[i // cols * 2 + 1][i % cols]
        g = np.geomspace(40, 16000, 260); idx = np.clip(np.round(g / (sound.SR / n)).astype(int), 1, len(fr) - 1); a.imshow(S[idx], origin='lower', aspect='auto', extent=(0, d, 0, 1), vmin=-95, vmax=-15, cmap='magma'); ticks = [50, 100, 200, 400, 800, 1600, 3200, 6400, 12800]; a.set_yticks([np.log(v / 40) / np.log(400) for v in ticks], ticks, fontsize=7); a.set_title(f'{Path(f).stem}  {d:.1f} s  {sound.lufs(x):.1f} LUFS', fontsize=9); a.set_xticks([])
        e = np.abs(x).max(0); k = max(1, len(e) // 1200); e = e[:len(e) // k * k].reshape(-1, k).max(1); b.fill_between(np.linspace(0, d, len(e)), e, -e, lw=0, color='#557'); b.set_xlim(0, d); b.set_ylim(-1, 1); b.tick_params(labelsize=7)
    fig.tight_layout(pad=.4); fig.savefig(out, dpi=80); print(out)
if __name__ == '__main__': c = int(sys.argv[1][1:]) if sys.argv[1].startswith('x') else 1; a = sys.argv[2 if c > 1 or sys.argv[1].startswith('x') else 1:]; main(a[0], a[1:], c)
