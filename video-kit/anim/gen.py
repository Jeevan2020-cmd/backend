"""Generate the animated overlay page (GSAP, transparent) in Jeevan's 'Face RESULT' paper-prop style.

python3 gen.py  -> index.html  (window.seekTo(t) renders time t; window.DURATION)
"""
import json, re, sys, os, subprocess, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); os.chdir(os.path.dirname(HERE))
import build  # words (W) re-timed to the current cut, cue()
W, cue = build.W, build.cue
os.chdir(HERE)

CUT = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                            '../roughcut.mov'], capture_output=True, text=True).stdout)
END = 1.8
DUR = CUT + END
SPEECH_END = W[-1]['b']

# ---------------- captions: navy pills, words pop, a few big emphasis words ----------------
BIG = {'behind', 'ahead', 'willingness', 'everybody', 'basics', 'must', 'winning', 'dm', 'guide'}
def cap_groups():
    groups, cur = [], []
    for w in W:
        cur.append(w)
        txt = ' '.join(x['w'] for x in cur)
        if len(cur) == 3 or re.search(r'[,.?!"]$', w['w']) or len(txt) > 14:
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        a = g[0]['a']
        b = groups[i + 1][0]['a'] if i + 1 < len(groups) else min(g[-1]['b'] + 0.4, CUT)
        b = min(b, g[-1]['b'] + 0.6)
        words = [re.sub(r'[",]', '', x['w']).rstrip('.').lower() for x in g]
        words = [x for x in words if x]
        if words and words[-1] == 'is' and False: pass
        big = [x for x in words if re.sub(r'\W', '', x) in BIG]
        if big:
            k = words.index(big[0]); small = ' '.join(words[:k] + words[k + 1:])
            inner = (f'<div class="csm">{html.escape(small)}</div>' if small else '') + \
                    f'<div class="cbig">{html.escape(big[0])}</div>'
        else:
            inner = f'<div class="cpl">{html.escape(" ".join(words))}</div>'
        out.append({'a': round(a, 3), 'b': round(b, 3), 'html': inner})
    return out

CAPS = cap_groups()

# ---------------- beats: props (HTML) + timeline (JS) ----------------
C = {}
def c(name, phrase, after=0.0, d=0.0):
    C[name] = round(cue(phrase, after) + d, 3); return C[name]

c('b1_in', 'Here\'s exactly', d=-0.05); c('b1_you', 'like you\'re behind'); c('b1_stamp', 'not what you think', d=0.25)
c('b1_out', 'You open LinkedIn', d=-0.25)
c('b2_in', 'You open LinkedIn'); c('p1', 'using AI'); c('p2', 'talking about AI'); c('p3', 'building stuff')
c('b2_out', 'And it can make', d=-0.1)
c('b3_in', 'How is everyone', d=-0.1); c('b3_l2', 'so far ahead'); c('b3_out', 'And see, what', d=0.1)
c('b4_in', 'you\'re not actually behind', d=-0.1); c('b4_not', 'not actually'); c('b4_out', 'all it is', d=-0.05)
c('b5_in', 'people have chose', d=-0.1); c('l1', 'chose to learn'); c('l2', 'and adapt'); c('l3', 'willingness to learn')
c('b5_out', 'And for a lot', d=0.3)
c('b6_in', 'that\'s why there\'s'); c('b6_gap', 'gap, and that gap'); c('b6_w', 'having that willingness')
c('b6_out', 'See, AI is gonna', d=0.1)
c('b7_in', 'force everybody', d=-0.1); c('b7_stamp', 'actually everybody', d=0.35); c('b7_out', 'And I\'m not talking', d=-0.1)
c('b8_in', 'And I\'m not talking'); c('x1', 'a developer'); c('x2', 'a coder'); c('x3', 'complex systems')
c('b8_out', 'the basics of understanding', d=-0.15)
c('b9_in', 'the basics of understanding'); c('k1', 'what it is'); c('k2', 'how it works,'); c('k3', 'how it works well')
c('k4', 'how it doesn\'t'); c('b9_out', 'This foundational', d=-0.15)
c('b10_in', 'This foundational'); c('blk1', 'knowledge is'); c('blk2', 'gonna become'); c('blk3', 'a must')
c('b10_stamp', 'for everybody'); c('b10_fall', 'fall behind'); c('b10_out', 'And here\'s the bit', d=-0.15)
c('b11_in', 'And here\'s the bit'); c('b11_l', 'Those people who'); c('b11_win', 'already winning'); c('b11_out', 'So don\'t fall', d=0.4)
c('b12_in', 'Drop me a DM', d=-0.1); c('b12_dm', 'and I\'ll send'); c('b12_used', 'that I used'); C['b12_out'] = round(CUT - 0.05, 3)
C['end'] = round(CUT, 3)

