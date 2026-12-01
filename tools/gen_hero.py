"""Genera hero.svg para el README del perfil de GitHub.

Editor de código que escribe una clase y, al "compilar", un logo voxel
isométrico </> se construye arista a arista y se rellena. Todo con CSS
(GitHub renderiza el SVG como imagen: sin JS ni fuentes externas).
"""
import sys

OUT = sys.argv[1]
W, H = 900, 340
T = 15.0  # duración del ciclo (s)

def pct(t):
    return f"{max(0.0, min(100.0, t / T * 100)):.3f}%"

css = []
els = []

# ───────── fondo ─────────
els.append(f'''
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0b0d1f"/><stop offset="1" stop-color="#06060c"/>
  </linearGradient>
  <radialGradient id="glow" cx="0.75" cy="0.5" r="0.45">
    <stop offset="0" stop-color="#7c5cff" stop-opacity="0.28"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/>
  </radialGradient>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
    <path d="M24 0H0V24" fill="none" stroke="#1b1f3d" stroke-width="1"/>
  </pattern>
  <linearGradient id="fadeR" x1="0" x2="1"><stop offset="0" stop-color="#06060c" stop-opacity="0"/><stop offset="1" stop-color="#06060c"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#grid)" opacity="0.6"/>
<rect width="{W}" height="{H}" rx="16" fill="url(#glow)"/>
''')

# ───────── editor ─────────
EX, EY, EW, EH = 28, 34, 470, 272
els.append(f'''
<g>
  <rect x="{EX}" y="{EY}" width="{EW}" height="{EH}" rx="12" fill="#0a0d1f" stroke="#262c55"/>
  <path d="M{EX} {EY+12}a12 12 0 0 1 12-12h{EW-24}a12 12 0 0 1 12 12v22h-{EW}z" fill="#11163a"/>
  <circle cx="{EX+18}" cy="{EY+17}" r="5" fill="#ff5f57"/><circle cx="{EX+34}" cy="{EY+17}" r="5" fill="#febc2e"/><circle cx="{EX+50}" cy="{EY+17}" r="5" fill="#28c840"/>
  <text x="{EX+78}" y="{EY+21}" class="mono tab">adrian.ts</text>
  <rect x="{EX+70}" y="{EY+2}" width="78" height="2" fill="#9d8cff"/>
  <text x="{EX+170}" y="{EY+21}" class="mono tab dim">stack.json</text>
  <text x="{EX+262}" y="{EY+21}" class="mono tab dim">game.cs</text>
</g>''')

LINES = [
    [("const ", "#c79bff"), ("adrian", "#e6e9ff"), (" = ", "#e6e9ff"), ("new ", "#c79bff"), ("Developer", "#ffd479"), ("({", "#e6e9ff")],
    [("  role", "#7cc8ff"), (": ", "#e6e9ff"), ("'Backend & Data Dev'", "#a3e67a"), (",", "#e6e9ff")],
    [("  stack", "#7cc8ff"), (": [", "#e6e9ff"), ("'SQL'", "#a3e67a"), (", ", "#e6e9ff"), ("'Python'", "#a3e67a"), (", ", "#e6e9ff"), ("'Java'", "#a3e67a"), ("],", "#e6e9ff")],
    [("  loves", "#7cc8ff"), (": [", "#e6e9ff"), ("'databases'", "#a3e67a"), (", ", "#e6e9ff"), ("'games'", "#a3e67a"), ("],", "#e6e9ff")],
    [("  based", "#7cc8ff"), (": ", "#e6e9ff"), ("'Alicante, ES'", "#a3e67a"), (",", "#e6e9ff")],
    [("});", "#e6e9ff")],
    [],
    [("// compila ideas en producto", "#5c6890")],
    [("adrian", "#e6e9ff"), (".", "#e6e9ff"), ("build", "#7cf3ff"), ("(", "#e6e9ff"), ("'</>'", "#a3e67a"), (");", "#e6e9ff")],
]
CW = 8.4  # ancho de carácter aprox. a 14px monospace
LX, LY, LH = EX + 46, EY + 62, 22
t = 0.6
type_speed = 0.022  # s por carácter
line_end_times = []
for i, segs in enumerate(LINES):
    y = LY + i * LH
    els.append(f'<text x="{EX+16}" y="{y}" class="mono ln">{i+1}</text>')
    text = "".join(s for s, _ in segs)
    n = len(text)
    if n == 0:
        t += 0.15
        line_end_times.append(t)
        continue
    dur = n * type_speed
    w = n * CW + 4
    cid = f"c{i}"
    els.append(f'<clipPath id="cp{i}"><rect class="{cid}" x="{LX-2}" y="{y-15}" height="20" width="0"/></clipPath>')
    spans = "".join(f'<tspan fill="{c}">{s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")}</tspan>' for s, c in segs)
    els.append(f'<text x="{LX}" y="{y}" class="mono code" clip-path="url(#cp{i})" xml:space="preserve">{spans}</text>')
    css.append(f'''@keyframes {cid}k {{ 0%,{pct(t)} {{ width:0; animation-timing-function: steps({n}); }} {pct(t+dur)},{pct(T-0.7)} {{ width:{w:.1f}px; }} {pct(T-0.2)},100% {{ width:0; }} }}
.{cid} {{ animation: {cid}k {T}s infinite; }}''')
    t += dur + 0.12
    line_end_times.append(t)
