#!/usr/bin/env python3
"""Cut one ElevenLabs take into cached voice lines.
Make ONE take with the ElevenLabs connector that reads every line in order (e.g. lines joined by ' ... '), poll it to
completion, then:
  python3 -I tools/el_fetch.py GENERATION_ID VOICE_NAME "line 1" "line 2" ...
The content_url and word timings are read from this session's transcript (the connector's status result), the mp3 is
downloaded, and each line is cut by its word timings into voices/VOICE_NAME/<key>.mp3 (key = channel2/bwlkit.el_key)."""
import sys, os, re, json, glob, hashlib, subprocess, urllib.request

GEN, NAME, LINES = sys.argv[1], sys.argv[2], sys.argv[3:]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'voices', NAME); os.makedirs(OUT, exist_ok=True)
key = lambda t: hashlib.sha1(' '.join(t.lower().split()).encode()).hexdigest()[:16]
letters = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())


def find_media():
    best = None
    for f in sorted(glob.glob('/root/.claude/projects/*/*.jsonl'), key=os.path.getmtime):
        for ln in open(f, errors='ignore'):
            if GEN not in ln or '"words"' not in ln: continue
            for m in re.finditer(r'\{\\?"generation_id\\?":\s*\\?"' + GEN, ln):
                pass
            try: obj = json.loads(ln)
            except Exception: continue
            stack = [obj]
            while stack:
                o = stack.pop()
                if isinstance(o, dict):
                    if o.get('generation_id') == GEN and 'words' in o: best = o
                    stack.extend(o.values())
                elif isinstance(o, list): stack.extend(o)
                elif isinstance(o, str) and GEN in o and '"words"' in o:
                    try: stack.append(json.loads(o))
                    except Exception: pass
    return best


m = find_media()
if not m: sys.exit(f'generation {GEN} with word timings not found in the transcript — poll its status first')
src = os.path.join(OUT, f'_{GEN}.mp3')
urllib.request.urlretrieve(m.get('master_url') or m['url'], src)
words = [w for w in m['words'] if w.get('type', 'word') == 'word' and letters(w['text'])]
spans, i = [], 0
for line in LINES:
    want, got, j = letters(line), '', i
    while j < len(words) and len(got) < len(want): got += letters(words[j]['text']); j += 1
    if got != want: sys.exit(f'line {line!r} does not match the take (got {got!r})')
    spans.append((words[i]['start'], words[j - 1]['end'])); i = j
import numpy as np
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout
env = np.convolve(np.frombuffer(raw, np.float32) ** 2, np.ones(160) / 160, 'same')[::160]     # 10 ms energy frames
dur = len(env) / 100
def quiet(lo, hi):                                  # quietest moment between two words (word timings are only rough)
    i, j = max(0, int(lo * 100)), min(len(env), int(hi * 100) + 1)
    return (i + int(np.argmin(env[i:j]))) / 100 if j > i else lo
cuts = [quiet(0, spans[0][0] + 0.1)]
for k in range(len(spans) - 1): cuts.append(quiet(spans[k][1] - 0.05, spans[k + 1][0] + 0.2))
cuts.append(min(dur, quiet(spans[-1][1], spans[-1][1] + 0.6) if spans[-1][1] + 0.1 < dur else dur))
for n, line in enumerate(LINES):
    a, b = cuts[n], cuts[n + 1]
    dst = os.path.join(OUT, key(line) + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', f'{a:.3f}', '-to', f'{b:.3f}',
                    '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,'
                           'afade=t=in:d=0.03,areverse,afade=t=in:d=0.005', '-ac', '1', '-b:a', '128k', dst], check=True)
    print(f'{key(line)}.mp3  {b - a:4.2f}s  {line}')
os.replace(src, os.path.join('/tmp', os.path.basename(src)))
with open(os.path.join(OUT, 'LINES.tsv'), 'a') as f:
    for line in LINES: f.write(f'{key(line)}\t{line}\n')