INK = '#1F3B8C'; RED = '#C8372D'
def sheet(id_, x, y, w, h, rot, inner, cls='sheet', tape=True):
    t = '<i class="tape"></i>' if tape else ''
    return (f'<div id="{id_}" class="prop" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<div class="pw" style="transform:rotate({rot}deg)"><div class="{cls}">{t}{inner}</div></div></div>')
def hand(id_, txt, x, y, size=46, color=INK, extra=''):
    return f'<div id="{id_}" class="hand hl" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};{extra}">{txt}</div>'
def mono(txt, x=18, y=18, size=22, color='#22252B'):
    return f'<div class="mono" style="position:absolute;left:{x}px;top:{y}px;font-size:{size}px;color:{color}">{txt}</div>'
def stamp(id_, txt, x, y, size=40):
    return f'<div id="{id_}" class="stamp" style="left:{x}px;top:{y}px;font-size:{size}px">{txt}</div>'
def tick(id_, x, y, color='#3E7B4E'):
    return (f'<svg class="ink" viewBox="0 0 40 40" style="left:{x}px;top:{y}px;width:40px;height:40px">'
            f'<path id="{id_}" d="M5 22 L16 33 L36 6" pathLength="1" style="stroke:{color};stroke-width:6"/></svg>')

L, R = 34, 806   # prop x for left / right side of his face
P = []
# B1 progress sheet (right)
P.append(sheet('b1', R, 380, 240, 330, 2,
    mono('PROGRESS') +
    hand('b1a', 'everyone', 18, 62, 44) + '<div class="bar" style="top:118px"><i id="b1ba" class="fill" style="background:#1E3052"></i></div>' +
    hand('b1b', 'you', 18, 156, 44) + '<div class="bar" style="top:212px"><i id="b1bb" class="fill" style="background:#C8372D"></i></div>' +
    stamp('b1s', 'NOT TRUE', 26, 250, 38)))
# B2 phone with feed (left)
posts = [('p1', 'built an AI agent!'), ('p2', 'how I use AI at work'), ('p3', 'my AI side project')]
feed = ''.join(f'<div id="{i}" class="post"><i class="av"></i><div class="pl"><i></i><i style="width:60%"></i></div>'
               f'<div class="hand pt">{t}</div><div class="lk">&#9829; {n}</div></div>'
               for (i, t), n in zip(posts, ['1.2k', '864', '2.4k']))
P.append(f'<div id="b2" class="prop" style="left:{L}px;top:330px;width:250px;height:440px"><div class="pw" style="transform:rotate(-3deg)">'
         f'<div class="phone"><div class="scr"><div class="mono fh">FEED</div><div id="feed" class="feed">{feed}</div></div></div></div></div>')
# B3 sticky question (right)
P.append(sheet('b3', R, 360, 240, 300, 3,
    mono('EVERYONE ELSE', 16, 18, 20) + hand('b3a', 'how is everyone', 14, 70, 44) + hand('b3b', 'so far ahead?!', 14, 130, 48, RED) +
    '<svg class="ink" viewBox="0 0 200 60" style="left:16px;top:200px;width:200px;height:60px">'
    '<path id="b3u" d="M4 30 C40 10 70 50 110 26 S170 20 196 34" pathLength="1" style="stroke:#C8372D;stroke-width:6"/></svg>',
    cls='stk', tape=False))
# B4 full-screen flip (navy) with paper card
P.append('<div id="b4" class="scene navy"><div class="sp">'
         '<div class="flc"><div class="mono fll">THE TRUTH</div>'
         '<div class="hand flt">you&rsquo;re <span id="b4n" class="ins">not</span> behind</div>'
         '<svg class="ink" viewBox="0 0 300 40" style="left:300px;top:250px;width:300px;height:40px">'
         '<path id="b4c" d="M10 28 L150 6 L290 28" pathLength="1" style="stroke:#C8372D;stroke-width:7"/></svg></div></div></div>')
# B5 notebook: they chose to (left)
P.append(sheet('b5', L, 340, 240, 380, -2,
    mono('THEY CHOSE TO:', 18, 22) + hand('l1', 'learn', 22, 84, 52) + tick('t1', 180, 92) +
    hand('l2', 'adapt', 22, 164, 52) + tick('t2', 180, 172) + hand('l3', 'be willing', 18, 248, 44, RED) + tick('t3', 192, 252),
    cls='sheet lined'))
# B6 the gap diagram (right)
P.append(sheet('b6', R, 360, 240, 340, 2,
    mono('THE GAP') +
    '<i class="post2" style="left:26px"></i><i class="post2" style="left:188px"></i>' +
    hand('b6t', 'them', 8, 60, 36) + hand('b6y', 'you', 178, 60, 36) +
    '<svg class="ink" viewBox="0 0 200 40" style="left:30px;top:150px;width:180px;height:40px">'
    '<path id="b6a" d="M6 20 H194 M180 8 L194 20 L180 32 M20 8 L6 20 L20 32" pathLength="1" style="stroke:#1F3B8C;stroke-width:5"/></svg>' +
    hand('b6w', '= willingness<br>to learn', 18, 214, 42, RED, 'line-height:.95')))