type_end = t

# cursor que sigue a la última línea escrita
els.append(f'<rect class="cursor" x="{LX}" y="{LY + (len(LINES)-1)*LH - 14}" width="8" height="18" fill="#7cf3ff"/>')
last_w = len("".join(s for s, _ in LINES[-1])) * CW
css.append(f'''@keyframes cur {{ 0%,{pct(type_end-0.2)} {{ opacity:0; }} {pct(type_end)} {{ opacity:1; }} {pct(T-0.7)} {{ opacity:1; }} {pct(T-0.4)},100% {{ opacity:0; }} }}
@keyframes blink {{ 50% {{ fill-opacity: 0; }} }}
.cursor {{ transform: translateX({last_w+4:.1f}px); animation: cur {T}s infinite, blink 1s steps(1) infinite; }}''')

# barra de estado
SY = EY + EH - 26
els.append(f'''
<path d="M{EX} {SY}h{EW}v14a12 12 0 0 1-12 12h-{EW-24}a12 12 0 0 1-12-12z" class="sbar"/>
<text x="{EX+14}" y="{SY+17}" class="mono st dim">⎇ main   TypeScript</text>
<text x="{EX+EW-14}" y="{SY+17}" text-anchor="end" class="mono st compiling">⠿ compiling…</text>
<text x="{EX+EW-14}" y="{SY+17}" text-anchor="end" class="mono st ok">✓ build ok · 0.42s</text>''')

# ───────── logo voxel isométrico </> ─────────
GLYPH = [
    "..X.......X..",
    ".X.......X..X.",
    "X.......X....X",
    ".X.....X....X.",
    "..X...X....X..",
]
# ancho fijo: rellena
GLYPH = [
    "..X......X..X..",
    ".X......X....X.",
    "X......X......X",
    ".X....X......X.",
    "..X..X......X..",
]
GLYPH = [
    "..X....X...X..",
    ".X....X.....X.",
    "X....X.......X",
    ".X..X.......X.",
    "..XX.......X..",
]
GLYPH = [
    "..X.....X.X..",
    ".X.....X...X.",
    "X.....X.....X",
    ".X...X.....X.",
    "..X.X.....X..",
]
rows = len(GLYPH)
cubes = []
for r, row in enumerate(GLYPH):
    for c, ch in enumerate(row):
        if ch == "X":
            for z in (0, 1):
                cubes.append((c, rows - 1 - r, z))

S = 20.0
OX, OY = 572, 236
C30, S30 = 0.8660254, 0.5

def P(X, Y, Z):
    # proyección oblicua: el frente se ve recto, la profundidad sube hacia la derecha
    return (OX + X * S + Z * S * 0.55, OY - Y * S - Z * S * 0.38)

# orden de pintado: de atrás hacia delante
cubes.sort(key=lambda q: (-q[2], q[1], q[0]))
# orden de construcción: de abajo arriba y de izquierda a derecha
build_order = sorted(range(len(cubes)), key=lambda i: (cubes[i][1], cubes[i][0], cubes[i][2]))
build_rank = {idx: k for k, idx in enumerate(build_order)}

def lerp_col(a, b, k):
    a = [int(a[i:i+2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))

ghost = []
for (x, y, z) in cubes:
    if z != 0:
        continue
    pts = [P(x, y, 0), P(x+1, y, 0), P(x+1, y+1, 0), P(x, y+1, 0)]
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts) + " Z"
    ghost.append(f'<path d="{d}"/>')
els.append('<g class="ghost">' + "".join(ghost) + '</g>')
els.append(f'<text x="{(P(0,0,0)[0]+P(max(c[0] for c in cubes)+1,0,0)[0])/2+8:.1f}" y="{P(0,0,0)[1]+48:.1f}" text-anchor="middle" class="mono waiting">awaiting build…</text>')

