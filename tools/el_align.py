#!/usr/bin/env python3
"""Cut one long ElevenLabs take into cached voice lines when the take came back WITHOUT word timings:
local Whisper (base.en) gives word times, the transcript is aligned letter-by-letter to the known lines (numbers
spelled out), and each line is cut at the quietest point between it and its neighbours.
  python3 -I tools/el_align.py AUDIO_URL_OR_FILE VOICE_NAME LINES_FILE  (LINES_FILE: one line per row, take order)"""
import sys, os, re, hashlib, subprocess, urllib.request, difflib
import numpy as np
SRC, NAME, LF = sys.argv[1:4]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'channel2'))
from mathtest_data import words as spell
OUT = os.path.join(ROOT, 'voices', NAME); os.makedirs(OUT, exist_ok=True)
LINES = [l.rstrip('\n') for l in open(LF) if l.strip()]
key = lambda t: hashlib.sha1(' '.join(t.lower().split()).encode()).hexdigest()[:16]
src = SRC
if SRC.startswith('http'):
    src = '/tmp/el_align_take.mp3'; urllib.request.urlretrieve(SRC, src)

import whisper
res = whisper.load_model('base.en').transcribe(src, word_timestamps=True, language='en', condition_on_previous_text=False)
def norm(w):
    w = w.lower().replace('%', ' percent')
    w = re.sub(r'-?\d+', lambda m: ' ' + spell(int(m.group())) + ' ', w)
    return re.sub(r'[^a-z]', '', w)
hyp, ht = '', []                      # letters + (start, end) per letter
for seg in res['segments']:
    for w in seg['words']:
        s = norm(w['word']); hyp += s; ht += [(w['start'], w['end'])] * len(s)
ref, bounds = '', []
for l in LINES:
    s = re.sub(r'[^a-z]', '', l.lower()); bounds.append((len(ref), len(ref) + len(s))); ref += s
sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False)
r2h = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n): r2h[a + k] = b + k
print(f'matched {len(r2h)}/{len(ref)} letters')
spans = []
for (p, q), l in zip(bounds, LINES):
    idx = [r2h[k] for k in range(p, q) if k in r2h]
    cov = len(idx) / max(1, q - p)
    if cov < 0.6: sys.exit(f'line not found in the take ({cov:.0%}): {l!r}')
    spans.append((ht[idx[0]][0], ht[idx[-1]][1]))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
env = np.convolve(np.frombuffer(raw, np.float32) ** 2, np.ones(160) / 160, 'same')[::160]; dur = len(env) / 100
def quiet(lo, hi):
    i, j = max(0, int(lo * 100)), min(len(env), int(hi * 100) + 1)
    return (i + int(np.argmin(env[i:j]))) / 100 if j > i else lo
cuts = [quiet(0, spans[0][0] + 0.1)]
for k in range(len(spans) - 1): cuts.append(quiet(spans[k][1] - 0.1, spans[k + 1][0] + 0.15))
cuts.append(min(dur, quiet(spans[-1][1], min(dur, spans[-1][1] + 0.8))))
for n, line in enumerate(LINES):
    a, b = cuts[n], cuts[n + 1]
    dst = os.path.join(OUT, key(line) + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', f'{a:.3f}', '-to', f'{b:.3f}',
                    '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,'
                           'afade=t=in:d=0.03,areverse,afade=t=in:d=0.005', '-ac', '1', '-b:a', '128k', dst], check=True)
    rate = (b - a) / max(1, len(re.sub(r'[^a-z]', '', line.lower())))
    print(f'{key(line)}  {b - a:5.2f}s  {rate:.3f}  {line}')
with open(os.path.join(OUT, 'LINES.tsv'), 'a') as f:
    for line in LINES: f.write(f'{key(line)}\t{line}\n')
