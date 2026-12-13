#!/usr/bin/env python3
"""Árbol de Navidad animado (SVG puro, sin JS) para el README del perfil.

Genera assets/xmas-dark.svg y assets/xmas-light.svg. Una chispa sube en espiral,
dibuja el árbol con partículas, se enciende la guirnalda, aparecen las luces y la
estrella; después todo se desvanece y el ciclo se repite.
"""
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 985, 500
CX = W / 2
TOP, BASE = 78, 368          # punta del árbol / base del follaje
RMAX = 142                   # radio máximo (abajo)
T = 16.0                     # duración del ciclo en segundos
BUILD0, BUILD1 = 0.4, 5.6    # la chispa sube y se forman las partículas
GARLAND0, GARLAND1 = 6.0, 8.6
LIGHTS0, LIGHTS1 = 8.8, 11.2
HOLD_END, FADE_END = 14.6, 15.4

THEMES = {
    "dark": dict(
        bg="#030712", text="#9ca3af", muted="#4b5563", snow="#e5e7eb", star="#fde68a",
        gold="#fbbf24", glow="#34d399", glow_op=".12",
        leaf=[["#064e3b", "#047857", "#10b981"], ["#134e4a", "#0f766e", "#2dd4bf"], ["#14532d", "#15803d", "#6ee7b7"]],
        lights=["#fbbf24", "#f87171", "#38bdf8", "#818cf8", "#fde68a", "#e5e7eb"],
        gifts=["#818cf8", "#38bdf8", "#f87171"], ribbon="#fde68a",
        ground="#4b5563", trunk="#78350f", accent="#34d399",
    ),
    "light": dict(
        bg="#f8fafc", text="#64748b", muted="#94a3b8", snow="#94a3b8", star="#f59e0b",
        gold="#d97706", glow="#059669", glow_op=".10",
        leaf=[["#022c22", "#065f46", "#059669"], ["#042f2e", "#115e59", "#0d9488"], ["#052e16", "#166534", "#16a34a"]],
        lights=["#d97706", "#dc2626", "#0284c7", "#6366f1", "#f59e0b", "#0f172a"],
        gifts=["#6366f1", "#0284c7", "#dc2626"], ribbon="#f59e0b",
        ground="#cbd5e1", trunk="#92400e", accent="#059669",
    ),
}


def pct(sec):
    return round(sec / T * 100, 2)


def radius(h):
    """Radio del follaje a la altura relativa h (0 = punta, 1 = base): pisos que caen."""
    u = (h * 5) % 1
    return RMAX * (0.10 + 0.90 * h) * (0.68 + 0.32 * u)


def project(h, theta, rho=1.0):
    r = radius(h) * rho
    x = CX + r * math.sin(theta)
    y = TOP + h * (BASE - TOP) + r * math.cos(theta) * 0.13
    return x, y, math.cos(theta) * rho  # profundidad: >0 = al frente