build_start = type_end + 0.25
per = 2.6 / max(1, len(cubes))
max_x = max(c[0] for c in cubes)
for i, (x, y, z) in enumerate(cubes):
    k = x / max_x
    top = lerp_col("#c9b8ff", "#a8f6ff", k)
    front = lerp_col("#7c5cff", "#36c9e6", k)
    side = lerp_col("#4b3aa8", "#1f7f99", k)
    # caras visibles: superior (Y+1), frontal (Z+1), lateral (X+1)
    f_top = [P(x, y+1, z), P(x+1, y+1, z), P(x+1, y+1, z+1), P(x, y+1, z+1)]
    f_front = [P(x, y, z), P(x+1, y, z), P(x+1, y+1, z), P(x, y+1, z)]
    f_side = [P(x+1, y, z), P(x+1, y, z+1), P(x+1, y+1, z+1), P(x+1, y+1, z)]
    rank = build_rank[i]
    t0 = build_start + rank * per
    cid = f"v{i}"
    css.append(f'''@keyframes {cid} {{ 0%,{pct(t0)} {{ stroke-dashoffset:1; fill-opacity:0; opacity:1; }} {pct(t0+0.45)} {{ stroke-dashoffset:0; fill-opacity:0; }} {pct(t0+1.3)},{pct(T-0.8)} {{ stroke-dashoffset:0; fill-opacity:1; opacity:1; }} {pct(T-0.25)},100% {{ stroke-dashoffset:0; fill-opacity:1; opacity:0; }} }}
.{cid} path {{ animation: {cid} {T}s infinite; }}''')
    def poly(pts, fill):
        d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts) + " Z"
        return f'<path d="{d}" fill="{fill}" pathLength="1"/>'
    els.append(f'<g class="{cid} vox">{poly(f_side, side)}{poly(f_front, front)}{poly(f_top, top)}</g>')

# sombra en el suelo + texto bajo el logo
gx0, gy0 = P(0, 0, 0)
gx1, gy1 = P(max_x + 1, 0, 0)
cx = (gx0 + gx1) / 2 + 8
els.insert(len(els) - len(cubes), f'<ellipse class="shadow" cx="{cx:.1f}" cy="{gy0+10:.1f}" rx="150" ry="12" fill="#7c5cff" opacity="0.18"/>')
els.append(f'<text x="{cx:.1f}" y="{gy0+48:.1f}" text-anchor="middle" class="mono caption">code → product</text>')

# brillo final tras construir
css.append(f'''
@keyframes comp {{ 0%,{pct(type_end)} {{ opacity:1; }} {pct(build_start+2.6)},100% {{ opacity:0; }} }}
@keyframes ok {{ 0%,{pct(build_start+2.6)} {{ opacity:0; }} {pct(build_start+2.9)},{pct(T-0.7)} {{ opacity:1; }} {pct(T-0.3)},100% {{ opacity:0; }} }}
@keyframes sbar {{ 0%,{pct(build_start+2.6)} {{ fill:#151a3a; }} {pct(build_start+2.9)},{pct(T-0.7)} {{ fill:#12351f; }} {pct(T-0.3)},100% {{ fill:#151a3a; }} }}
@keyframes cap {{ 0%,{pct(build_start+2.8)} {{ opacity:0; }} {pct(build_start+3.4)},{pct(T-0.7)} {{ opacity:1; }} {pct(T-0.3)},100% {{ opacity:0; }} }}
.compiling {{ fill:#ffd479; animation: comp {T}s infinite; }}
.ok {{ fill:#5cf2a6; animation: ok {T}s infinite; }}
.sbar {{ animation: sbar {T}s infinite; }}
.caption {{ animation: cap {T}s infinite; }}
@keyframes wait {{ 0%,{pct(build_start+2.6)} {{ opacity:1; }} {pct(build_start+2.8)},{pct(T-0.3)} {{ opacity:0; }} 100% {{ opacity:1; }} }}
@keyframes ghost {{ 0%,{pct(build_start)} {{ opacity:1; }} {pct(build_start+1.5)},{pct(T-0.3)} {{ opacity:0; }} 100% {{ opacity:1; }} }}
.waiting {{ animation: wait {T}s infinite; }}
.ghost {{ animation: ghost {T}s infinite; }}
''')

style = """
.mono { font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace; }
.tab { font-size: 12px; fill: #e6e9ff; }
.dim { fill: #5c6890; }
.ln { font-size: 13px; fill: #323a66; }
.code { font-size: 14px; }
.st { font-size: 12px; }
.caption { font-size: 13px; fill: #9d8cff; letter-spacing: 3px; }
.ghost path { fill: #9d8cff; fill-opacity: 0.05; stroke: #9d8cff; stroke-opacity: 0.35; stroke-width: 1; stroke-dasharray: 3 3; }
.waiting { font-size: 13px; fill: #5c6890; letter-spacing: 3px; }
.vox path { stroke: #e9e4ff; stroke-width: 1; stroke-linejoin: round; stroke-dasharray: 1; stroke-dashoffset: 1; fill-opacity: 0; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .vox path { stroke-dashoffset: 0; fill-opacity: 1; } }
""" + "\n".join(css)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Adrián García — código que se compila en producto">
<style>{style}</style>
{"".join(els)}
</svg>
'''
open(OUT, "w", encoding="utf-8").write(svg)
print("ok", len(cubes), "cubes,", round(len(svg) / 1024, 1), "KB, type_end", round(type_end, 2))
