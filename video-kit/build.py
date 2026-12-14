"""Captions + overlay cards + final composite for 2026-12-14.

python3 build.py plan     -> words.json, captions.ass, cards/*.html, cards.json
node render_cards.js      -> cards/*.png
python3 build.py render   -> ../final/<name> - FINAL.mp4
"""
import json, re, sys, os, subprocess, html

NAME = '2026-12-14 - why you feel behind with AI'
SRC = 'roughcut.mov'
END_CARD = 1.8
ZONE_TOP, ZONE_BOTTOM = 110, 418   # free band above his head (measured, min head top 448)

# ---------- words with times (proportional split of each SRT segment) ----------
def parse_srt(p):
    segs = []
    txt = open(p).read().strip().splitlines()
    i = 0
    while i < len(txt):
        if txt[i].strip().isdigit() and '-->' in txt[i + 1]:
            a, b = txt[i + 1].split(' --> ')
            ts = lambda s: sum(float(x) * m for x, m in zip(s.replace(',', '.').split(':'), (3600, 60, 1)))
            segs.append((ts(a), ts(b), txt[i + 2])); i += 3
        else:
            i += 1
    return segs

def words():
    out = []
    for a, b, t in parse_srt('rough.srt'):
        t = t.replace('is, is gonna', 'is gonna')
        ws = t.split()
        w8 = [len(re.sub(r'\W', '', w)) + 1.5 for w in ws]
        tot, c = sum(w8), a
        for w, k in zip(ws, w8):
            d = (b - a) * k / tot
            out.append({'w': w, 'a': round(c, 3), 'b': round(c + d, 3)}); c += d
    return out

def remap(t):
    """rough.srt is timed to the v1 cut: map v1 time -> raw (global) time -> current cut time."""
    old = json.load(open('cut_v1.json'))['segments']; new = json.load(open('cut.json'))['segments']
    o = min(old, key=lambda s: 0 if s['t0'] <= t <= s['t1'] else min(abs(t - s['t0']), abs(t - s['t1'])))
    g = o['g0'] + (min(max(t, o['t0']), o['t1']) - o['t0'])
    n = min(new, key=lambda s: 0 if s['g0'] <= g <= s['g1'] else min(abs(g - s['g0']), abs(g - s['g1'])))
    return round(n['t0'] + (min(max(g, n['g0']), n['g1']) - n['g0']), 3)

W = words()
if os.path.exists('cut_v1.json'):
    for w in W: w['a'], w['b'] = remap(w['a']), remap(w['b'])
SPEECH_END = W[-1]['b']

def cue(phrase, after=0.0):
    """Start time of the first occurrence of phrase (word sequence) at/after `after`."""
    p = [re.sub(r'\W', '', x).lower() for x in phrase.split()]
    k = [re.sub(r'\W', '', x['w']).lower() for x in W]
    for i in range(len(k) - len(p) + 1):
        if W[i]['a'] >= after - 0.01 and k[i:i + len(p)] == p:
            return W[i]['a']
    raise KeyError(phrase)

def cue_end(phrase, after=0.0):
    p = phrase.split(); s = cue(phrase, after)
    i = next(j for j, x in enumerate(W) if x['a'] == s)
    return W[i + len(p) - 1]['b']

