"""Centered STFT windows on the video clock. No marker or sample drift."""
import subprocess

import imageio_ffmpeg
import numpy as np
from scipy.fft import rfft
from scipy.signal.windows import hann
from scipy.ndimage import gaussian_filter1d

from . import AUDIO, BEAT, BPM, CACHE, FPS, OFFSET, DURATION

SR, N = 44100, 4096


def normalized(a):
    return np.clip(a / np.maximum(1e-8, np.percentile(a, 99.6, axis=0)), 0, 1).astype('f')


def extract():
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-i', str(AUDIO),
           '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.check_output(cmd), '<f4')
    source_duration = len(x) / SR
    duration = DURATION
    x = np.pad(x, (0, max(0, round(SR * duration) - len(x))))
    t = np.arange(round(duration * FPS)) / FPS
    padded = np.pad(x, (N // 2, N // 2))
    frames = np.lib.stride_tricks.sliding_window_view(padded, N)[::SR // FPS][:len(t)]
    window = hann(N, sym=False).astype('f')
    spectrum = np.abs(rfft(frames * window, axis=1, workers=4)) * (2 / window.sum())
    freq = np.fft.rfftfreq(N, 1/SR)

    def band(lo, hi):
        left, right = np.searchsorted(freq, [lo, hi])
        return np.linalg.norm(spectrum[:, left:max(left + 1, right)], axis=1)

    features = dict(rms=np.sqrt(np.mean(frames[:, 1313:2783] ** 2, axis=1)))
    edges = [20, 120, 400, 3000, 16000]
    for key, lo, hi in zip(('sub', 'low', 'mid', 'high'), edges, edges[1:]):
        features[key] = band(lo, hi)
    features['flux'] = np.maximum(0, np.diff(spectrum, axis=0, prepend=0.0)).sum(1)
    # Keep raw amplitudes as well as display-normalized envelopes.
    data = {k + '_raw': v.astype('f') for k, v in features.items()}
    data.update({k: normalized(v) for k, v in features.items()})
    bins = np.geomspace(30, 16000, 33)
    bars = np.stack([band(a, b) for a, b in zip(bins, bins[1:])], axis=1)
    bars = gaussian_filter1d(normalized(np.sqrt(bars)), 1.1, axis=0)
    beats = (t - OFFSET) / BEAT
    onset = normalized(np.maximum(0, data['sub'] - np.pad(data['sub'][:-2], (2, 0))))
    grid = np.exp(-(beats % 1) * BEAT / .085) * (beats >= 0)
    env = np.zeros_like(t)
    for i, v in enumerate(onset):
        env[i] = max(v, env[i - 1] * np.exp(-1 / (FPS * .085)))
    kick = np.minimum(1, .65 * env + grid * (.35 + .65 * data['sub']))
    data.update(t=t, duration=duration, source_duration=source_duration, bpm=BPM, fps=FPS, offset=OFFSET,
                beat_phase=beats % 1, bar_index=np.floor(beats/4).astype('i'),
                kick_pulse=kick.astype('f'), spec_bars=bars)
    CACHE.parent.mkdir(exist_ok=True)
    np.savez(CACHE, **data)
    print(f"{CACHE} | {BPM} BPM | {duration:.6f}s | {len(t)} frames | {bars.shape}")
    return data


class Audio:
    def __init__(self):
        if CACHE.exists():
            with np.load(CACHE) as npz:
                self.data = dict(npz)
        else:
            self.data = extract()

    def at(self, t):
        # Cubic interpolation with zero slope at frame knots for smooth modulation.
        p = min(max(t * FPS, 0), len(self.data['t']) - 1.00001)
        i, u = int(p), p % 1
        u = u*u*(3-2*u)
        return {k: v[i] + (v[i+1]-v[i])*u for k, v in self.data.items()
                if k in ('rms','low','sub','mid','high','flux','kick_pulse','spec_bars')}


if __name__ == '__main__':
    extract()
