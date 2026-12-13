#!/usr/bin/env python3
"""Decoración navideña para las tarjetas SVG del perfil.

Se ejecuta DESPUÉS de generar las tarjetas: cambia el borde a rojo/dorado, añade una
tira de luces parpadeantes arriba, nieve cayendo y un brillo rojo/verde en las esquinas.
Solo actúa del 1 de diciembre al 6 de enero (o siempre con XMAS=1), así que en enero el
perfil vuelve solo a su estilo normal.
"""
import math
import os
import random
import re
from datetime import date
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
MARK = "<!--xmas-decor-->"
LIGHT_COLORS = ["#ef4444", "#fbbf24", "#34d399", "#38bdf8", "#f87171", "#fde68a"]


def in_season(today=None):
    today = today or date.today()
    return (today.month == 12) or (today.month == 1 and today.day <= 6)


def decorate(svg: str, name: str) -> str:
    if MARK in svg:
        return svg
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not m:
        return svg
    w, h = float(m.group(1)), float(m.group(2))
    light = "#f8fafc" in svg[:6000] or "#ffffff" in svg[:2500]
    rnd = random.Random(sum(map(ord, name)))

    # borde rojo -> dorado
    svg = re.sub(
        r'(<linearGradient id="edge"[^>]*>)(.*?)(</linearGradient>)',
        lambda mm: mm.group(1)
        + '<stop offset="0" stop-color="#ef4444" stop-opacity=".75"/>'
        + '<stop offset=".5" stop-color="#fbbf24" stop-opacity=".55"/>'
        + '<stop offset="1" stop-color="#22c55e" stop-opacity=".7"/>'
        + mm.group(3),
        svg,
        count=1,
        flags=re.S,
    )

    snow = "#94a3b8" if light else "#e5e7eb"
    wire = "#94a3b8" if light else "#4b5563"

    # tira de luces con curvas suaves
    step = 30
    n = int(w // step)
    seg = (w - 12) / n
    d = "M6,5" + "".join(f" Q{6 + i * seg + seg / 2:.0f},15 {6 + (i + 1) * seg:.0f},5" for i in range(n))
    bulbs = []
    for i in range(n):
        x0 = 6 + i * (w - 12) / n
        bx = x0 + (w - 12) / n / 2
        by = 5 + 4.5
        col = LIGHT_COLORS[i % len(LIGHT_COLORS)]
        dl = (i % 6) * 0.45
        bulbs.append(
            f'<g class="xm-b" style="animation-delay:-{dl:.2f}s"><circle cx="{bx:.0f}" cy="{by + 4:.0f}" r="6.5" fill="{col}" opacity=".18"/>'
            f'<circle cx="{bx:.0f}" cy="{by + 4:.0f}" r="2.7" fill="{col}"/></g>'
        )

    flakes = []
    for _ in range(max(14, int(w * h / 22000))):
        x = rnd.random() * w
        r = 0.7 + rnd.random() * 1.4
        dur = 8 + rnd.random() * 8
        flakes.append(
            f'<circle cx="{x:.0f}" cy="-6" r="{r:.1f}" fill="{snow}" opacity="{.3 + rnd.random() * .4:.2f}" class="xm-s" '
            f'style="--dx:{(rnd.random() - .5) * 36:.0f}px;--dy:{h + 12:.0f}px;animation-duration:{dur:.1f}s;'
            f'animation-delay:-{rnd.random() * dur:.1f}s"/>'
        )

    css = (
        ".xm-b{animation:xmb 2.4s ease-in-out infinite}@keyframes xmb{0%,100%{opacity:.35}50%{opacity:1}}"
        ".xm-s{animation:xms linear infinite}@keyframes xms{from{transform:translate(0,0)}to{transform:translate(var(--dx),var(--dy))}}"
        "@media (prefers-reduced-motion:reduce){.xm-b,.xm-s{animation:none}}"
    )
    glow_a = "0.10" if light else "0.14"
    extra = (
        f"{MARK}<style>{css}</style>"
        f'<defs><radialGradient id="xmr" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ef4444" stop-opacity="{glow_a}"/><stop offset="1" stop-color="#ef4444" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="xmg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#22c55e" stop-opacity="{glow_a}"/><stop offset="1" stop-color="#22c55e" stop-opacity="0"/></radialGradient></defs>'
        f'<ellipse cx="0" cy="0" rx="{w * .35:.0f}" ry="{h * .45:.0f}" fill="url(#xmr)"/>'
        f'<ellipse cx="{w:.0f}" cy="{h:.0f}" rx="{w * .35:.0f}" ry="{h * .45:.0f}" fill="url(#xmg)"/>'
        f'<path d="{d}" fill="none" stroke="{wire}" stroke-width="1.2" opacity=".7"/>'
        + "".join(bulbs)
        + "".join(flakes)
    )
    return svg.replace("</svg>", extra + "</svg>")


def main():
    if os.environ.get("XMAS") != "1" and not in_season():
        print("Fuera de temporada: sin decoración")
        return
    done = 0
    for path in sorted(ASSETS.glob("*.svg")):
        if path.name.startswith("xmas-"):
            continue
        s = path.read_text(encoding="utf-8")
        out = decorate(s, path.name)
        if out != s:
            path.write_text(out, encoding="utf-8")
            done += 1
    print(f"Decoradas {done} tarjetas")


if __name__ == "__main__":
    main()
