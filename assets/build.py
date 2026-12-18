"""Generates the profile README SVG assets. Usage: python3 build.py <out_dir>"""
import re, sys, urllib.request, pathlib

OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)

BG, CARD, LINE = "#e6f4f2", "#fbfefd", "#cfe3e0"
TXT, MUTED, DIM = "#13292b", "#557073", "#8aa3a5"
TEAL, PINK = "#1fa99e", "#e12885"
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

def icon_path(slug):
    svg = urllib.request.urlopen(urllib.request.Request(f"https://cdn.simpleicons.org/{slug}", headers={"User-Agent": "curl/8"})).read().decode()
    return re.search(r'<path d="([^"]+)"', svg).group(1)

import random
rnd = random.Random(39)

def frame(w, h, body, style="", tilt=0, tape=None, lit=0.0, avoid=(), pad=None, cap=None, photo="#eef7f6", grid=True):
    """Card on a dot grid. With `cap` it becomes a polaroid: white frame, tinted photo, caption strip."""
    squares = []
    for gx in range(w // 14):
        for gy in range(h // 14):
            x, y = 7 + gx * 14, 7 + gy * 14
            if any(a <= x <= c and b <= y <= d for a, b, c, d in avoid) or rnd.random() >= lit:
                continue
            col = PINK if rnd.random() < 0.25 else TEAL
            squares.append(f'<rect class="lit" x="{x-5}" y="{y-5}" width="10" height="10" rx="2.5" fill="{col}" '
                           f'style="animation-delay:{-rnd.random()*6:.2f}s;animation-duration:{4+rnd.random()*4:.1f}s"/>')
    m, ch = (12, 42) if cap else (0, 0)
    ow, oh = w + 2 * m, h + m + ch if cap else h
    pad = (34 if cap else 18 if (tilt or tape) else 0) if pad is None else pad
    shadow = f'<rect x="4" y="8" width="{ow}" height="{oh}" rx="{8 if cap else 14}" fill="{TXT}" opacity=".08"/>' if pad else ""
    tape_el = ""
    if tape and cap:
        tape_el = (f'<rect x="-22" y="-9" width="84" height="20" rx="2" fill="{tape}" opacity=".6" transform="rotate(-32 20 0)"/>'
                   f'<rect x="{ow-62}" y="-9" width="84" height="20" rx="2" fill="{tape}" opacity=".6" transform="rotate(32 {ow-20} 0)"/>')
    elif tape:
        tape_el = f'<rect x="{w/2-34}" y="-9" width="68" height="18" rx="2" fill="{tape}" opacity=".55" transform="rotate({-tilt*3:.1f} {w/2} 0)"/>'
    if cap:
        card = (f'<rect x=".5" y=".5" width="{ow-1}" height="{oh-1}" rx="8" fill="{CARD}" stroke="{LINE}"/>'
                f'<rect x="{m}" y="{m}" width="{w}" height="{h}" rx="5" fill="{photo}"/>'
                + (f'<rect x="{m}" y="{m}" width="{w}" height="{h}" rx="5" fill="url(#dg)"/>' if grid else
                   f'<rect x="{m}" y="{m}" width="{w}" height="{h}" rx="5" fill="url(#scan)"/>'
                   f'<rect x="{m}" y="{m}" width="{w}" height="{h}" rx="5" fill="url(#vig)"/>')
                + f'<text x="{m+4}" y="{oh-16}" font-size="12" class="m">{cap[0]}</text>'
                f'<text x="{ow-m-4}" y="{oh-16}" font-size="11" class="d" text-anchor="end">{cap[1]}</text>')
    else:
        card = (f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>'
                f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="url(#dg)"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{ow+2*pad}" height="{oh+2*pad}" viewBox="0 0 {ow+2*pad} {oh+2*pad}" font-family="{FONT}">
<style>text{{fill:{TXT}}} .m{{fill:{MUTED}}} .d{{fill:{DIM}}} .t{{fill:{TEAL}}} .p{{fill:{PINK}}}
.lit{{opacity:0;animation-name:tw;animation-iteration-count:infinite;animation-timing-function:ease-in-out}}
@keyframes tw{{0%,100%{{opacity:0}}40%,60%{{opacity:.85}}}}{style}</style>
<defs><pattern id="dg" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="1.4" fill="{LINE}"/></pattern>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.2" fill="#ffffff" opacity=".035"/></pattern>
<radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#000" stop-opacity=".45"/></radialGradient></defs>
<g transform="translate({pad} {pad}) rotate({tilt} {ow/2} {oh/2})">{shadow}{card}
<g transform="translate({m} {m})">{''.join(squares)}
{body}</g>
{tape_el}</g>
</svg>'''

def save(name, svg): (OUT / name).write_text(svg)

# Monoline section icons: 24x24 grid, 1.6 stroke, round caps.
LINE_ICONS = {
    "now":    '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 12h18"/>',
    "trophy": '<path d="M8 4h8v5a4 4 0 0 1-8 0zM8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8 20h8M10 17h4"/>',
    "mic":    '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    "code":   '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "globe":  '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
    "star":'<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.8l-5.2 2.8 1-5.8-4.3-4.1 5.9-.9z"/>',
}
def line_icon(name, x, y, s=18, color=TEAL):
    k = s / 24
    return (f'<g transform="translate({x} {y}) scale({k})" fill="none" stroke="{color}" '
            f'stroke-width="{1.6/k*0.75:.2f}" stroke-linecap="round" stroke-linejoin="round">{LINE_ICONS[name]}</g>')

def brand_icon(path, x, y, s=18, color=TEAL):
    return f'<path transform="translate({x} {y}) scale({s/24})" fill="{color}" d="{path}"/>'

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

W = 840

# ---------- header ----------
header = frame(W, 200, f'''
<text x="40" y="56" font-size="13" class="d"><tspan class="t">$</tspan> whoami</text>
<text x="40" y="102" font-size="40" font-weight="800" textLength="312" lengthAdjust="spacingAndGlyphs">Ignacio Rueda</text>
<rect class="cur" x="362" y="72" width="18" height="34" rx="2" fill="{TEAL}"/>
<text x="40" y="138" font-size="14.5" class="m">Software Engineer <tspan class="t">@ Clerk</tspan>  ·  Backend AI <tspan class="t">@ Crafter Station</tspan></text>
<text x="40" y="166" font-size="12.5" class="d">a builder who trusts in AI  ·  Lima, PE</text>
<rect class="ring" x="618" y="74" width="164" height="44" rx="22" fill="none" stroke="{TEAL}" stroke-width="2"/>
<rect x="618" y="74" width="164" height="44" rx="22" fill="{TEAL}"/>
<text x="700" y="102" font-size="15" font-weight="700" text-anchor="middle" style="fill:#fff">portfolio ↗</text>
<rect x="636" y="130" width="128" height="22" rx="11" fill="{CARD}"/>
<text x="700" y="145" font-size="11" text-anchor="middle" class="m">about · talks · wins</text>
''', f''' .cur{{animation:blink 1.1s steps(1) infinite}} @keyframes blink{{50%{{opacity:0}}}}
.ring{{transform-box:fill-box;transform-origin:50% 50%;animation:ring 2.4s ease-out infinite}}
@keyframes ring{{from{{transform:scale(1);opacity:.6}}to{{transform:scale(1.18,1.5);opacity:0}}}}''',
    tilt=-1.4, tape=TEAL, lit=0.1, cap=("fig. 01 — whoami", "jibaru.dev ↗"), avoid=[(0, 0, 600, 200), (606, 62, 796, 160)])
save("header.svg", header)

# ---------- stack invaders ----------
G = "#4fd6cb"  # arcade-screen teal, brighter so logos pop on the dark CRT
CUSTOM = {  # monochrome glyphs (24x24) for logos simple-icons doesn't ship
    "aws": f'<text x="12" y="13" font-size="10.5" font-weight="800" text-anchor="middle" style="fill:{G}" font-family="Arial,Helvetica,sans-serif">aws</text>'
           f'<path d="M3.5 16.5q8.5 4.5 17 0M17.5 15.2l3 1.3-1.6 2.8" fill="none" stroke="{G}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
    "kinesis": f'<path d="M2 7c3.3-3 6.7 3 10 0s6.7 3 10 0M2 12c3.3-3 6.7 3 10 0s6.7 3 10 0M2 17c3.3-3 6.7 3 10 0s6.7 3 10 0" fill="none" stroke="{G}" stroke-width="2.6" stroke-linecap="round"/>',
    "sqs": f'<rect x="1.5" y="6" width="5.5" height="12" rx="1.5" fill="{G}"/><rect x="9.25" y="6" width="5.5" height="12" rx="1.5" fill="{G}" opacity=".7"/>'
           f'<rect x="17" y="6" width="5.5" height="12" rx="1.5" fill="none" stroke="{G}" stroke-width="1.6"/>',
    "grpc": f'<text x="12" y="15.5" font-size="9.5" font-weight="800" text-anchor="middle" style="fill:{G}" font-family="Arial,Helvetica,sans-serif">gRPC</text>',
}
STACK = ["go", "typescript", "nextdotjs", "react", "docker", "aws", "kinesis", "sqs",
         "grpc", "mongodb", "mysql", "redis", "php", "googlegemini", "claude", "clerk"]
GH, T, S = 250, 9.0, 30
cols = [150 + c * 77 for c in range(8)]
rows = [80, 132]
pct = lambda t: f"{(t % T) / T * 100:.3f}%"
css, inv = [], []
shots = [(1, 2), (0, 6), (1, 4), (0, 1), (1, 7), (0, 3), (1, 0), (0, 5), (1, 5)]
hit_at = {}
for k, (r, c) in enumerate(shots):
    hit_at[(r, c)] = 0.5 + k * 1.0 + 0.22
for i, slug in enumerate(STACK):
    r, c = divmod(i, 8)
    x, y = cols[c], rows[r]
    glyph = CUSTOM.get(slug) or f'<path fill="{G}" d="{icon_path(slug)}"/>'
    hit = ""
    if (r, c) in hit_at:
        th = hit_at[(r, c)]
        css.append(f"@keyframes h{i}{{0%,{pct(th-0.01)}{{opacity:1;transform:scale(1)}}{pct(th)}{{opacity:0;transform:scale(1.5)}}"
                   f"{pct(th+0.9)}{{opacity:0;transform:scale(.2)}}{pct(th+1.15)}{{opacity:1;transform:scale(1)}}100%{{opacity:1}}}}"
                   f".h{i}{{transform-box:fill-box;transform-origin:50% 50%;animation:h{i} {T}s linear infinite}}")
        css.append(f"@keyframes b{i}{{0%,{pct(th-0.01)},{pct(th+0.4)},100%{{opacity:0;transform:scale(.2)}}{pct(th)}{{opacity:1;transform:scale(.3)}}"
                   f"{pct(th+0.39)}{{opacity:0;transform:scale(1.4)}}}}"
                   f".b{i}{{transform-box:fill-box;transform-origin:50% 50%;opacity:0;animation:b{i} {T}s ease-out infinite}}"
                   f"@keyframes s{i}{{0%,{pct(th-0.01)},{pct(th+0.7)},100%{{opacity:0;transform:translateY(0)}}{pct(th)}{{opacity:1;transform:translateY(0)}}"
                   f"{pct(th+0.69)}{{opacity:0;transform:translateY(-18px)}}}}.s{i}{{opacity:0;animation:s{i} {T}s ease-out infinite}}")
        hit = (f'<circle class="b{i}" cx="{x}" cy="{y}" r="20" fill="none" stroke="{PINK}" stroke-width="2.5"/>'
               f'<text class="s{i} p" x="{x+18}" y="{y-14}" font-size="11" font-weight="700">+39</text>')
    inv.append(f'<g class="bob" style="animation-delay:{-c*0.18:.2f}s"><g class="h{i}">'
               f'<g transform="translate({x-S/2} {y-S/2}) scale({S/24})">{glyph}</g></g></g>{hit}')

# ship glides to each target, pauses, fires
kf = []
for k, (r, c) in enumerate(shots):
    t = 0.5 + k
    kf.append(f"{pct(t-0.3)},{pct(t+0.05)}{{transform:translateX({cols[c]}px)}}")
first = cols[shots[0][1]]
css.append(f"@keyframes ship{{0%{{transform:translateX({first}px)}}{''.join(kf)}100%{{transform:translateX({first}px)}}}}"
           f".ship{{animation:ship {T}s ease-in-out infinite}}")
lasers = []
for k, (r, c) in enumerate(shots):
    t = 0.5 + k
    y0, y1 = 206, rows[r] + 12
    css.append(f"@keyframes l{k}{{0%,{pct(t-0.01)},{pct(t+0.23)},100%{{opacity:0;transform:translateY(0)}}{pct(t)}{{opacity:1;transform:translateY(0)}}"
               f"{pct(t+0.22)}{{opacity:1;transform:translateY({y1-y0}px)}}}}.l{k}{{opacity:0;animation:l{k} {T}s linear infinite}}")
    lasers.append(f'<rect class="l{k}" x="{cols[c]-1.5}" y="{y0-14}" width="3" height="14" rx="1.5" fill="{PINK}"/>')

stars = "".join(f'<circle class="star" cx="{rnd.randint(20, 820)}" cy="{rnd.randint(44, 236)}" r="{rnd.choice([.8, 1, 1.3])}" fill="#cfe3e0" '
                f'style="animation-delay:{-rnd.random()*3:.2f}s"/>' for _ in range(40))
ship = (f'<g class="ship"><g transform="translate(0 214)">'
        f'<path d="M-15 9h30v-6h-5v-4h-5v-7h-10v7h-5v4h-5z" fill="{G}"/>'
        f'<rect x="-2" y="-12" width="4" height="6" fill="{PINK}"/></g></g>')
stack = frame(W, GH, f'''
{stars}
{line_icon("code", 28, 20, 16, G)}<text x="52" y="33" font-size="11" class="d" letter-spacing="2">STACK INVADERS</text>
<text x="812" y="33" font-size="11" class="d" text-anchor="end" letter-spacing="2">HI-SCORE <tspan class="t">039390</tspan></text>
{''.join(inv)}{''.join(lasers)}{ship}
<line x1="28" y1="{GH-14}" x2="{W-28}" y2="{GH-14}" stroke="#2a3d44" stroke-dasharray="2 5"/>
''', f''' .star{{animation:tw2 2.6s ease-in-out infinite alternate}} @keyframes tw2{{from{{opacity:.15}}to{{opacity:.8}}}}
.bob{{animation:bob 1.6s ease-in-out infinite alternate}} @keyframes bob{{from{{transform:translateY(-3px)}}to{{transform:translateY(3px)}}}}
''' + "\n".join(css),
    tilt=1.1, tape=PINK, lit=0.0, cap=("fig. 02 — stack invaders", "insert coin ▸"), photo="#0e1a1f", grid=False, avoid=[(0, 0, 840, 44), (120, 52, 720, 160), (100, 180, 740, 250)])
save("stack.svg", stack)

# ---------- video gallery: scattered polaroids ----------
import base64
VIDEOS = [  # (youtube id, title, caption, rotation, dx, dy, tape color)
    ("6h_7gzUso1I", "IA Hackatón 2025", "el mayor evento tech del Perú", -4, 10, 18, TEAL),
    ("Z7_gMHvuBEg", "Charla en la UTEC", "Tech Leaders 2026", 3, 26, 12, PINK),
    ("vN_mVyPbiVU", "OpenAI Build Week", "hosteamos el evento en Lima", -2, 14, 26, TEAL),
    ("7FsoogoVzQY", "v0: Zero to Agent", "vlog · Lima", 2.5, 24, 22, PINK),
    ("qk8JgrPiKa4", "Café Cursor Lima", "Cursor patrocinó el evento", -3.5, 12, 12, TEAL),
    ("I6-iZwVivGc", "Tallercito", "nuevos amigos y comida japonesa", 4, 22, 16, PINK),
]
PW, PH = 230, 190  # polaroid size
for i, (vid, title, cap, rot, dx, dy, tape) in enumerate(VIDEOS):
    req = urllib.request.Request(f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", headers={"User-Agent": "curl/8"})
    b64 = base64.b64encode(urllib.request.urlopen(req).read()).decode()
    cx, cy = PW / 2, PH / 2
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="276" height="244" viewBox="0 0 276 244" font-family="{FONT}">
<style>text{{fill:{TXT}}} .m{{fill:{MUTED}}}
.card{{transform-box:fill-box;transform-origin:50% 50%;animation:sway 7s ease-in-out {-i*1.3:.1f}s infinite alternate}}
@keyframes sway{{from{{transform:rotate({rot}deg) translateY(0)}}to{{transform:rotate({rot*0.55:.2f}deg) translateY(-4px)}}}}</style>
<defs><pattern id="dg" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="1.4" fill="{LINE}"/></pattern><clipPath id="c"><rect x="10" y="10" width="{PW-20}" height="{(PW-20)*9/16:.1f}" rx="4"/></clipPath></defs>
<g transform="translate({dx} {dy})"><g class="card">
<rect x="3" y="6" width="{PW}" height="{PH}" rx="6" fill="{TXT}" opacity=".08"/>
<rect x=".5" y=".5" width="{PW-1}" height="{PH-1}" rx="6" fill="{CARD}" stroke="{LINE}"/><rect x="1" y="1" width="{PW-2}" height="{PH-2}" rx="5" fill="url(#dg)"/>
<image href="data:image/jpeg;base64,{b64}" x="10" y="10" width="{PW-20}" height="{(PW-20)*9/16:.1f}" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice"/>
<circle cx="{cx}" cy="{10+(PW-20)*9/32:.1f}" r="15" fill="{CARD}" opacity=".9"/>
<path d="M{cx-4} {10+(PW-20)*9/32-7:.1f}l11 7-11 7z" fill="{PINK}"/>
<text x="12" y="{PH-38}" font-size="13" font-weight="700">{esc(title)}</text>
<text x="12" y="{PH-19}" font-size="10.5" class="m">{esc(cap)}</text>
<rect x="{cx-26}" y="-7" width="52" height="16" rx="2" fill="{tape}" opacity=".55" transform="rotate({-rot*1.5:.1f} {cx} 0)"/>
</g></g></svg>'''
    save(f"v{i+1}.svg", svg)

# ---------- social buttons ----------
LINKEDIN = "M4 3h16a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zm2.5 7v8h2.6v-8zm1.3-4a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zM11 10v8h2.6v-4.2c0-1.1.4-1.9 1.5-1.9s1.4.9 1.4 2V18H19v-4.8c0-2.4-1.3-3.4-3-3.4-1.3 0-2.1.7-2.4 1.3V10z"
for n, slug in enumerate(["web", "linkedin", "x", "youtube", "instagram", "codechef", "stackoverflow"]):
    if slug == "web":
        ic = line_icon("globe", 12, 12, 20)
    else:
        ic = brand_icon(LINKEDIN if slug == "linkedin" else icon_path(slug), 12, 12, 20)
    save(f"s-{slug}.svg", frame(44, 44, ic, tilt=(-5, 4, -3, 5, -4, 3, -5)[n], pad=6))
print("ok")
