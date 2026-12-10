#!/usr/bin/env python3
"""Nebulull sleep music: one seamless loop (default 1200 s), A=432 Hz tuning.
Layers: slow evolving pads, soft 432 Hz + 528 Hz tones, 3 Hz delta binaural bed, sparse bells, space wind, reverb.
Every layer wraps around the loop end, so the file can be repeated with no seam.
Usage: python3 -I channel4/sleep_audio.py OUT.wav [seconds] [seed]"""
import sys, wave
import numpy as np
from scipy.signal import oaconvolve, butter, sosfiltfilt

OUT = sys.argv[1]
L_SEC = int(sys.argv[2]) if len(sys.argv) > 2 else 1200
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 1
TRANSPOSE = int(sys.argv[4]) if len(sys.argv) > 4 else 0
TONES = [int(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [432, 528]  # integer Hz -> seamless
SR = 44100
N = L_SEC * SR
rng = np.random.default_rng(SEED)
mix = np.zeros((2, N), np.float64)


def hz(m):  # MIDI -> Hz with A4 = 432
    return 432.0 * 2 ** ((m - 69) / 12)


def add_wrapped(buf, start, sig):
    """Add a (2, n) signal at sample `start`, wrapping around the loop end."""
    n = sig.shape[1]; s = start % N; e = s + n
    if e <= N:
        buf[:, s:e] += sig
    else:
        k = N - s; buf[:, s:] += sig[:, :k]; add_wrapped(buf, 0, sig[:, k:])


# ---------- pads: chords every 60 s, each sounding 100 s with raised-cosine envelope ----------
# D major family, warm low voicings (MIDI numbers)
CHORDS = [
    [38, 50, 57, 62, 66, 69, 76],   # Dmaj9
    [35, 47, 54, 62, 66, 69, 73],   # Bm7(add11)
    [31, 43, 50, 54, 59, 66, 69],   # Gmaj7
    [33, 45, 52, 57, 59, 64, 71],   # Asus2/add4
    [28, 40, 50, 55, 59, 66, 71],   # Em9
    [31, 43, 50, 57, 61, 66, 73],   # Gmaj7#11
    [30, 42, 49, 54, 57, 62, 69],   # F#m7
    [33, 45, 52, 55, 61, 64, 69],   # A7sus-ish (soft)
]
STEP, DUR = 60, 100
n_dur = DUR * SR
t = np.arange(n_dur) / SR
env = np.sin(np.pi * np.arange(n_dur) / n_dur) ** 2  # smooth swell in/out
for k in range(L_SEC // STEP):
    notes = [m + TRANSPOSE for m in CHORDS[k % len(CHORDS)]]
    sig = np.zeros((2, n_dur))
    for i, m in enumerate(notes):
        f = hz(m); amp = 0.16 if m < 45 else (0.11 if m < 60 else 0.07)
        trem = 1 + 0.25 * np.sin(2 * np.pi * (0.03 + 0.02 * rng.random()) * t + rng.random() * 6.28)
        for ch, det in ((0, -0.18), (1, 0.18)):
            ph = rng.random(3) * 6.28
            v = (np.sin(2 * np.pi * (f + det) * t + ph[0])
                 + 0.30 * np.sin(2 * np.pi * (2 * f + det * 1.7) * t + ph[1])
                 + 0.08 * np.sin(2 * np.pi * (3 * f - det) * t + ph[2]))
            sig[ch] += amp * trem * v
    add_wrapped(mix, k * STEP * SR, sig * env)

# ---------- sparse bells (D major pentatonic, 432 tuning) ----------
bell_notes = [74, 76, 78, 81, 83, 86, 88]
nb = 9 * SR; tb = np.arange(nb) / SR
pos = 0.0
bells = np.zeros((2, N))
while pos < L_SEC:
    pos += rng.uniform(9, 22)
    if pos >= L_SEC:
        break
    f = hz(int(rng.choice(bell_notes)) + TRANSPOSE)
    dec = np.exp(-tb / rng.uniform(2.5, 4.0))
    v = (np.sin(2 * np.pi * f * tb) + 0.35 * np.sin(2 * np.pi * 2.76 * f * tb) * np.exp(-tb / 1.2)
         + 0.12 * np.sin(2 * np.pi * 5.4 * f * tb) * np.exp(-tb / 0.5)) * dec
    v *= np.minimum(1, tb / 0.012)  # soft attack, no click
    pan = rng.uniform(0.2, 0.8); a = rng.uniform(0.035, 0.06)
    add_wrapped(bells, int(pos * SR), np.stack([v * a * np.cos(pan * np.pi / 2), v * a * np.sin(pan * np.pi / 2)]))

# ---------- reverb (synthetic hall, ~6 s), circular ----------
def reverb(x, seconds=6.0, wet=0.45):
    n = int(seconds * SR); tt = np.arange(n) / SR
    out = np.empty_like(x)
    for ch in range(2):
        ir = rng.standard_normal(n) * np.exp(-tt * 6.9 / seconds)
        ir = sosfiltfilt(butter(2, 5000, 'low', fs=SR, output='sos'), ir)
        ir /= np.sqrt(np.sum(ir ** 2))
        y = oaconvolve(x[ch], ir)
        y[:n - 1] += y[N:]  # wrap the tail onto the loop start
        out[ch] = (1 - wet) * x[ch] + wet * y[:N] * 0.9
    return out


mix = reverb(mix + bells, 6.0, 0.40)
del bells

# ---------- frequency tones + delta binaural bed (integer cycles per loop -> seamless) ----------
tt = np.arange(N) / SR
slow = 0.5 + 0.5 * np.sin(2 * np.pi * tt / (L_SEC / 4))  # gentle breathing, period divides loop
for j, f in enumerate(TONES):
    amp = (0.020 if j == 0 else 0.012) * (0.7 if f > 700 else 1.0)  # high tones softer
    env_t = (0.6 + 0.4 * slow) if j % 2 == 0 else (1 - 0.4 * slow)
    mix[0] += amp * np.sin(2 * np.pi * f * tt) * env_t
    mix[1] += amp * np.sin(2 * np.pi * f * tt) * env_t
mix[0] += 0.030 * np.sin(2 * np.pi * 108 * tt)   # 108 Hz left
mix[1] += 0.030 * np.sin(2 * np.pi * 111 * tt)   # 111 Hz right -> 3 Hz delta beat on headphones

# ---------- space wind: band-limited noise, circular via FFT ----------
for ch in range(2):
    spec = np.fft.rfft(rng.standard_normal(N))
    fr = np.fft.rfftfreq(N, 1 / SR)
    shape = 1 / np.maximum(fr, 20) * np.exp(-((np.log(np.maximum(fr, 1)) - np.log(350)) ** 2) / 1.2)
    w = np.fft.irfft(spec * shape, N); w /= np.abs(w).max()
    mix[ch] += 0.05 * w * (0.5 + 0.5 * np.sin(2 * np.pi * tt / (L_SEC / 3) + ch))
del tt

# ---------- master: high-pass rumble, normalise to about -19 dBFS RMS, soft limit ----------
fr = np.fft.rfftfreq(N, 1 / SR); hp = 1 / np.sqrt(1 + (28 / np.maximum(fr, 1e-3)) ** 8)  # zero-phase, circular high-pass
for ch in range(2):
    mix[ch] = np.fft.irfft(np.fft.rfft(mix[ch]) * hp, N)
del fr, hp
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (-19 / 20) / rms
mix = np.tanh(mix * 1.1) / 1.1
peak = np.abs(mix).max(); mix *= min(1, 0.89 / peak)
pcm = (mix.T * 32767).astype('<i2')
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', OUT, L_SEC, 's', 'rms dBFS', round(20 * np.log10(np.sqrt(np.mean(mix ** 2))), 1), 'peak', round(float(np.abs(mix).max()), 3))
