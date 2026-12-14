"""Build the cut list (global joined-audio times) and render the picture cut.

Usage: python3 cut.py            -> writes cut.json and roughcut.mp4
"""
import json, re, subprocess, os, glob

RAW = sorted(glob.glob('../raw/*'), key=lambda p: re.search(r'DJI_(\d{14})', p).group(1))
OFFS = [0.0, 7.870, 29.835, 52.032, 85.653, 111.750]  # sample-exact from joined.wav

# Windows of each clip to use at all (global times)
USE = [(1.12, 5.96), (8.50, 28.95), (30.85, 49.17), (57.12, 84.50), (95.38, 110.12)]
# Manual removals (global): filler, retake word
REMOVE = [(20.65, 21.57),   # "Um,"
          (100.365, 101.29)]  # doubled "already" + pause (checked by transcript)

def silences():
    out = subprocess.run(['ffmpeg', '-i', 'joined.wav', '-af', 'silencedetect=n=-35dB:d=0.70',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
    return list(zip(st, en))

def subtract(spans, holes):
    res = []
    for a, b in spans:
        cur = [(a, b)]
        for h0, h1 in holes:
            nxt = []
            for x, y in cur:
                if h1 <= x or h0 >= y:
                    nxt.append((x, y))
                else:
                    if h0 > x: nxt.append((x, h0))
                    if h1 < y: nxt.append((h1, y))
            cur = nxt
        res += cur
    return [s for s in res if s[1] - s[0] > 0.12]

# long pauses -> keep 0.15s each side of speech
holes = [(s + 0.22, e - 0.22) for s, e in silences()] + REMOVE
segs = []
for ci, (a, b) in enumerate(USE):
    for x, y in subtract([(a, b)], holes):
        segs.append({'clip': ci, 'g0': round(x, 3), 'g1': round(y, 3),
                     'src0': round(x - OFFS[ci], 3), 'src1': round(y - OFFS[ci], 3)})

# Alternate framing on consecutive segments to hide jump cuts
# v2: framing changes only at real cuts (new clip or a removed filler/retake), not on pause trims
shot = 0
for i, s in enumerate(segs):
    if i and (s['clip'] != segs[i-1]['clip'] or any(abs(segs[i-1]['g1'] - r0) < 0.01 for r0, _ in REMOVE)):
        shot += 1
    s['shot'] = shot
    s['zoom'] = 1.0 if shot % 2 == 0 else 1.08
t = 0.0
for s in segs:
    s['t0'] = round(t, 3); t += s['src1'] - s['src0']; s['t1'] = round(t, 3)
json.dump({'raw': [os.path.basename(r) for r in RAW], 'segments': segs}, open('cut.json', 'w'), indent=1)
print(len(segs), 'segments, length %.2fs' % t)

# Render: per segment, trim video+audio from its own clip (keeps sync within a clip)
fc, n = [], 0
for i, s in enumerate(segs):
    z = s['zoom']
    crop = '' if z == 1.0 else f',crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*0.30'
    fc.append(f"[{s['clip']}:v:0]trim={s['src0']}:{s['src1']},setpts=PTS-STARTPTS,"
              f"scale=1080:1920:flags=lanczos{crop},scale=1080:1920:flags=lanczos,setsar=1,fps=30000/1001[v{i}]")
    fc.append(f"[{s['clip']}:a:0]atrim={s['src0']}:{s['src1']},asetpts=PTS-STARTPTS,"
              f"aresample=48000,afade=t=in:d=0.01,afade=t=out:st={s['src1']-s['src0']-0.012:.3f}:d=0.012[a{i}]")
fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=1[v][a]')
cmd = ['ffmpeg', '-v', 'error', '-y']
for r in RAW: cmd += ['-i', r]
cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
        '-c:a', 'pcm_s16le', 'roughcut.mov']
subprocess.run(cmd, check=True)
