#!/usr/bin/env python3
# Synthesize one Mainichi IT Radio episode: per-line TTS (Mai: avocado_v2:Caitlin,
# --language ja, --speed 100, no pitch) -> 24kHz mono wav -> concat with 0.35s gaps.
# Also writes lines_timed / segments / seconds back into the episode JSON and
# refreshes episodes.json. Usage: synth_ep.py YYYY-MM-DD
import json, subprocess, os, sys, datetime

BASE = os.path.expanduser('~/workspace/mainichi-it-radio')
DATE = sys.argv[1] if len(sys.argv) > 1 else '2026-12-02'
LANG = 'ja'
EP_PATH = os.path.join(BASE, 'episodes', f'{DATE}-{LANG}.json')
WORK = os.path.join(BASE, 'build', f'ep-{DATE}-lines')
CH = os.path.join(WORK, 'chunks')
os.makedirs(CH, exist_ok=True)
OUT = os.path.join(BASE, 'audio', f'{DATE}-{LANG}.mp3')
GAP = 0.35
VOICE = 'avocado_v2:Caitlin'

ep = json.load(open(EP_PATH))

# flatten lines with part numbers: 0=opening, 1..N=news, N+1=closing
seq = []  # (say, show, part)
for s in ep['opening']:
    seq.append((s['say'], s['show'], 0))
for i, n in enumerate(ep['news']):
    for s in n['lines']:
        seq.append((s['say'], s['show'], i + 1))
for s in ep['closing']:
    seq.append((s['say'], s['show'], len(ep['news']) + 1))

def dur_of(path):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries',
                                 'format=duration', '-of', 'csv=p=0', path],
                                capture_output=True, text=True).stdout.strip())

chunks = []
for i, (text, _show, _part) in enumerate(seq):
    out_wav = os.path.join(CH, f'chunk-{i:02d}.wav')
    if os.path.exists(out_wav):
        print(f'skip {i:02d} (exists)')
        chunks.append(out_wav)
        continue
    raw_mp3 = os.path.join(CH, f'_raw-{i:02d}.mp3')
    ok = False
    for attempt in range(3):
        r = subprocess.run(['/opt/hatch/bin/tts', 'speak', '--voice', VOICE,
                            '--language', 'ja', '--speed', '100', '--text', text,
                            '--output', raw_mp3], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(raw_mp3):
            ok = True
            break
        print(f'RETRY tts {i:02d} attempt {attempt+1}: {r.stdout} {r.stderr}')
    if not ok:
        print(f'FAIL tts {i:02d} after retries')
        sys.exit(1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw_mp3, '-ar', '24000',
                    '-ac', '1', out_wav], check=True)
    os.remove(raw_mp3)
    d = dur_of(out_wav)
    print(f'{i:02d} {d:6.2f}s  {text[:30]}')
    chunks.append(out_wav)

# timing
lines_timed = []
t = 0.0
for (text, show, part), c in zip(seq, chunks):
    d = dur_of(c)
    lines_timed.append({'start': round(t, 3), 'end': round(t + d, 3),
                        'show': show, 'part': part})
    t += d + GAP
total = t - GAP

segments = []
kinds = [('opening', None)] + [('news', i) for i in range(len(ep['news']))] + [('closing', None)]
for pi, (kind, idx) in enumerate(kinds):
    ls = [lt for lt in lines_timed if lt['part'] == pi]
    segments.append({'kind': kind, 'index': idx,
                     'start': ls[0]['start'], 'end': ls[-1]['end']})

# concat
sil = os.path.join(CH, 'silence-035.wav')
if not os.path.exists(sil):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i',
                    'anullsrc=r=24000:cl=mono', '-t', str(GAP), sil], check=True)
listfile = os.path.join(CH, 'concat-list.txt')
with open(listfile, 'w') as f:
    for j, c in enumerate(chunks):
        f.write(f"file '{c}'\n")
        if j < len(chunks) - 1:
            f.write(f"file '{sil}'\n")
merged = os.path.join(WORK, 'merged.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
                '-i', listfile, '-c', 'copy', merged], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', merged, '-codec:a',
                'libmp3lame', '-b:a', '128k', OUT], check=True)
real_total = dur_of(OUT)
print(f'audio done: {OUT} measured={real_total:.2f}s timeline={total:.2f}s')

ep['seconds'] = round(real_total, 2)
ep['audio'] = f'audio/{DATE}-{LANG}.mp3'
ep['lines_timed'] = lines_timed
ep['segments'] = segments
ep['made_at'] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec='seconds')
json.dump(ep, open(EP_PATH, 'w'), ensure_ascii=False, indent=1, sort_keys=True)

eps_path = os.path.join(BASE, 'episodes.json')
eps = json.load(open(eps_path)) if os.path.exists(eps_path) else []
eps = [e for e in eps if e['date'] != DATE]
eps.insert(0, {'date': DATE, LANG: {'title': ep['title'], 'seconds': ep['seconds']}})
eps.sort(key=lambda e: e['date'], reverse=True)
json.dump(eps, open(eps_path, 'w'), ensure_ascii=False)
print(f'episodes.json updated: {eps}')