# B7 ticket (left)
P.append(f'<div id="b7" class="prop" style="left:{L}px;top:300px;width:250px;height:300px"><div class="pw" style="transform:rotate(-4deg)">'
         '<div class="tkt"><i class="tkn l"></i><i class="tkn r"></i><div class="mono tkh">ADMIT ALL</div>'
         '<div class="tkl">EVERY<br>BODY</div>' + stamp('b7s', 'NO EXCEPTIONS', 8, 168, 28) + '</div></div></div>')
# B8 you don't need (right)
P.append(sheet('b8', R, 350, 240, 360, 2,
    mono('DON&rsquo;T NEED:', 18, 18, 20) +
    ''.join(f'<div class="chr" style="top:{58 + i * 92}px">' + hand(f'x{i + 1}w', t, 4, 10, 44 if i < 2 else 36) +
            f'<b id="x{i + 1}m" class="chm">&#10007;</b></div>'
            for i, t in enumerate(['developer', 'coder', 'complex<br>systems']))))
# B9 just the basics (left notebook)
P.append(sheet('b9', L, 330, 240, 400, -2,
    mono('JUST THE BASICS:', 18, 22) +
    ''.join(hand(f'k{i + 1}w', t, 14, 80 + i * 76, 38) + tick(f'k{i + 1}t', 200, 86 + i * 76)
            for i, t in enumerate(['what it is', 'how it works', 'when it works', 'when it doesn\'t'])),
    cls='sheet lined'))
# B10 foundation blocks (right)
P.append(f'<div id="b10" class="prop" style="left:{R - 10}px;top:330px;width:260px;height:420px"><div class="pw">'
         '<i id="blk3" class="blk" style="top:150px;left:60px;width:140px">BASICS</i>'
         '<i id="blk2" class="blk" style="top:220px;left:30px;width:200px">KNOWLEDGE</i>'
         '<i id="blk1" class="blk" style="top:290px;left:0;width:260px">FOUNDATION</i>'
         + stamp('b10s', 'A MUST', 40, 40, 44) +
         hand('b10f', 'or fall behind &darr;', 0, 360, 40, RED) + '</div></div>')
# B11 sticky: the bit nobody tells you (left)
P.append(sheet('b11', L, 330, 250, 340, -3,
    mono('NOBODY TELLS YOU:', 16, 18, 19) + hand('b11a', 'people learning', 14, 70, 44) + hand('b11b', 'AI are already', 14, 124, 44) +
    hand('b11c', 'winning', 14, 182, 64, RED) +
    '<div id="b11s" class="star">&#9733;</div>', cls='stk', tape=False))
# B12 the guide booklet (right)
P.append(f'<div id="b12" class="prop" style="left:{R - 10}px;top:340px;width:250px;height:340px"><div class="pw" style="transform:rotate(3deg)">'
         '<div class="book"><div class="mono bkh">THE GUIDE</div><div class="bkt">AI<br>BASICS</div>'
         + hand('b12u', 'the one I used', 26, 282, 38, '#FFE2A0') + stamp('b12s', 'DM ME', 44, 196, 44) + '</div></div></div>')
# End card scene
P.append('<div id="endc" class="scene paperbg"><div class="sp">'
         '<div class="hand" style="position:absolute;left:0;right:0;top:760px;text-align:center;font-size:150px;color:#22252B">JSandhu AI</div>'
         '<svg class="ink" viewBox="0 0 600 40" style="left:240px;top:930px;width:600px;height:40px">'
         '<path id="endu" d="M6 26 C160 6 420 40 594 16" pathLength="1" style="stroke:#C8372D;stroke-width:9"/></svg>'
         '<div id="endt" class="mono" style="position:absolute;left:0;right:0;top:1010px;text-align:center;font-size:40px;color:#22252B">DM ME FOR THE GUIDE &rarr;</div>'
         '</div></div>')

caps_html = ''.join(f'<div id="c{i}" class="cap" style="top:1184px"><div class="cd">{c_["html"]}</div></div>' for i, c_ in enumerate(CAPS))

CSS = open('style.css').read()
JS = open('timeline.js').read()
page = f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="fonts.css"><script src="gsap.min.js"></script>
<style>{CSS}</style></head><body><div id="root">{''.join(P)}{caps_html}
<div id="fontwarm"><span class="hand">a</span><span class="mono">a</span><span style="font-family:Oswald">a</span><b>a</b></div></div>
<script>const C={json.dumps(C)}; const CAPS={json.dumps([{'a': x['a'], 'b': x['b']} for x in CAPS])}; window.DURATION={DUR:.3f};
{JS}</script></body></html>"""
open('index.html', 'w').write(page)
print('cut %.2fs, total %.2fs, %d captions' % (CUT, DUR, len(CAPS)))
