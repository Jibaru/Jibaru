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

def frame(w, h, body, style=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
<style>text{{fill:{TXT}}} .m{{fill:{MUTED}}} .d{{fill:{DIM}}} .t{{fill:{TEAL}}} .p{{fill:{PINK}}}{style}</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="{CARD}" stroke="{LINE}"/>
{body}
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

# ---------- header ----------
W = 840
bars = []
for i in range(24):
    x = 634 + i * 7.5
    dur = 0.6 + (i * 37 % 11) / 10
    delay = -(i * 53 % 17) / 10
    col = TEAL if i % 7 else PINK
    bars.append(f'<rect class="eq" x="{x}" y="58" width="5" height="70" rx="2.5" fill="{col}" '
                f'style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s"/>')
header = frame(W, 180, f'''
<text x="40" y="70" font-size="34" font-weight="700">Ignacio Rueda</text>
<text x="40" y="100" font-size="15" class="m">Software Engineer <tspan class="t">@ Clerk</tspan>  ·  Backend AI <tspan class="t">@ Crafter Station</tspan></text>
<text x="40" y="140" font-size="13" class="d">Go · TypeScript · cloud · developer tools  —  Lima, PE</text>
<rect x="40" y="152" width="8" height="2" fill="{TEAL}"><animate attributeName="width" values="8;180;8" dur="6s" repeatCount="indefinite"/></rect>
{''.join(bars)}
<text x="634" y="150" font-size="11" class="d">jibaru.dev</text>
''', f''' .eq{{transform-box:fill-box;transform-origin:50% 100%;animation-name:eq;animation-iteration-count:infinite;animation-direction:alternate;animation-timing-function:ease-in-out}}
@keyframes eq{{from{{transform:scaleY(.12)}}to{{transform:scaleY(1)}}}}''')
save("header.svg", header)

# ---------- rhythm game ----------
T = 8.0                      # loop length (s)
TRAVEL = 1.3                 # time a note takes to reach the hit line
LANES = 4
LX, LW, TOP, HIT = 48, 58, 22, 214
chart = [(1.4,0),(1.75,1),(2.1,2),(2.45,3),(2.8,1),(3.15,2),(3.5,0),(3.5,3),(3.85,1),(4.2,2),
         (4.55,0),(4.9,3),(5.25,1),(5.6,2),(5.95,0),(5.95,3),(6.3,2),(6.65,1),(7.0,0),(7.0,3)]
css, notes, flashes = [], [], []
pct = lambda t: f"{max(0, min(100, t / T * 100)):.3f}%"
for i, (t, lane) in enumerate(chart):
    a = t - TRAVEL
    css.append(f"@keyframes n{i}{{0%,{pct(a-0.01)}{{transform:translateY(0);opacity:0}}"
               f"{pct(a)}{{transform:translateY(0);opacity:1}}"
               f"{pct(t)}{{transform:translateY({HIT-TOP}px);opacity:1}}"
               f"{pct(t+0.08)}{{transform:translateY({HIT-TOP+6}px);opacity:0}}100%{{opacity:0}}}}"
               f".n{i}{{animation:n{i} {T}s linear infinite}}")
    cx = LX + lane * LW + LW / 2
    col = TEAL if lane in (0, 3) else PINK
    notes.append(f'<rect class="n{i}" x="{cx-22}" y="{TOP-5}" width="44" height="10" rx="5" fill="{col}"/>')
    css.append(f"@keyframes f{i}{{0%,{pct(t-0.01)},{pct(t+0.25)},100%{{opacity:0}}{pct(t)}{{opacity:.9}}}}"
               f".f{i}{{animation:f{i} {T}s linear infinite}}")
    flashes.append(f'<rect class="f{i}" x="{cx-26}" y="{HIT-12}" width="52" height="24" rx="8" fill="{col}" opacity="0" filter="url(#glow)"/>')

# combo counter + judgement: one text per hit, visible until the next one
hits = sorted({t for t, _ in chart})
combo_txt, judge = [], []
count = 0
for j, t in enumerate(hits):
    count += sum(1 for tt, _ in chart if tt == t)
    end = hits[j + 1] if j + 1 < len(hits) else T - 0.4
    css.append(f"@keyframes c{j}{{0%,{pct(t-0.001)},{pct(end)},100%{{opacity:0}}{pct(t)},{pct(end-0.001)}{{opacity:1}}}}"
               f".c{j}{{animation:c{j} {T}s steps(1) infinite;opacity:0}}")
    combo_txt.append(f'<text class="c{j}" x="560" y="150" font-size="44" font-weight="700" text-anchor="middle">{count}</text>')
    css.append(f"@keyframes j{j}{{0%,{pct(t-0.001)},{pct(t+0.3)},100%{{opacity:0;transform:translateY(0)}}"
               f"{pct(t)}{{opacity:1;transform:translateY(0)}}{pct(t+0.29)}{{opacity:.6;transform:translateY(-6px)}}}}"
               f".j{j}{{animation:j{j} {T}s linear infinite;opacity:0}}")
    judge.append(f'<text class="j{j} t" x="{LX + 2*LW}" y="{HIT-26}" font-size="13" font-weight="700" text-anchor="middle">PERFECT</text>')

lanes = "".join(
    f'<rect x="{LX + i*LW + 1}" y="{TOP-10}" width="{LW-2}" height="{HIT-TOP+36}" fill="{BG}" opacity=".7"/>'
    f'<rect x="{LX + i*LW + LW/2 - 22}" y="{HIT-5}" width="44" height="10" rx="5" fill="none" stroke="{DIM}" stroke-width="1.5"/>'
    f'<text x="{LX + i*LW + LW/2}" y="{HIT+34}" font-size="11" text-anchor="middle" class="d">{"DFJK"[i]}</text>'
    for i in range(LANES))
rhythm = frame(W, 270, f'''
<defs><filter id="glow" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="5"/></filter></defs>
{lanes}
<line x1="{LX}" y1="{HIT}" x2="{LX + LANES*LW}" y2="{HIT}" stroke="{LINE}" stroke-width="1"/>
{''.join(flashes)}{''.join(notes)}{''.join(judge)}
<text x="340" y="52" font-size="11" class="d" letter-spacing="2">NOW PLAYING</text>
<text x="340" y="80" font-size="20" font-weight="700">ship_it_to_prod.vsqx</text>
<text x="340" y="102" font-size="13" class="m">jibaru feat. <tspan class="t">01</tspan>  ·  139 BPM  ·  ★★★★☆</text>
<text x="560" y="182" font-size="11" text-anchor="middle" class="d" letter-spacing="3">COMBO</text>
{''.join(combo_txt)}
<rect x="340" y="214" width="452" height="4" rx="2" fill="{LINE}"/>
<rect x="340" y="214" width="0" height="4" rx="2" fill="{TEAL}"><animate attributeName="width" values="0;452" dur="{T}s" repeatCount="indefinite"/></rect>
<text x="340" y="240" font-size="11" class="d">00:39</text><text x="792" y="240" font-size="11" class="d" text-anchor="end">03:39</text>
<text x="792" y="52" font-size="11" class="p" text-anchor="end" letter-spacing="2">♪ RHYTHM MODE</text>
''', "\n".join(css))
save("rhythm.svg", rhythm)

# ---------- stack ----------
stack = ["go", "typescript", "nextdotjs", "react", "docker", "mongodb", "mysql", "redis", "php", "googlegemini", "claude", "clerk"]
icons = "".join(brand_icon(icon_path(s), 40 + i * 36, 50) for i, s in enumerate(stack))
save("stack.svg", frame(W, 92, f'''
{line_icon("code", 40, 18, 16)}<text x="64" y="31" font-size="11" class="d" letter-spacing="2">STACK</text>
{icons}
<text x="800" y="31" font-size="11" class="d" text-anchor="end">aws · kinesis · sqs · lambda · grpc</text>'''))

# ---------- two-column cards ----------
CW = 412
def list_card(name, icon, title, rows, h):
    body = [line_icon(icon, 28, 22, 16), f'<text x="52" y="35" font-size="11" class="d" letter-spacing="2">{title}</text>']
    y = 70
    for main, sub, tag in rows:
        body.append(f'<circle cx="34" cy="{y-4}" r="3" fill="{TEAL}"/>')
        body.append(f'<text x="48" y="{y}" font-size="13.5" font-weight="600">{esc(main)}</text>')
        if tag: body.append(f'<text x="{CW-28}" y="{y}" font-size="11" text-anchor="end" class="p">{esc(tag)}</text>')
        body.append(f'<text x="48" y="{y+19}" font-size="11.5" class="m">{esc(sub)}</text>')
        y += 46
    save(name, frame(CW, h, "".join(body)))

list_card("now.svg", "now", "NOW", [
    ("Software Engineer · Clerk", "core APIs & SDKs, built Application Logs", "2026"),
    ("Backend AI · Crafter Station", "githunter, hackathons, community events", "2025"),
    ("Go Engineer · Globant (Disney)", "10+ Go Lambdas, real-time AWS pipelines", "2024"),
], 210)
list_card("wins.svg", "trophy", "WINS", [
    ("Gemini CLI Desktop Challenge", "winner with gemiwin", "1st"),
    ("Globant AI-Challenge Peru", "AI DB-Query Helper", "2nd"),
    ("Cubepath x midudev Hackathon", "finalist with meet.up", "top"),
], 210)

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
<defs><clipPath id="c"><rect x="10" y="10" width="{PW-20}" height="{(PW-20)*9/16:.1f}" rx="4"/></clipPath></defs>
<g transform="translate({dx} {dy})"><g class="card">
<rect x="3" y="6" width="{PW}" height="{PH}" rx="6" fill="{TXT}" opacity=".08"/>
<rect x=".5" y=".5" width="{PW-1}" height="{PH-1}" rx="6" fill="{CARD}" stroke="{LINE}"/>
<image href="data:image/jpeg;base64,{b64}" x="10" y="10" width="{PW-20}" height="{(PW-20)*9/16:.1f}" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice"/>
<circle cx="{cx}" cy="{10+(PW-20)*9/32:.1f}" r="15" fill="{CARD}" opacity=".9"/>
<path d="M{cx-4} {10+(PW-20)*9/32-7:.1f}l11 7-11 7z" fill="{PINK}"/>
<text x="12" y="{PH-38}" font-size="13" font-weight="700">{esc(title)}</text>
<text x="12" y="{PH-19}" font-size="10.5" class="m">{esc(cap)}</text>
<rect x="{cx-26}" y="-7" width="52" height="16" rx="2" fill="{tape}" opacity=".55" transform="rotate({-rot*1.5:.1f} {cx} 0)"/>
</g></g></svg>'''
    save(f"v{i+1}.svg", svg)

# ---------- talks ----------
talks = [
    ("Parallel YouTube processing with Go + ADK", "Road to DevFest · GDG Bogotá", "OCT 26"),
    ("Add auth to your app in < 10 min", "The Next Craft · Crafter Station", "AUG 26"),
    ("How the backend evolves in a startup", "Tech Leaders · UTEC Lima", "JUN 26"),
]
body = [line_icon("mic", 28, 22, 16), '<text x="52" y="35" font-size="11" class="d" letter-spacing="2">TALKS</text>']
for i, (t, w, d) in enumerate(talks):
    y = 68 + i * 30
    body += [f'<text x="28" y="{y}" font-size="11" class="p">{d}</text>',
             f'<text x="100" y="{y}" font-size="13" font-weight="600">{esc(t)}</text>',
             f'<text x="812" y="{y}" font-size="11.5" class="m" text-anchor="end">{esc(w)}</text>']
save("talks.svg", frame(W, 150, "".join(body)))

# ---------- social buttons ----------
LINKEDIN = "M4 3h16a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zm2.5 7v8h2.6v-8zm1.3-4a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zM11 10v8h2.6v-4.2c0-1.1.4-1.9 1.5-1.9s1.4.9 1.4 2V18H19v-4.8c0-2.4-1.3-3.4-3-3.4-1.3 0-2.1.7-2.4 1.3V10z"
GLOBE = None
for slug in ["web", "linkedin", "x", "youtube", "instagram", "codechef", "stackoverflow"]:
    if slug == "web":
        ic = line_icon("globe", 12, 12, 20)
    else:
        ic = brand_icon(LINKEDIN if slug == "linkedin" else icon_path(slug), 12, 12, 20)
    save(f"s-{slug}.svg", frame(44, 44, ic))
print("ok")