# ---------- captions (1-3 words, ASS) ----------
def ass_time(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'

def captions():
    groups, cur = [], []
    for w in W:
        cur.append(w)
        txt = ' '.join(x['w'] for x in cur)
        if len(cur) == 3 or re.search(r'[,.?!"]$', w['w']) or len(txt) > 14:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    lines = []
    for i, g in enumerate(groups):
        a = g[0]['a']
        b = groups[i + 1][0]['a'] if i + 1 < len(groups) else g[-1]['b'] + 0.3
        b = min(b, g[-1]['b'] + 0.6)
        t = ' '.join(x['w'] for x in g).strip('",').replace('"', '')
        t = re.sub(r'[,.]$', '', t)
        lines.append(f'Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{{\\pos(540,1190)}}{t}')
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,0,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    open('captions.ass', 'w').write(head + '\n'.join(lines) + '\n')
    return len(lines)

# ---------- cards ----------
TERRA, GREEN, INK, MUTE = '#D9654B', '#5B9A68', '#1F1F1F', '#8A8580'
CSS = f"""
html,body{{margin:0;background:transparent;font-family:'Inter';}}
.wrap{{width:1080px;display:flex;justify-content:center;padding:20px 0 40px}}
.card{{width:940px;box-sizing:border-box;background:#fff;border-radius:30px;padding:26px 38px;
  box-shadow:0 14px 40px rgba(0,0,0,.16),0 2px 8px rgba(0,0,0,.08);color:{INK}}}
.k{{font-size:24px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:{MUTE};margin-bottom:10px}}
.h{{font-family:'Inter Display';font-weight:800;font-size:54px;line-height:1.08;letter-spacing:-.01em}}
.s{{font-family:'Inter Display';font-weight:700;font-size:44px;line-height:1.1;color:{TERRA};margin-top:8px}}
.row{{display:flex;align-items:center;gap:20px;font-size:38px;font-weight:600;height:58px}}
.grid{{display:grid;grid-template-columns:1fr 1fr;column-gap:16px}} .grid .row{{font-size:33px;gap:14px}}
.dot{{width:40px;height:40px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;
  color:#fff;font-size:26px;font-weight:800}}
.on .dot{{background:{GREEN}}} .off{{color:#D3CFCA}} .off .dot{{border:3px solid #E4E0DB;box-sizing:border-box}}
.x .dot{{background:{TERRA}}} .x span{{text-decoration:line-through;text-decoration-thickness:4px;text-decoration-color:{TERRA}}}
.bar{{display:flex;gap:10px;margin:-6px 0 14px}} .bar i{{width:16px;height:16px;border-radius:50%;display:block}}
.bub{{display:inline-block;padding:16px 26px;border-radius:30px;font-size:36px;font-weight:600;max-width:640px;line-height:1.2}}
.me{{background:{TERRA};color:#fff;margin-left:auto}} .them{{background:#F0EEEA}}
"""
def page(body):
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="wrap"><div class="card">{body}</div></div></body></html>'

def rows(items, state, kind='on'):
    if len(items) == 4:
        return '<div class="grid">' + rows(items[:0], 0) + ''.join(rows([t], 1 if i < state else 0, kind) for i, t in enumerate(items)) + '</div>'
    out = ''
    for i, t in enumerate(items):
        if i < state:
            mark = '&#10003;' if kind == 'on' else '&#10005;'
            out += f'<div class="row {kind}"><div class="dot">{mark}</div><span>{html.escape(t)}</span></div>'
        else:
            out += f'<div class="row off"><div class="dot"></div><span>{html.escape(t)}</span></div>'
    return out

def app(title, body):
    dots = ''.join(f'<i style="background:{c}"></i>' for c in ('#EE6A5F', '#F5BD4F', '#61C454'))
    return f'<div class="bar">{dots}</div><div class="k">{title}</div>{body}'

def plan_cards():
    G = []  # groups: list of states (html, start); group end
    def group(states, end):
        G.append({'states': states, 'end': end})

    group([(f'<div class="h">Why you feel behind with AI</div>', 0.10),
           (f'<div class="h">Why you feel behind with AI</div><div class="s">&hellip;and it&rsquo;s not what you think</div>', cue('and it\'s not what'))],
          cue('I know the feeling'))
    feed = ['Using AI', 'Talking about AI', 'Building with AI']
    group([(app('Your feed', rows(feed, 0)), cue('You open LinkedIn')),
           (app('Your feed', rows(feed, 1)), cue('using AI')),
           (app('Your feed', rows(feed, 2)), cue('talking about AI')),
           (app('Your feed', rows(feed, 3)), cue('building stuff'))],
          cue('And you look'))
    group([('<div class="h">&ldquo;How is everyone</div><div class="s">so far ahead?&rdquo;</div>', cue('How is everyone'))],
          cue('And see, what'))
    group([('<div class="k">The truth</div><div class="h">You&rsquo;re not actually behind.</div>', cue('you\'re not actually behind'))],
          cue('all it is'))
    did = ['Chose to learn', 'Chose to adapt', 'Willing to learn']
    group([(app('What they did differently', rows(did, 1)), cue('chose to learn')),
           (app('What they did differently', rows(did, 2)), cue('and adapt')),
           (app('What they did differently', rows(did, 3)), cue('willingness to learn'))],
          cue('And for a lot'))
    group([('<div class="h">The gap?</div>', cue('that gap is')),
           ('<div class="h">The gap?</div><div class="s">A willingness to learn.</div>', cue('willingness to learn', cue('that gap is')))],
          cue('See, AI is gonna'))
    group([('<div class="h">AI will force everybody</div>', cue('force everybody')),
           ('<div class="h">AI will force everybody</div><div class="s">to keep learning.</div>', cue('more willing to learn'))],
          cue('And I\'m not talking'))
    nope = ['Becoming a developer', 'Becoming a coder', 'Complex systems']
    group([(app('You don&rsquo;t need', rows(nope, 1, 'x')), cue('a developer')),
           (app('You don&rsquo;t need', rows(nope, 2, 'x')), cue('a coder')),
           (app('You don&rsquo;t need', rows(nope, 3, 'x')), cue('complex systems'))],
          cue('the basics of understanding'))
    basics = ['What it is', 'How it works', 'Where it works well', 'Where it doesn&rsquo;t']
    basics = ['What it is', 'How it works', 'Where it works well', "Where it doesn't"]
    group([(app('Just the basics', rows(basics, 0)), cue('the basics of understanding')),
           (app('Just the basics', rows(basics, 1)), cue('what it is')),
           (app('Just the basics', rows(basics, 2)), cue('how it works,')),
           (app('Just the basics', rows(basics, 3)), cue('how it works well')),
           (app('Just the basics', rows(basics, 4)), cue('how it doesn\'t'))],
          cue('This foundational'))
    group([('<div class="h">Foundational AI knowledge</div><div class="s">is becoming a must.</div>', cue('This foundational'))],
          cue('And if you don\'t'))
    group([('<div class="h">If you don&rsquo;t&hellip;</div>', cue('And if you don\'t')),
           ('<div class="h">If you don&rsquo;t&hellip;</div><div class="s">you&rsquo;ll fall behind.</div>', cue('fall behind'))],
          cue('And here\'s the bit'))
    group([('<div class="k">The bit nobody tells you</div><div class="h">People learning AI</div>', cue('And here\'s the bit')),
           ('<div class="k">The bit nobody tells you</div><div class="h">People learning AI</div><div class="s">are already winning.</div>', cue('already winning'))],
          cue('So don\'t fall'))
    chat = lambda a, b: (f'<div class="k">Direct message</div><div style="display:flex;flex-direction:column;gap:14px">'
                         f'<div class="bub me">{a}</div>' + (f'<div class="bub them">{b}</div>' if b else '') + '</div>')
    group([(chat('Can I get the guide?', ''), cue('Drop me a DM')),
           (chat('Can I get the guide?', 'Here&rsquo;s the guide I used to learn the basics &rarr;'), cue('send you over'))],
          SPEECH_END + 0.25)

    os.makedirs('cards', exist_ok=True)
    manifest = []
    for gi, g in enumerate(G):
        for si, (body, start) in enumerate(g['states']):
            end = g['states'][si + 1][1] if si + 1 < len(g['states']) else g['end']
            f = f'cards/g{gi:02d}_s{si}.html'
            open(f, 'w').write(page(body))
            manifest.append({'html': f, 'png': f.replace('.html', '.png'), 'group': gi, 'state': si,
                             'first': si == 0, 'last': si == len(g['states']) - 1,
                             'a': round(start, 3), 'b': round(end, 3)})
    # end card
    open('cards/end.html', 'w').write(
        '<!doctype html><html><head><meta charset="utf-8"><style>' + CSS +
        'body{background:#EEECE8;width:1080px;height:1920px;display:flex;align-items:center;justify-content:center;flex-direction:column}'
        '</style></head><body><div class="h" style="font-size:96px">JSandhu AI</div>'
        f'<div class="s" style="font-size:52px;margin-top:24px">DM me for the guide</div></body></html>')
    json.dump(manifest, open('cards.json', 'w'), indent=1)
    return manifest

# ---------- composite ----------
def render():
    M = json.load(open('cards.json'))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC],
                               capture_output=True, text=True).stdout)
    total = dur + END_CARD
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC]
    for m in M:
        cmd += ['-loop', '1', '-framerate', '30000/1001', '-t', f'{total:.3f}', '-i', m['png']]
    cmd += ['-loop', '1', '-framerate', '30000/1001', '-t', f'{END_CARD:.3f}', '-i', 'cards/end.png']
    fc = [f"[0:v]tpad=stop_mode=clone:stop_duration={END_CARD},subtitles=captions.ass:fontsdir=/usr/share/fonts/opentype/inter[base0]"]
    last = 'base0'
    for i, m in enumerate(M):
        a, b = m['a'], m['b']
        f = f'[{i + 1}:v]format=rgba'
        if m['first']: f += f',fade=t=in:st={a}:d=0.22:alpha=1'
        if m['last']: f += f',fade=t=out:st={b - 0.15:.3f}:d=0.15:alpha=1'
        fc.append(f + f'[c{i}]')
        y = f"{ZONE_TOP - 20}+28*max(0\\,1-(t-{a})/0.22)" if m['first'] else f'{ZONE_TOP - 20}'
        fc.append(f"[{last}][c{i}]overlay=x=0:y='{y}':eval=frame:enable='between(t,{a},{b})'[o{i}]")
        last = f'o{i}'
    e = len(M) + 1
    fc.append(f"[{e}:v]format=yuv420p,setpts=PTS+{dur:.3f}/TB,fade=t=in:st={dur:.3f}:d=0.15[endc]")
    fc.append(f"[{last}][endc]overlay=enable='gte(t,{dur:.3f})':eof_action=pass,format=yuv420p[v]")
    fc.append(f"[0:a]apad=pad_dur={END_CARD},{LOUDNORM}[a]")
    out = f'../final/{NAME} - FINAL.mp4'
    cmd += ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', f'{total:.3f}',
            '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30000/1001',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
            '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('wrote', out)

def loudnorm_filter():
    r = subprocess.run(['ffmpeg', '-i', SRC, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    return (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
            f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")

if __name__ == '__main__':
    if sys.argv[1] == 'plan':
        json.dump(W, open('words.json', 'w'))
        print(captions(), 'caption lines;', len(plan_cards()), 'card states')
    else:
        LOUDNORM = loudnorm_filter()
        render()
