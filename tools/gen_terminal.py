"""Genera assets/terminal.svg: un panel de terminal monocromo para el perfil.

Estilo "aura": negro, líneas blancas finas, árbol de raíces generativo,
comandos que se escriben con un teclado fantasma que se ilumina y una mano
en esqueleto encima. Las estadísticas se leen de la API de GitHub; la Action
lo regenera cada día. Si no hay datos, muestra un guion en vez de inventarlos.

Uso: python tools/gen_terminal.py [salida.svg]
Variables: GITHUB_TOKEN (opcional, para contribuciones), GH_USER.
"""
import json
import math
import os
import random
import sys
import urllib.request
from datetime import date

USER = os.environ.get("GH_USER", "AdrianGL100-ux")
OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/terminal.svg"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

# ───────── datos reales ─────────
def api(url, body=None):
    headers = {"User-Agent": "profile-svg", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

stats = {"repos": None, "stars": None, "followers": None, "contribs": None, "langs": []}
try:
    u = api(f"https://api.github.com/users/{USER}")
    stats["repos"] = u.get("public_repos")
    stats["followers"] = u.get("followers")
    repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100")
    stats["stars"] = sum(r.get("stargazers_count", 0) for r in repos if not r.get("fork"))
    langs = {}
    for r in repos:
        if r.get("language") and not r.get("fork"):
            langs[r["language"]] = langs.get(r["language"], 0) + 1
    stats["langs"] = sorted(langs, key=langs.get, reverse=True)[:3]
except Exception as e:  # sin red: el SVG se genera igual con guiones
    print("aviso: no se pudieron leer las estadísticas:", e)
if TOKEN:
    try:
        q = {"query": "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}", "variables": {"u": USER}}
        res = api("https://api.github.com/graphql", q)
        stats["contribs"] = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception as e:
        print("aviso: sin contribuciones:", e)

fmt = lambda v: "—" if v is None else str(v)

# ───────── lienzo ─────────
W, H = 880, 790
FG, MID, DIM, FAINT, BG = "#f2f2f2", "#9b9b9b", "#5a5a5a", "#262626", "#000000"
CW = 7.8          # ancho de carácter fijo: cada letra se coloca a mano
FS = 13
els, css = [], []
rnd = random.Random(42)

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def text(x, y, s, cls="", fill=None, anchor=None, size=None):
    attrs = f'x="{x:.1f}" y="{y:.1f}"'
    if cls:
        attrs += f' class="{cls}"'
    if fill:
        attrs += f' fill="{fill}"'
    if anchor:
        attrs += f' text-anchor="{anchor}"'
    if size:
        attrs += f' font-size="{size}"'
    return f"<text {attrs}>{esc(s)}</text>"

def mono_line(x, y, s, cls="", fill=None):
    # posiciones x explícitas por carácter: alineado igual con cualquier fuente monoespaciada
    xs = " ".join(f"{x + i * CW:.1f}" for i in range(len(s)))
    f = f' fill="{fill}"' if fill else ""
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{xs}" y="{y:.1f}"{c}{f}>{esc(s)}</text>'

def appear(t, dur=0.25):
    # aparición única (no se repite): opacity 0 → 1 a los t segundos
    return f'style="animation: in {dur}s cubic-bezier(.22,1,.36,1) {t:.2f}s both"'

# fondo + marco
els.append(f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>')
els.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="none" stroke="{FAINT}"/>')
# cabecera
els.append(f'<rect x="28" y="22" width="22" height="22" rx="3" fill="{FG}"/>')
els.append(text(39, 37, "AG", fill=BG, anchor="middle", size=10) .replace("<text", '<text font-weight="700" class="m"'))
els.append(text(60, 37, "adrian.dev", cls="m", fill=MID, size=12))
els.append(text(W - 28, 37, "github ↗", cls="m", fill=MID, anchor="end", size=12))

# ───────── árbol de raíces generativo ─────────
TX, TY, TW, TH = 28, 58, 520, 196
els.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="6" fill="none" stroke="{FAINT}"/>')
els.append(text(TX + 12, TY + 18, f"fish ~ · {USER.lower()}", cls="m", fill=DIM, size=11))
els.append(text(TX + TW - 12, TY + 18, "seed 42", cls="m", fill=DIM, anchor="end", size=11))
# regla inferior
for i in range(9):
    x = TX + 30 + i * (TW - 60) / 8
    els.append(f'<line x1="{x:.1f}" y1="{TY+TH-22}" x2="{x:.1f}" y2="{TY+TH-17}" stroke="{DIM}"/>')
    els.append(text(x, TY + TH - 6, str(i + 1), cls="m", fill=DIM, anchor="middle", size=9))

segs = []
def grow(x, y, ang, length, depth, t0):
    if depth == 0 or length < 3:
        return
    # rama con pequeñas curvas
    pts = [(x, y)]
    cx, cy, a = x, y, ang
    steps = 4
    for _ in range(steps):
        a += rnd.uniform(-0.25, 0.25)
        cx += math.cos(a) * length / steps
        cy += math.sin(a) * length / steps
        pts.append((cx, cy))
    if cy > TY + TH - 30 or cy < TY + 34 or cx < TX + 20 or cx > TX + TW - 20:
        return
    segs.append((pts, depth, t0))
    n = 2 if depth > 4 else rnd.choice([1, 1, 2])
    for k in range(n):
        spread = rnd.uniform(0.25, 0.7) * (1 if k % 2 else -1)
        grow(cx, cy, a + spread, length * rnd.uniform(0.68, 0.82), depth - 1, t0 + 0.22)

ROOT_X, ROOT_Y = TX + TW * 0.46, TY + 40
for k, ang in enumerate([math.pi / 2 - 0.55, math.pi / 2, math.pi / 2 + 0.6]):
    grow(ROOT_X, ROOT_Y, ang, 46, 7, 0.4 + k * 0.08)
els.append(f'<line x1="{ROOT_X-60:.1f}" y1="{ROOT_Y:.1f}" x2="{ROOT_X+60:.1f}" y2="{ROOT_Y:.1f}" stroke="{MID}" stroke-dasharray="2 3"/>')
for pts, depth, t0 in segs:
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    w = 0.5 + depth * 0.16
    op = 0.35 + depth * 0.08
    els.append(f'<path d="{d}" fill="none" stroke="{FG}" stroke-opacity="{min(op,1):.2f}" stroke-width="{w:.2f}" pathLength="1" class="root" style="animation-delay:{t0:.2f}s"/>')
tip_count = sum(1 for _, d, _ in segs if d == 1)
label = f"root carries {stats['contribs']} contribs" if stats["contribs"] is not None else f"root · {len(segs)} branches"
els.append(f'<g {appear(2.4)}>' + text(TX + TW - 14, TY + TH - 34, label, cls="m", fill=FG, anchor="end", size=12) + "</g>")

# ───────── panel de métricas ─────────
MX, MY, MW, MH = 562, 58, 290, 196
els.append(f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" rx="6" fill="none" stroke="{FAINT}"/>')
els.append(text(MX + 12, MY + 18, "section a·a", cls="m", fill=DIM, size=11))
els.append(text(MX + MW - 12, MY + 18, date.today().isoformat(), cls="m", fill=DIM, anchor="end", size=11))
rows = [
    ("repos", fmt(stats["repos"])),
    ("stars", fmt(stats["stars"])),
    ("followers", fmt(stats["followers"])),
    ("contribs", fmt(stats["contribs"])),
    ("stack", " · ".join(["SQL", "Python", "Java"])),
    ("focus", "backend · data"),
    ("side", "mods · games"),
]
for i, (k, v) in enumerate(rows):
    y = MY + 46 + i * 20
    els.append(f'<g {appear(0.6 + i * 0.12)}>' + text(MX + 14, y, k, cls="m", fill=MID, size=12) + text(MX + MW - 14, y, v, cls="m", fill=FG, anchor="end", size=12) + "</g>")
    els.append(f'<line x1="{MX+14}" y1="{y+6}" x2="{MX+MW-14}" y2="{y+6}" stroke="{FAINT}" {appear(0.6 + i * 0.12)}/>')

# ───────── terminal ─────────
PX, PY = 28, 290
prompt = "adrian@dev ~"
lines = []  # (tipo, texto, x, y)
script = [
    ("cmd", "whoami"),
    ("out", "Estudiante de Ingeniería Informática. Backend, bases de datos y SQL Server."),
    ("out", "Construyo las herramientas que yo mismo uso. En mis ratos, mods y videojuegos."),
    ("cmd", f"fetch {USER.lower()}"),
    ("stat", ""),
    ("cmd", "ls links/"),
    ("links", ""),
    ("cmd", ""),
]
t = 1.2
y = PY
key_events = []  # (tecla, tiempo)
TYPE = 0.075
for kind, s in script:
    if kind == "cmd":
        els.append(f'<g {appear(t)}>' + mono_line(PX, y, prompt, fill=DIM) + "</g>")
        y += 18
        els.append(f'<g {appear(t)}>' + mono_line(PX, y, "›", fill=MID) + "</g>")
        for i, ch in enumerate(s):
            tc = t + 0.25 + i * TYPE
            els.append(f'<text x="{PX + (i + 2) * CW:.1f}" y="{y:.1f}" fill="{FG}" {appear(tc, 0.05)}>{esc(ch)}</text>')
            key_events.append((ch.lower(), tc))
        t += 0.25 + len(s) * TYPE + 0.35
        if s:
            key_events.append(("enter", t - 0.2))
        else:
            cursor_x, cursor_y, cursor_t = PX + 2 * CW, y, t
        y += 22
    elif kind == "out":
        pass
    if kind == "out":
        els.append(f'<g {appear(t)}>' + mono_line(PX, y, s, fill=MID) + "</g>")
        y += 18
        t += 0.15
        if s.endswith("videojuegos."):
            y += 10
    elif kind == "stat":
        cells = [("followers", fmt(stats["followers"])), ("repos", fmt(stats["repos"])), ("stars", fmt(stats["stars"])), ("contribs", fmt(stats["contribs"]))]
        for i, (k, v) in enumerate(cells):
            cx = PX + i * 150
            els.append(f'<g {appear(t + i * 0.08)}>' + mono_line(cx, y, k, fill=MID) + mono_line(cx + 84, y, v, fill=FG) + "</g>")
        y += 26
        t += 0.4
    elif kind == "links":
        links = [("github", f"https://github.com/{USER}"), ("portfolio", "https://adriangl100-ux.github.io/AdrianGarcia.github.io/")]
        x = PX
        for name, _ in links:
            els.append(f'<g {appear(t)}>' + mono_line(x, y, name, fill=FG) + f'<line x1="{x}" y1="{y+3}" x2="{x + len(name) * CW:.1f}" y2="{y+3}" stroke="{FG}" stroke-width="0.8"/></g>')
            x += (len(name) + 3) * CW
        y += 26
        t += 0.3
end_t = t
els.append(f'<rect x="{cursor_x:.1f}" y="{cursor_y-11:.1f}" width="{CW:.1f}" height="14" fill="{FG}" class="cursor" style="animation: in .1s {cursor_t:.2f}s both, blink 1s steps(1) {cursor_t:.2f}s infinite"/>')

# chips de estado
CY = y + 14
els.append(f'<line x1="{PX}" y1="{CY-20}" x2="{W-28}" y2="{CY-20}" stroke="{FAINT}" {appear(end_t)}/>')
chips = [("REPOS", fmt(stats["repos"])), ("CONTRIBS", fmt(stats["contribs"])), ("LANG", stats["langs"][0] if stats["langs"] else "—"), ("WORK", "studying"), ("EYE", "debugging"), ("GHOST", "idle")]
for i, (k, v) in enumerate(chips):
    x = PX + i * 138
    els.append(f'<g {appear(end_t + 0.1 + i * 0.07)}>' + text(x, CY, k, cls="m", fill=DIM, size=9) + text(x, CY + 18, v, cls="m", fill=FG, size=13) + "</g>")

# ───────── teclado fantasma ─────────
KX, KY, KS, KG = 40, CY + 44, 26, 4
rows_k = ["1234567890", "qwertyuiop", "asdfghjklñ", "zxcvbnm,./"]
key_pos = {}
for r, row in enumerate(rows_k):
    for c, ch in enumerate(row):
        x = KX + r * 9 + c * (KS + KG)
        yk = KY + r * (KS * 0.72 + KG)
        key_pos[ch] = (x, yk)
        els.append(f'<rect x="{x:.1f}" y="{yk:.1f}" width="{KS}" height="{KS*0.72:.1f}" rx="3" fill="none" stroke="#1c1c1c"/>')
        els.append(text(x + KS / 2, yk + KS * 0.5, ch, cls="m", fill="#3a3a3a", anchor="middle", size=8))
sp_x, sp_y = KX + 3 * 9 + 2 * (KS + KG), KY + 4 * (KS * 0.72 + KG)
key_pos[" "] = (sp_x, sp_y)
els.append(f'<rect x="{sp_x:.1f}" y="{sp_y:.1f}" width="{5*(KS+KG)-KG}" height="{KS*0.6:.1f}" rx="3" fill="none" stroke="#1c1c1c"/>')
en_x, en_y = KX + 3 * 9 + 10 * (KS + KG), KY + 2 * (KS * 0.72 + KG)
key_pos["enter"] = (en_x, en_y)
els.append(f'<rect x="{en_x:.1f}" y="{en_y:.1f}" width="{KS*1.6:.1f}" height="{KS*0.72:.1f}" rx="3" fill="none" stroke="#1c1c1c"/>')
els.append(text(en_x + KS * 0.8, en_y + KS * 0.5, "enter", cls="m", fill="#3a3a3a", anchor="middle", size=8))
for ch, tc in key_events:
    if ch not in key_pos:
        continue
    x, yk = key_pos[ch]
    wk = 5 * (KS + KG) - KG if ch == " " else (KS * 1.6 if ch == "enter" else KS)
    hk = KS * 0.6 if ch == " " else KS * 0.72
    els.append(f'<rect x="{x:.1f}" y="{yk:.1f}" width="{wk:.1f}" height="{hk:.1f}" rx="3" fill="{FG}" fill-opacity="0.85" class="press" style="animation-delay:{tc:.2f}s"/>')

# mano en esqueleto (21 puntos, pose de tecleo) sobre el teclado
hx, hy, hs = 720, CY + 98, 1.0
palm = [(0, 70), (-22, 52), (-30, 30), (-10, 22), (10, 20), (28, 24)]
fingers = [
    [(-22, 52), (-34, 36), (-40, 22), (-44, 10)],
    [(-10, 22), (-14, 4), (-16, -10), (-17, -22)],
    [(4, 20), (4, 0), (4, -16), (4, -30)],
    [(18, 21), (20, 3), (21, -11), (22, -24)],
    [(30, 26), (36, 12), (39, 2), (41, -8)],
]
def hp(p):
    return (hx + p[0] * hs * 1.4, hy + p[1] * hs * 1.0)
hand = []
wrist = hp((0, 70))
for f in fingers:
    pts = [wrist] + [hp(p) for p in f]
    hand.append("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts))
knuckles = [hp(f[0]) for f in fingers]
hand.append("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in knuckles))
dots = [wrist] + [hp(p) for f in fingers for p in f]
g = f'<g class="hand" {appear(end_t + 0.4, 0.6)}>'
g += f'<rect x="{hx-70:.1f}" y="{hy-44:.1f}" width="140" height="124" fill="none" stroke="{DIM}" stroke-width="0.8"/>'
g += "".join(f'<path d="{d}" fill="none" stroke="{FG}" stroke-width="1"/>' for d in hand)
g += "".join(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2" fill="{FG}"/>' for a, b in dots)
g += text(hx - 70, hy - 50, "['hand0:u'] 0.4539320", cls="m", fill=DIM, size=9)
g += "</g>"
els.append(g)
els.append(f'<g {appear(end_t + 0.4, 0.6)}>' + text(W - 28, H - 16, "made with python · regenerado a diario", cls="m", fill=DIM, anchor="end", size=9) + "</g>")

style = f"""
text {{ font-family: 'JetBrains Mono','SF Mono','Cascadia Mono',Consolas,'Liberation Mono',Menlo,monospace; font-size: {FS}px; }}
.m {{ font-family: 'JetBrains Mono','SF Mono','Cascadia Mono',Consolas,'Liberation Mono',Menlo,monospace; }}
@keyframes in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
@keyframes draw {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
@keyframes press {{ 0% {{ opacity: 0; }} 15% {{ opacity: 1; }} 100% {{ opacity: 0; }} }}
@keyframes jitter {{ 0%,100% {{ transform: translate(0,0); }} 25% {{ transform: translate(1.5px,-1px); }} 50% {{ transform: translate(-1px,1.5px); }} 75% {{ transform: translate(1px,1px); }} }}
.root {{ stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.2s cubic-bezier(.22,1,.36,1) both; }}
.press {{ opacity: 0; animation: press .35s ease-out both; }}
.hand path, .hand circle {{ animation: jitter 2.4s ease-in-out infinite; }}
@media (prefers-reduced-motion: reduce) {{
  * {{ animation: none !important; opacity: 1 !important; }}
  .root {{ stroke-dashoffset: 0; }}
  .press {{ opacity: 0 !important; }}
}}
"""
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Terminal de {USER}: whoami, estadísticas y enlaces">
<style>{style}</style>
{"".join(els)}
</svg>
'''
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(f"ok · {OUT} · {len(svg)//1024} KB · ramas {len(segs)} · teclas {len(key_events)} · stats {stats}")