def build(theme):
    c = THEMES[theme]
    rnd = random.Random(2612)  # semilla fija: el SVG sale igual cada vez
    css, body = [], []

    # ---------- follaje: agujas de pino agrupadas por altura ----------
    groups = {}
    for _ in range(3600):
        h = rnd.random() ** 0.9
        theta = rnd.random() * math.tau
        rho = 0.30 + 0.70 * math.sqrt(rnd.random())
        x, y, depth = project(h, theta, rho)
        u = (h * 5) % 1
        # las puntas de cada piso cuelgan hacia abajo
        y += 6 * u * rho * (1 if rho > 0.7 else 0.4)
        t = BUILD0 + 0.35 + (1 - h) * (BUILD1 - BUILD0 - 0.45) + rnd.random() * 0.45
        k = round((t - BUILD0) / 0.15)
        hue = rnd.randrange(3)
        band = 0 if depth < -0.3 else (1 if depth < 0.35 else 2)
        if rho < 0.55:
            band = 0
        length = 3.0 + rnd.random() * 3.5 + (2.5 if u > 0.55 else 0)
        dx = math.sin(theta) * length * 0.95 + (rnd.random() - .5) * 3
        dy = length * (0.25 + 0.4 * u) + rnd.random() * 1.5
        groups.setdefault((k, hue, band), []).append(f"M{x:.1f} {y:.1f}l{dx:.1f} {dy:.1f}")
    for k in sorted({g[0] for g in groups}):
        a_ = pct(BUILD0 + k * 0.15)
        css.append(
            f"@keyframes g{k}{{0%,{a_}%{{opacity:0;transform:translateY(8px)}}"
            f"{a_ + 1.6}%{{opacity:1;transform:none}}92%{{opacity:1}}{pct(FADE_END)}%,100%{{opacity:0}}}}"
            f".g{k}{{animation:g{k} {T}s ease-out infinite both}}"
        )
    for hue in range(3):
        for band in range(3):
            css.append(f".n{hue}{band}{{stroke:{c['leaf'][hue][band]}}}")
    pbody = []
    for (k, hue, band), segs in sorted(groups.items(), key=lambda kv: (kv[0][2], kv[0][0])):
        pbody.append(
            f'<path d="{"".join(segs)}" class="n{hue}{band} g{k}" fill="none" stroke-width="1.15" stroke-linecap="round"/>'
        )
    body.append("<g>" + "".join(pbody) + "</g>")

    # ---------- chispa que sube ----------
    n = 90
    frames = [f"0%{{opacity:0;transform:translate({CX}px,{BASE + 10}px)}}"]
    for i in range(n + 1):
        f = i / n
        h = 1 - f
        theta = f * math.tau * 4.5 + math.pi
        x, y, _ = project(h, theta, 1.12)
        y -= 2
        p = pct(BUILD0 + f * (BUILD1 - BUILD0))
        frames.append(f"{p}%{{opacity:1;transform:translate({x:.1f}px,{y:.1f}px)}}")
    top_x, top_y, _ = project(0, 0)
    frames.append(f"{pct(BUILD1 + 0.5)}%{{opacity:0;transform:translate({top_x:.1f}px,{top_y - 4:.1f}px)}}")
    frames.append(f"100%{{opacity:0;transform:translate({top_x:.1f}px,{top_y - 4:.1f}px)}}")
    css.append(f"@keyframes sp{{{''.join(frames)}}}")
    css.append(f".sp{{animation:sp {T}s linear infinite both}}")
    spark = []
    for d, r, o in [(0.34, 1.4, .18), (0.26, 1.8, .26), (0.18, 2.2, .38), (0.10, 2.6, .55), (0.04, 3.0, .8), (0, 3.4, 1)]:
        spark.append(
            f'<g class="sp" style="animation-delay:{d}s"><circle r="{r * 2.6:.1f}" fill="{c["star"]}" opacity="{o * .18:.2f}"/>'
            f'<circle r="{r}" fill="{c["star"]}" opacity="{o}"/></g>'
        )
    body.append("".join(spark))

    # ---------- guirnalda (espiral dorada) ----------
    runs, cur, cur_front = [], [], None
    steps = 260
    turns = 5.2
    for i in range(steps + 1):
        f = i / steps
        h = 0.97 - f * 0.9  # de abajo hacia arriba
        h = 0.07 + (1 - f) * 0.90
        theta = f * math.tau * turns
        x, y, depth = project(h, theta, 1.02)
        front = depth > 0
        if cur_front is None:
            cur_front = front
        if front != cur_front and cur:
            runs.append((cur_front, cur))
            cur = [cur[-1]]
            cur_front = front
        cur.append((x, y, f))
    if cur:
        runs.append((cur_front, cur))
    gparts = []
    for idx, (front, pts) in enumerate(runs):
        if len(pts) < 2:
            continue
        f0, f1 = pts[0][2], pts[-1][2]
        s = GARLAND0 + f0 * (GARLAND1 - GARLAND0)
        e = GARLAND0 + f1 * (GARLAND1 - GARLAND0)
        d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
        css.append(
            f"@keyframes w{idx}{{0%,{pct(s)}%{{stroke-dashoffset:1;opacity:0}}{pct(s) + .01}%{{opacity:1}}"
            f"{pct(e)}%{{stroke-dashoffset:0;opacity:1}}92%{{opacity:1}}{pct(FADE_END)}%,100%{{stroke-dashoffset:0;opacity:0}}}}"
            f".w{idx}{{animation:w{idx} {T}s linear infinite both}}"
        )
        width = 2.1 if front else 1.2
        op = ".95" if front else ".38"
        gparts.append(
            f'<path d="{d}" pathLength="1" stroke-dasharray="1" fill="none" stroke="{c["gold"]}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="{op}" class="w{idx}"/>'
        )
    body.append("".join(gparts))

    # ---------- luces ----------
    lights = []
    for i in range(52):
        f = (i + rnd.random() * .6) / 52
        h = 0.10 + (1 - f) * 0.86
        theta = rnd.random() * math.tau
        x, y, depth = project(h, theta, 1.0)
        if depth < -0.15:
            theta = math.pi - theta
            x, y, depth = project(h, theta, 1.0)
        t = LIGHTS0 + rnd.random() * (LIGHTS1 - LIGHTS0)
        k = round((t - LIGHTS0) / 0.2)
        col = c["lights"][rnd.randrange(len(c["lights"]))]
        lights.append((x, y, k, col, 1.7 + rnd.random() * 0.9, rnd.random() * 3))
    used = set()
    for x, y, k, col, r, dl in lights:
        if k not in used:
            used.add(k)
            a = pct(LIGHTS0 + k * 0.2)
            css.append(
                f"@keyframes b{k}{{0%,{a}%{{opacity:0;transform:scale(0)}}{a + .9}%{{opacity:1;transform:scale(1.7)}}"
                f"{a + 1.6}%{{opacity:1;transform:scale(1)}}92%{{opacity:1;transform:scale(1)}}{pct(FADE_END)}%,100%{{opacity:0;transform:scale(1)}}}}"
                f".b{k}{{animation:b{k} {T}s ease-out infinite both;transform-box:fill-box;transform-origin:center}}"
            )
    lb = []
    for i, (x, y, k, col, r, dl) in enumerate(lights):
        if i % 3 == 0:
            R = 3.8 + (r - 1.7) * 1.6
            lb.append(
                f'<g transform="translate({x:.1f} {y:.1f})"><g class="b{k}">'
                f'<circle r="{R:.1f}" fill="{col}"/><circle r="{R:.1f}" fill="none" stroke="#000" stroke-opacity=".25" stroke-width=".8"/>'
                f'<circle cx="{-R * .35:.1f}" cy="{-R * .35:.1f}" r="{R * .32:.1f}" fill="#fff" opacity=".75"/>'
                f'<rect x="-1.2" y="{-R - 2.2:.1f}" width="2.4" height="2.6" rx=".6" fill="{c["gold"]}"/></g></g>'
            )
        else:
            lb.append(
                f'<g transform="translate({x:.1f} {y:.1f})"><g class="b{k}">'
                f'<circle r="{r * 2.4:.1f}" fill="{col}" opacity=".18" class="tw" style="animation-delay:-{dl:.1f}s"/>'
                f'<circle r="{r:.1f}" fill="{col}"/></g></g>'
            )
    body.append("".join(lb))

    # ---------- estrella en la punta ----------
    def star_path(cx, cy, ro, ri):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = ro if i % 2 == 0 else ri
            pts.append(f"{cx + rr * math.cos(ang):.1f},{cy + rr * math.sin(ang):.1f}")
        return "M" + " L".join(pts) + "Z"

    sx, sy = CX, TOP - 8
    a = pct(BUILD1 + 0.1)
    css.append(
        f"@keyframes st{{0%,{a}%{{opacity:0;transform:scale(0) rotate(-90deg)}}{a + 2}%{{opacity:1;transform:scale(1.5) rotate(10deg)}}"
        f"{a + 3.5}%{{opacity:1;transform:scale(1) rotate(0)}}92%{{opacity:1;transform:scale(1)}}{pct(FADE_END)}%,100%{{opacity:0}}}}"
        f".st{{animation:st {T}s ease-out infinite both;transform-box:fill-box;transform-origin:center}}"
    )
    body.append(
        f'<g class="st"><circle cx="{sx}" cy="{sy}" r="20" fill="{c["star"]}" opacity=".10" class="pu2"/>'
        f'<path d="{star_path(sx, sy, 13, 5.4)}" fill="{c["star"]}" stroke="{c["gold"]}" stroke-width="1" stroke-linejoin="round"/></g>'
    )

    # ---------- destellos blancos al terminar ----------
    sparkles = []
    for _ in range(26):
        h = rnd.random()
        x, y, depth = project(h, rnd.random() * math.tau, 1.0)
        if depth < 0:
            continue
        sparkles.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{0.9 + rnd.random() * .9:.1f}" fill="{c["snow"]}" class="tw" '
            f'style="animation-delay:-{rnd.random() * 3.6:.1f}s"/>'
        )
    css.append(
        f"@keyframes sg{{0%,{pct(GARLAND0)}%{{opacity:0}}{pct(GARLAND1)}%{{opacity:1}}92%{{opacity:1}}{pct(FADE_END)}%,100%{{opacity:0}}}}"
        f".sg{{animation:sg {T}s linear infinite both}}"
    )
    body.append('<g class="sg">' + "".join(sparkles) + "</g>")

    # ---------- suelo, tronco y regalos ----------
    ground = []
    for ring, (rx, ry, n_, op) in enumerate([(205, 24, 84, .34), (160, 18, 64, .26), (118, 13, 46, .2)]):
        for i in range(n_):
            ang = i / n_ * math.tau
            ground.append(
                f'<circle cx="{CX + rx * math.cos(ang):.1f}" cy="{BASE + 28 + ry * math.sin(ang):.1f}" r="1.1" '
                f'fill="{c["ground"]}" opacity="{op}"/>'
            )
    body.insert(0, "".join(ground))
    body.insert(1, f'<rect x="{CX - 11}" y="{BASE - 4}" width="22" height="32" rx="3" fill="{c["trunk"]}" opacity=".9"/>')

    gx = [(CX - 118, 19, 16), (CX + 74, 24, 20), (CX + 108, 16, 14)]
    gifts = []
    for (x, w, h_), col in zip(gx, c["gifts"]):
        y = BASE + 38 - h_
        gifts.append(
            f'<g><rect x="{x}" y="{y}" width="{w}" height="{h_}" rx="2" fill="{col}"/>'
            f'<rect x="{x + w / 2 - 1.3}" y="{y}" width="2.6" height="{h_}" fill="{c["ribbon"]}"/>'
            f'<rect x="{x}" y="{y + h_ / 2 - 1.3}" width="{w}" height="2.6" fill="{c["ribbon"]}"/></g>'
        )
    css.append(
        f"@keyframes gf{{0%,{pct(LIGHTS0)}%{{opacity:0;transform:translateY(-14px)}}{pct(LIGHTS0 + .7)}%{{opacity:1;transform:none}}"
        f"92%{{opacity:1}}{pct(FADE_END)}%,100%{{opacity:0}}}}.gf{{animation:gf {T}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
    )
    body.append('<g class="gf">' + "".join(gifts) + "</g>")

    # ---------- nieve ----------
    snow = []
    for _ in range(48):
        x = rnd.random() * W
        r = 0.7 + rnd.random() * 1.3
        dur = 7 + rnd.random() * 7
        dl = rnd.random() * dur
        dx = (rnd.random() - .5) * 40
        snow.append(
            f'<circle cx="{x:.0f}" cy="-6" r="{r:.1f}" fill="{c["snow"]}" opacity="{.25 + rnd.random() * .45:.2f}" class="sn" '
            f'style="--dx:{dx:.0f}px;animation-duration:{dur:.1f}s;animation-delay:-{dl:.1f}s"/>'
        )

    # ---------- texto de estado ----------
    def phase(name, s, e, text, x, y, anchor="start", fill=None):
        css.append(
            f"@keyframes {name}{{0%,{pct(s) - .6}%{{opacity:0}}{pct(s)}%{{opacity:1}}{pct(e) - .6}%{{opacity:1}}{pct(e)}%,100%{{opacity:0}}}}"
            f".{name}{{animation:{name} {T}s linear infinite both}}"
        )
        return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="nm {name}" fill="{fill or c["text"]}">{text}</text>'

    texts = [
        phase("t4", LIGHTS1 - .2, FADE_END, "Happy holidays  ·  Feliz Navidad", CX, H - 34, "middle", c["accent"]),
    ]

    css_all = (
        "text{font-family:'JetBrains Mono','Cascadia Code',Consolas,'DejaVu Sans Mono',monospace;font-size:13px;white-space:pre}"
        ".tw{animation:tw 3.2s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}"
        ".sn{animation:sn linear infinite}@keyframes sn{from{transform:translate(0,0)}to{transform:translate(var(--dx),"
        + str(H + 12) + "px)}}"
        ".pu2{animation:pu2 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pu2{0%,100%{transform:scale(1);opacity:.10}50%{transform:scale(1.35);opacity:.2}}"
        ".dot{animation:dt 1.6s ease-in-out infinite}@keyframes dt{50%{opacity:.25}}"
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.sp,.nm{display:none}}"
        + "".join(css)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated Christmas tree built from particles, with a golden garland and lights">
<title>Animated Christmas tree</title>
<style>{css_all}</style>
<defs>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#34d399" stop-opacity=".55"/><stop offset=".5" stop-color="#1f2937"/><stop offset="1" stop-color="#818cf8" stop-opacity=".5"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{c['glow']}" stop-opacity="{c['glow_op']}"/><stop offset="1" stop-color="{c['glow']}" stop-opacity="0"/></radialGradient>
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{c['bg']}" stroke="url(#edge)"/>
<ellipse cx="{CX}" cy="{(TOP + BASE) / 2 + 10}" rx="260" ry="250" fill="url(#glow)"/>
{''.join(texts)}
{''.join(snow)}
{''.join(body)}
</svg>
"""
    return svg


def main():
    out = ROOT / "assets"
    for theme in THEMES:
        path = out / f"xmas-{theme}.svg"
        path.write_text(build(theme), encoding="utf-8")
        print(path.name, f"{path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
