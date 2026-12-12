"""'O Mochi e a estrela que faltava' (1920x1080, 24 fps, 98 s). Colina do parque à noite.

gancho (0-4) | enfeitar (4-16) | escada (16-31) | poça (31-44) | lanterna (44-57) | triste (57-65.5)
| juntos (65.5-79) | topo (79-86) | brilho (86-92) | cartão (92-98)

python3 video_estrela.py render       -> render completo (precisa de musica/musica_estrela.wav)
python3 video_estrela.py 0 12.5 40    -> só pré-visualizações (pasta MOCHI_PREV)
python3 video_estrela.py mini         -> imagens/mini_estrela.jpg
"""
import math
import os
import re
import shutil
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF, mochi  # noqa: F401  (o Mochi é desenhado por mochi(...), via M)
from mochi_longo import FONT, FPS, H, M, W, burst, caption, clamp, ease, ease_out, fade, lerp, sparkle, spring, walk_bob
from mochi_props_aspirador import aspirador
from mochi_props_planta import planta
from mochi_props_pombo import pombo
from mochi_props_estrela import *  # noqa: F401,F403

DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(os.environ.get("MOCHI_TMP", DIR), "frames_estrela")
FEET = 945
S = 1.5                       # escala do Mochi
SKY_STAR = (800, -360)        # a estrela de verdade
# os três retângulos do cachecol no desenho do mochi_kit2 (o scarf=False do M não os apanha)
SCARF_RE = re.compile(r'<rect x="112" y="228" width="156" height="(?:24|9)"[^>]*/>|<rect x="200" y="240" width="22" height="48"[^>]*/>')


def meow(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.6:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.6)) ** 0.8
    return 0.0


def coo(t):
    for t0 in COOS:
        if t0 <= t <= t0 + 0.7:
            return abs(math.sin(math.pi * (t - t0) / 0.35))
    return 0.0


def kf(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return lerp(va, vb, ease((t - a) / (b - a)))
    return pts[-1][1]


def bump(t, a, d):
    return math.sin(math.pi * (t - a) / d) if a <= t < a + d else 0.0


def at(x, y, inner, s=1.0, rot=0.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">{inner}</g>'


def cat(t, x, y=FEET, expr="normal", s=S, **kw):
    kw.setdefault("mouth", meow(t))
    out = M(t, x, y, s, expr, **kw)
    if t >= G_SCARF + 0.05:                      # deu o cachecol para a estrela
        out = SCARF_RE.sub("", out)
    return out


def bird(t, x, y=FEET, pose="parado", face=-1, s=0.78, expr=None, rot=0.0, tufo=None, shadow=True, shadow_y=None):
    sy = y if shadow_y is None else shadow_y
    k = clamp(1 - (sy - y) / 600)
    out = ellipse(x, sy + 4, 100 * s * k, 14 * s * k, "#05141A", 0.35 * k) if shadow else ""
    tf = 6 * math.sin(t * 4) if tufo is None else tufo
    return out + (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">'
                  f'{pombo(pose, t, expr=expr, face=face, bico=coo(t), blink=(t % 3.3) < 0.12, tufo=tf)}</g>')


def vac(t, x, y=958, olhos="normal", look=(0, 0), s=0.68):
    return at(x, y, aspirador(t, olhos, look), s)


def vac_top(y=958, s=0.68):
    return y - 150 * s


def plant(t, x, y=FEET + 5, s=0.82, **kw):
    kw.setdefault("folha_nova", 1.0)
    kw.setdefault("flor", 1.0)
    return at(x, y, planta(t, **kw), s)


def slot(t, bend=0.0, op=1.0):
    return star_slot(t, bend, op)


# ---------- 1. gancho ----------
def s_gancho(t):
    w = pine(t, lights=0.95) + slot(t)
    w += plant(t, 330, atencao=1.0) + vac(t, 1690, olhos="atento", look=(-1, -0.8))
    w += bird(t, 1460, expr="surpreso")
    y = FEET - 90 * bump(t, 0.35, 0.55)
    rot = -5 + 2 * math.sin(t * 3)
    w += cat(t, 760, y, "shock" if t < 2.6 else "sad", rot=rot if t < 2.6 else 0)
    over = ""
    op = 1 - ease((t - 3.2) / 0.4)
    if op > 0.01:
        k = 1 + 0.12 * math.exp(-t * 6) * math.cos(t * 18)
        over += (f'<g opacity="{op:.2f}" transform="translate(960,108) scale({k:.3f})">'
                 '<rect x="-520" y="-82" width="1040" height="164" rx="48" fill="#FFF4DC" stroke="#4A2A14" stroke-width="8"/>'
                 f'<text x="0" y="34" font-family="{FONT}" font-weight="bold" font-size="100" fill="#C0272D" text-anchor="middle">Falta a estrela!</text></g>')
    cam = (kf(t, [(0, 1010), (2.0, 1010), (4, 960)]), kf(t, [(0, 500), (2.0, 500), (4, 540)]), kf(t, [(0, 1.15), (2.0, 1.19), (4, 1.0)]))
    return w, over, cam


# ---------- 2. enfeitar ----------
def s_enfeitar(t):
    a, b = E_HANG
    n = 11 + (t >= a) + (t >= b)
    lights = 0.12 + 0.83 * ease((t - E_FREE) / 0.4)
    w = pine(t, n_baubles=n, lights=lights)
    if t >= E_FREE:
        w += slot(t, op=ease((t - E_FREE - 0.3) / 0.5))
    # planta a dar instruções com as folhas
    w += plant(t, 330, aceno=math.sin(t * 5) if t < E_WRAP else 0, tremor=1.0 if E_WRAP + 0.4 <= t < E_WRAP + 2 else 0)

    # Mochi
    x, y, rot, expr, flip, sx, sy = 730.0, float(FEET), 0.0, "happy", 1, 1.0, 1.0
    hold = ""
    if t < a:
        x = kf(t, [(4.0, 730), (a - 0.3, 900)])
        bob, rot = walk_bob(t, 2.6, 16)
        y += bob
        y -= 70 * bump(t, a - 0.45, 0.6)
        rot += 10 * bump(t, a - 0.45, 0.7)
        hx, hy = 1050 - (1 - ease((t - a + 0.45) / 0.45)) * (1050 - (x + 150)), 854 - (1 - ease((t - a + 0.45) / 0.45)) * 120
        hold = bauble(hx, hy, "#B77BD8", 1.1)
    elif t < 8.2:
        x = kf(t, [(a, 900), (a + 0.3, 900), (7.0, 730)])
        y -= 55 * bump(t, a + 0.1, 0.45)
    elif t < E_WRAP:
        expr = "normal"
        y -= 60 * bump(t, E_WRAP - 0.7, 0.7)
        rot = 12 * bump(t, E_WRAP - 0.7, 0.7)
    elif t < E_PULL:
        u = t - E_WRAP
        rot = 14 * math.sin(u * 7) * math.exp(-u * 0.9)
        flip = -1 if (u < 1.0 and int(u * 6) % 2) else 1
        expr = "shock" if u < 1.2 else ("ko" if u < 2.2 else "angry")
        y -= 45 * bump(t, E_WRAP, 0.5)
        sy = 1 - 0.05 * ease((u - 2.0) / 0.4)
    elif t < E_FREE:
        u = (t - E_PULL) / (E_FREE - E_PULL)
        flip = -1 if int(u * 9) % 2 else 1
        expr = "ko"
        x = 730 + 40 * math.sin(u * math.pi * 3)
        y -= 60 * math.sin(math.pi * u)
    else:
        expr = "ko" if t < E_FREE + 0.45 else "happy"
        rot = 9 * math.sin(t * 16) * (1 - ease((t - E_FREE) / 0.6))
        y -= 80 * bump(t, E_FREE + 0.6, 0.55)
    w += cat(t, x, y, expr, rot=rot, flip=flip, sx=sx, sy=sy)

    # luzes: do chão para o Mochi e dele para o pinheiro
    if t < E_WRAP:
        w += '<path d="M840 975 q40 -34 80 -4 t80 2 t80 -6" fill="none" stroke="#1E3A30" stroke-width="8" stroke-linecap="round"/>'
        for i in range(7):
            px, py = 848 + i * 37, 968 + 10 * math.sin(i * 2.3)
            c = ("#FFE08A", "#FF9E8A", "#9FE3FF")[i % 3]
            w += glow(px, py, 28, c, 1.5, 4) + ellipse(px, py, 9, 11, c, 1, 'stroke="#4A3018" stroke-width="2.5"')
    elif t < E_FREE:
        k = ease((t - E_WRAP) / 0.9) * (1 - ease((t - E_PULL - 0.1) / (E_FREE - E_PULL - 0.1)))
        spin = (t - E_PULL) * 6 if t > E_PULL else 0.0
        w += fairy_lights(t, x, y - 10, k, spin)
    hx2, hy2 = bend_pt(*BAUBLES[12][:2], 0)
    # pombo leva a última bola até ao ramo
    px = kf(t, [(4, 1470), (b - 1.3, 1470), (b - 0.1, 1350), (b + 0.3, 1350), (b + 1.4, 1470)])
    py = kf(t, [(4, FEET), (b - 1.3, FEET), (b - 0.1, 860), (b + 0.3, 860), (b + 1.4, FEET)])
    flying = b - 1.3 <= t < b + 1.4
    w += bird(t, px, py, "voar" if flying else "parado", shadow_y=FEET, expr="feliz" if E_WRAP + 0.3 <= t < E_PULL else None)
    if t < b:
        u = ease((t - b + 0.5) / 0.5)
        w += bauble(lerp(px - 112, PX + hx2, u), lerp(py - 150, PY + hy2 + 4, u), "#F6C343")
    # aspirador com o caixote das bolas; puxa o fio e solta o Mochi
    vx = kf(t, [(4, 1690), (E_PULL - 1.0, 1690), (E_PULL, 1030), (E_PULL + 0.2, 1030), (E_FREE + 0.2, 1330), (15.8, 1690)])
    olhos = "atento" if E_PULL - 1.0 <= t < E_PULL else ("turbo" if E_PULL <= t < E_FREE else "feliz")
    if E_PULL <= t < E_FREE:
        w += f'<path d="M{x + 120:.0f} {y - 150:.0f} Q{(x + vx) / 2:.0f} {y - 60:.0f} {vx - 120:.0f} 930" fill="none" stroke="#1E3A30" stroke-width="8"/>'
    w += vac(t, vx, 972, olhos, (-1, -0.2))
    if t < E_PULL - 1.0:
        w += crate(vx + 10, vac_top(972), 0, 0.55)
        w += bauble(vx - 25, vac_top(972) - 90, "#E5534B") + bauble(vx + 30, vac_top(972) - 96, "#5AA9E6")
    w += hold
    for t0, sx_, sy_ in ((a, 1050, 854), (b, PX + hx2, PY + hy2)):
        q = fade(t, t0, t0 + 1.0, 0.1, 0.5)
        w += sparkle(sx_ + 34, sy_ - 30, 1.2, q) + sparkle(sx_ - 36, sy_ - 8, 0.8, q)
    if t >= E_FREE:
        q = fade(t, E_FREE, E_FREE + 1.5, 0.15, 0.6)
        for i, (qx, qy) in enumerate(((1010, 820), (1340, 760), (1090, 600), (1290, 520), (1180, 420))):
            w += sparkle(qx, qy, 1.5 + 0.3 * math.sin(t * 8 + i), q)
    over = caption(fade(t, 4.3, 7.0), "Cada um ajudava um pouco", y=120)
    over += caption(fade(t, 10.0, 13.0), "As luzes quiseram ajudar também", y=120)
    over += caption(fade(t, 14.5, 16.0, 0.3, 0.3), "Só faltava o topo", y=120)
    cam = (kf(t, [(4, 960), (8.2, 960), (10, 850), (13, 850), (14.6, 1010)]),
           kf(t, [(4, 540), (8.2, 540), (10, 650), (13, 650), (14.6, 540)]),
           kf(t, [(4, 1.0), (8.2, 1.06), (10, 1.3), (13, 1.34), (14.6, 1.06)]))
    return w, over, cam


# ---------- 3. escada de caixotes ----------
CX = 720
CH = 150


def s_escada(t):
    bend = 0.0
    w = pine(t) + slot(t, op=0.8)
    w += sky_star(t, *SKY_STAR, wink=1.0 if S_LAND + 1.2 <= t < S_LAND + 2.0 else 0.0)
    w += plant(t, 300, atencao=1.0 if t < S_FALL else 0.0, tremor=1.0 if S_LAND <= t < S_LAND + 0.8 else 0.0)
    w += bird(t, 1460, expr="feliz" if t > S_LAND + 0.8 else None, rot=-6 * bump(t, S_LAND + 1.1, 0.4) - 6 * bump(t, S_LAND + 1.6, 0.4))
    w += vac(t, 1690, look=(-1, -1 if t < S_FALL else 0.6), olhos="atento" if S_WOBBLE <= t < S_LAND else "normal")

    sway = 0.0
    if S_WOBBLE <= t < S_FALL:
        sway = math.sin((t - S_WOBBLE) * 9.5) * ease((t - S_WOBBLE) / 1.0)
    stack = []
    scatter = [(540, 0), (930, 62), (840, -18), (1010, 104)]        # onde cada caixote acaba
    for i, c in enumerate(S_CRATES):
        base = FEET - CH * i
        if t < c - 0.7:
            continue
        sq, rot = 1.0, 0.0
        if t < c:
            u = (t - c + 0.7) / 0.7
            x, y = lerp(150, CX, u), lerp(base - 120, base, u) - 260 * math.sin(math.pi * u)
            rot = -90 * (1 - u)
        elif t < S_FALL:
            x, y = CX + sway * 16 * (i + 0.3) + (6 if i % 2 else -6), base
            sq = 1 - 0.14 * bump(t, c, 0.3)
            rot = sway * 2.6 * i
        else:
            u = clamp((t - S_FALL) / (0.9 - 0.12 * (3 - i)))
            tx, trot = scatter[i]
            x = lerp(CX + 6, tx, u)
            y = lerp(base, FEET + (12 if i else 8), u * u) - 80 * math.sin(math.pi * u)
            rot = lerp(0, trot if i else 0, u)
        stack.append((i, x, y, rot, sq))
    # o primeiro caixote do chão é onde o Mochi aterra: desenha-se depois dele
    for i, x, y, rot, sq in stack:
        if t < S_FALL or i:
            w += crate(x, y, rot, 1.0, sq)

    x, y, rot, expr, sx, sy = 520.0, float(FEET), 0.0, "happy", 1.0, 1.0
    if t < 17.9:
        expr = "shock" if t < 17.0 else "happy"
        y -= 70 * bump(t, 17.0, 0.6)
    elif t < S_JUMPS[0] - 0.4:
        x = 420
        x = lerp(520, 420, ease((t - 17.9) / 0.4))
        y -= 24 * sum(bump(t, c, 0.35) for c in S_CRATES)
        expr = "normal" if t < S_CRATES[-1] + 0.3 else "happy"
    elif t < S_REACH - 0.2:
        pos = [(420, FEET)] + [(CX, FEET - CH * (i + 1)) for i in range(4)]
        x, y = pos[0]
        for i, j in enumerate(S_JUMPS):
            if t >= j + 0.45:
                x, y = pos[i + 1]
            elif t >= j:
                u = (t - j) / 0.45
                x, y = lerp(pos[i][0], pos[i + 1][0], u), lerp(pos[i][1], pos[i + 1][1], u) - 90 * math.sin(math.pi * u)
                rot = 9 * math.sin(math.pi * u)
            elif t >= j - 0.2:
                sy, sx = 1 - 0.1 * bump(t, j - 0.2, 0.25), 1 + 0.07 * bump(t, j - 0.2, 0.25)
        expr = "angry"
    elif t < S_WOBBLE:
        x, y = CX, FEET - CH * 4
        u = bump(t, S_REACH - 0.2, 0.9)
        y -= 85 * u
        sy, sx = 1 + 0.14 * u, 1 - 0.07 * u
        rot = 7 * u
        expr = "happy" if u > 0.2 else "shock"
    elif t < S_FALL:
        x, y = CX + sway * 62, FEET - CH * 4 + 6 * abs(sway)
        rot = sway * 13
        expr = "shock"
    elif t < S_LAND:
        u = clamp((t - S_FALL) / (S_LAND - S_FALL))
        x, y = lerp(CX + 40, 540, u), lerp(FEET - CH * 4, FEET - 20, u * u) - 90 * math.sin(math.pi * u)
        rot = -340 * ease(u) if u < 0.999 else 0
        rot = -25 * math.sin(math.pi * u)
        expr = "shock"
    else:
        x, y = 540, FEET - 20
        u = t - S_LAND
        sy, sx = 1 - 0.2 * math.exp(-u * 5) * math.cos(u * 14), 1 + 0.12 * math.exp(-u * 5) * math.cos(u * 14)
        expr = "ko" if u < 1.0 else "sad"
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy, shadow=(y > 900))
    if t >= S_FALL:
        for i, x_, y_, rot_, sq in stack:
            if i == 0:
                if t >= S_LAND - 0.15:
                    w += crate(x_, y_, 0, 1.28, 1 - 0.14 * bump(t, S_LAND, 0.3))
                else:
                    w += crate(x_, y_, rot_, lerp(1.0, 1.28, clamp((t - S_FALL) / 0.7)), sq)
    if S_LAND <= t < S_LAND + 1.1:
        for i in range(3):
            a = t * 6 + i * 2.1
            w += f'<path d="{star_path(540 + 130 * math.cos(a), 420 + 30 * math.sin(a), 22)}" fill="#FFE46B" stroke="#8A5A1A" stroke-width="4"/>'
    for c in S_CRATES:
        q = fade(t, c, c + 0.5, 0.05, 0.3)
        if q > 0:
            w += "".join(ellipse(CX + d * (100 + 60 * (t - c)), FEET - 6, 30, 14, "#C9BFA8", 0.45 * q) for d in (-1, 1))

    cam = (kf(t, [(16, 1010), (17.8, 850), (18.5, 700), (26, 740), (28.6, 700), (29.6, 760)]),
           kf(t, [(16, 540), (17.6, 0), (18.4, 30), (19.0, 560), (21.8, 560), (23.2, 330), (25.0, 10), (S_FALL, 30), (S_LAND, 640),
                  (29.5, 640), (30.4, 270)]),
           kf(t, [(16, 1.06), (17.6, 0.94), (19.0, 1.0), (21.8, 1.0), (25.0, 0.95), (S_FALL, 0.95), (S_LAND, 1.15), (29.5, 1.18), (30.4, 0.76)]))
    over = burst(fade(t, S_LAND, S_LAND + 1.0, 0.05, 0.4), 1340, 330, "PUM!", 84, r=150)
    over += caption(fade(t, 16.5, 18.6), "No céu havia uma perfeita", y=1010)
    over += caption(fade(t, 20.0, 22.6), "Era só chegar lá", y=120)
    over += caption(fade(t, S_REACH, S_REACH + 1.6), "Quase...", y=1010)
    over += caption(fade(t, 29.3, 31.0, 0.3, 0.3), "Era mais longe do que parecia", y=1010)
    return w, over, cam


# ---------- 4. poça ----------
QX, QY = 640, 975


def s_poca(t):
    broken = kf(t, [(P_SPLASH, 0), (P_SPLASH + 0.15, 1.0), (37.2, 0.7), (38.8, 0.08), (P_TAP, 0.08), (P_TAP + 0.2, 0.95), (41.0, 0.5),
                    (P_SHAKE + 0.2, 0.8), (43.4, 0.05)])
    w = pine(t) + slot(t, op=0.8) + sky_star(t, *SKY_STAR)
    w += plant(t, 110, tremor=1.0 if P_SPLASH <= t < P_SPLASH + 0.8 else 0.0)
    w += puddle(t, QX, QY, 1.0, broken, (P_SPLASH, P_TAP + 0.15, P_SHAKE + 0.2))

    x, y, rot, expr, sx, sy, sh = 300.0, float(FEET), 0.0, "normal", 1.0, 1.0, True
    if t < P_SEE:
        x = kf(t, [(31, 150), (P_SEE, 300)])
        bob, rot = walk_bob(t, 1.8, 9)
        y += bob
        expr = "sad"
    elif t < 33.2:
        expr = "shock"
        y -= 70 * bump(t, P_SEE, 0.45)
    elif t < P_JUMP:
        expr = "happy" if t < 34.0 else "angry"
        u = ease((t - 33.9) / 0.4)
        sy, sx = 1 - 0.18 * u, 1 + 0.1 * u
        rot = 5 * math.sin(t * 22) * u                     # rabinho a abanar antes do salto
    elif t < P_SPLASH:
        u = (t - P_JUMP) / (P_SPLASH - P_JUMP)
        x, y = lerp(300, 650, u), lerp(FEET, QY + 4, u) - 260 * math.sin(math.pi * u)
        rot = 22 * (u - 0.35)
        sy, sx = 1.08, 0.94
        expr = "happy"
        sh = False
    else:
        x, y, sh = 650.0, QY + 4.0, False
        u = t - P_SPLASH
        sy = 1 - 0.16 * math.exp(-u * 5) * math.cos(u * 14) - 0.05
        sx = 2 - sy - 0.05
        expr = "shock" if t < 37.0 else "sad"
        if 38.0 <= t < P_TAP:
            expr = "happy"
            rot = 7 * bump(t, 38.6, 0.7)
        if P_TAP - 0.25 <= t < P_TAP + 0.2:
            expr = "angry"
            y -= 65 * bump(t, P_TAP - 0.25, 0.45)
        if P_SHAKE <= t < P_SHAKE + 1.0:
            expr = "sleep"
            rot = 11 * math.sin(t * 38) * (1 - (t - P_SHAKE))
            sx *= 1 + 0.05 * math.sin(t * 38)
    wet = ""
    if P_SPLASH <= t < P_SHAKE + 0.6:
        wet = ('<g transform="translate(206,90) rotate(24)"><path d="M-40 0 Q0 -30 42 0 Q0 30 -40 0Z" fill="#9CC45A" stroke="#4A6A24" '
               'stroke-width="5"/><path d="M-36 0 L32 0" stroke="#4A6A24" stroke-width="3"/></g>')
        for i, (dx, dy) in enumerate(((112, 180), (268, 172), (150, 250), (240, 300), (190, 130))):
            v = (t * 0.8 + i * 0.23) % 1
            wet += ellipse(dx, dy + 70 * v, 6, 10, "#A9C8F5", 1 - v, 'stroke="#2C4576" stroke-width="2"')
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy, shadow=sh, extra=wet)
    if t >= P_SPLASH:
        # borda de água à frente das patas
        w += f'<path d="M{QX - 200} {QY + 2} Q{QX} {QY + 46} {QX + 200} {QY + 2} Q{QX} {QY + 22} {QX - 200} {QY + 2}Z" fill="#3E5C92" opacity="0.92"/>'
        w += f'<path d="M{QX - 160} {QY + 14} Q{QX} {QY + 40} {QX + 170} {QY + 10}" fill="none" stroke="#CFE0FF" stroke-width="5" stroke-linecap="round" opacity="0.7"/>'
    w += drops(QX, QY - 10, (t - P_SPLASH) / 1.1, 30, 420, 360)
    w += drops(QX, QY - 10, (t - P_TAP - 0.15) / 0.9, 16, 260, 220)
    w += drops(650, 760, (t - P_SHAKE - 0.1) / 0.9, 22, 400, 200)
    laugh = 36.8 <= t < 38.4
    px = kf(t, [(31, 1320), (35.8, 1320), (36.8, 1080)])
    w += bird(t, px, FEET + 10, "andar" if 35.8 <= t < 36.8 else "parado", expr="feliz" if t >= 36.8 else None,
              rot=(9 * math.sin(t * 17) if laugh else 0))
    cam = (kf(t, [(31, 640), (P_JUMP, 610), (P_SPLASH + 0.3, 690), (43, 720)]),
           kf(t, [(31, 700), (33.5, 750), (P_JUMP - 0.3, 740), (P_JUMP + 0.3, 600), (P_SPLASH, 610), (P_SPLASH + 0.6, 690)]),
           kf(t, [(31, 1.22), (33.5, 1.4), (P_JUMP - 0.3, 1.34), (P_JUMP + 0.3, 1.12), (P_SPLASH, 1.14), (P_SPLASH + 0.6, 1.2), (39, 1.3), (44, 1.36)]))
    over = burst(fade(t, P_SPLASH, P_SPLASH + 1.1, 0.05, 0.4), 1500, 300, "CHUÁ!", 80, r=155, color="#2F5C9E", rot=7)
    over += caption(fade(t, P_SEE + 0.2, P_JUMP - 0.1), "Uma estrela no chão!", y=120)
    over += caption(fade(t, 37.0, 39.0), "Peguei... água", y=120)
    over += caption(fade(t, 41.8, 43.9, 0.3, 0.3), "Era só o reflexo", y=120)
    return w, over, cam


# ---------- 5. lanterna ----------
LX, LY = 620, 372


def s_lanterna(t):
    bend = 0.0
    if L_BEND <= t < L_SPRING:
        bend = -0.86 * ease((t - L_BEND) / 1.5)
        if t > L_BEND + 1.5:
            bend += 0.02 * math.sin(t * 30)
    elif t >= L_SPRING:
        u = t - L_SPRING
        bend = -0.86 * math.exp(-u * 2.6) * math.cos(u * 11)

    w = pine(t, bend=bend) + sky_star(t, *SKY_STAR)
    w += plant(t, 260, atencao=1.0 if t < L_BEND else 0.0, tremor=1.0 if L_SPRING <= t < L_SPRING + 1 else 0.0)
    w += bird(t, 1490, expr="surpreso" if L_BEND + 0.6 <= t < 55.5 else None, rot=10 * bump(t, L_SPRING, 0.7))
    w += vac(t, 1710, look=(-1, -0.7), olhos="atento" if L_BEND <= t < 55 else "normal")

    x, y, rot, expr, sx, sy = 520.0, float(FEET), 0.0, "normal", 1.0, 1.0
    if t < L_JUMPS[0] - 0.4:
        x = kf(t, [(44, 470), (45.0, LX)])
        bob, rot = walk_bob(t, 2.6, 12)
        y += bob if t < 45.0 else 0
        rot = rot if t < 45.0 else -5
        expr = "happy"
    elif t < L_GRAB + 0.5:
        x = LX
        expr = "angry"
        for j, hgt in ((L_JUMPS[0], 55), (L_JUMPS[1], 80), (L_GRAB, 110)):
            y -= hgt * bump(t, j, 0.6)
            q = bump(t, j - 0.22, 0.26)
            sy, sx = sy - 0.12 * q, sx + 0.08 * q
            if j <= t < j + 0.6:
                sy, sx = 1 + 0.06 * bump(t, j, 0.6), 0.97
        if t >= L_GRAB + 0.3:
            expr = "happy"
    elif t < L_THROW:
        x = kf(t, [(L_GRAB + 0.6, LX), (L_THROW - 0.2, 850)])
        bob, rot = walk_bob(t, 3.0, 18)
        y += bob if t < L_THROW - 0.2 else 0
        expr = "happy"
        q = bump(t, L_THROW - 0.25, 0.3)
        sy, sx = 1 - 0.13 * q, 1 + 0.09 * q
    elif t < L_BEND:
        x = 850
        y -= 90 * bump(t, L_THROW, 0.55) + 70 * bump(t, L_TOP + 0.1, 0.5)
        expr = "happy"
    elif t < L_SPRING:
        x = 850
        u = ease((t - L_BEND - 0.9) / 0.6)
        expr = "normal" if t < L_BEND + 0.7 else "shock"
        sy, sx = 1 - 0.2 * u, 1 + 0.14 * u
    else:
        x = kf(t, [(L_SPRING, 850), (L_SPRING + 0.8, 660)])
        y -= 150 * bump(t, L_SPRING, 0.8)
        rot = -18 * bump(t, L_SPRING, 0.9)
        expr = "shock" if t < 55.8 else "sad"
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy)

    # a lanterna
    col = "#F2B84B"
    if t < L_GRAB + 0.25:
        sw = 8 * math.sin(t * 2.2) + 30 * sum(math.sin((t - j - 0.35) * 14) * math.exp(-(t - j - 0.35) * 3) for j in L_JUMPS if t > j + 0.35)
        lx, ly, ls = LX + sw, LY, 1.35
        w += f'<path d="M{LX} 292 Q{LX + sw / 2:.0f} 310 {lx:.0f} {ly - 68:.0f}" fill="none" stroke="#2A1E2A" stroke-width="6"/>'
    else:
        head = (x, y - 496 * sy)
        if t < L_GRAB + 0.6:
            u = ease((t - L_GRAB - 0.25) / 0.35)
            lx, ly = lerp(LX, head[0], u), lerp(LY, head[1], u)
            w += f'<path d="M{LX} 292 q{20 * math.sin(t * 20):.0f} 30 6 70" fill="none" stroke="#2A1E2A" stroke-width="6"/>'
        elif t < L_THROW:
            lx, ly = head
            w += f'<path d="M{LX} 292 q{8 * math.sin(t * 3):.0f} 25 4 62" fill="none" stroke="#2A1E2A" stroke-width="6"/>'
        elif t < L_TOP:
            u = (t - L_THROW) / (L_TOP - L_THROW)
            lx, ly = lerp(850, PX, u), lerp(FEET - 496, 252, u) - 220 * math.sin(math.pi * u)
        elif t < L_SPRING:
            tx, ty = top_pos(bend)
            lx, ly = tx, ty - 44 + 16 * bump(t, L_TOP, 0.3)
        else:
            u = clamp((t - L_SPRING) / 2.8)
            tx, ty = top_pos(-0.86)
            lx = lerp(tx, 1500, ease_out(u)) + 30 * math.sin(t * 4) * u
            ly = lerp(ty - 44, -150, ease_out(u))
        ls = 1.35 if t < L_SPRING else lerp(1.35, 0.55, clamp((t - L_SPRING) / 2.8))
    w += lantern(lx, ly, ls, col, t)
    if L_TOP <= t < L_BEND + 0.3:
        q = fade(t, L_TOP, L_BEND + 0.3, 0.1, 0.3)
        w += sparkle(PX - 100, 220, 1.6, q) + sparkle(PX + 105, 270, 1.2, q) + sparkle(PX + 50, 140, 0.9, q)

    cam = (kf(t, [(44, 620), (48.6, 650), (50.4, 960), (52, 960), (53.6, 870), (L_SPRING + 0.2, 870), (55.2, 960)]),
           kf(t, [(44, 620), (48.6, 620), (50.4, 500), (52, 500), (53.6, 640), (L_SPRING, 640), (55.0, 330), (57, 300)]),
           kf(t, [(44, 1.2), (48.6, 1.24), (50.4, 1.02), (52, 1.04), (53.6, 1.22), (L_SPRING, 1.24), (55.0, 0.86)]))
    over = burst(fade(t, L_SPRING, L_SPRING + 1.1, 0.05, 0.4), 420, 330, "BOING!", 70, r=155, color="#7A3A9E", rot=-9)
    over += caption(fade(t, 44.4, 47.0), "Uma lanterna também brilha", y=120)
    over += caption(fade(t, 51.4, 53.0), "Ficou ótimo!", y=120)
    over += caption(fade(t, 55.2, 57.0, 0.3, 0.3), "Pesada demais", y=120)
    return w, over, cam


# ---------- 6. triste ----------
def s_triste(t):
    w = pine(t, lights=0.45) + slot(t, op=0.45) + sky_star(t, *SKY_STAR, halo=0.6)
    u = ease((t - 57.3) / 1.0)
    x, rot = 790.0, 0.0
    expr = "sad"
    sy, sx = 1 - 0.13 * u, 1 + 0.07 * u
    if t >= 61.8:
        rot = -6 * ease((t - 61.8) / 0.8)
        expr = "normal" if t >= 63.0 else "sad"
    if t >= 64.4:
        expr = "happy"
    # o aspirador traz a planta até junto dele
    vx = kf(t, [(57, 80), (58.4, 80), (60.6, 455)])
    w += vac(t, vx, 962, "normal" if t < 60.8 else "feliz", (1, -0.2))
    w += plant(t, vx, vac_top(962) + 8, 0.74, toque=ease((t - 60.9) / 0.9), lado=1, aceno=0.5 * math.sin(t * 4) if t > 63 else 0)
    w += cat(t, x, FEET, expr, rot=rot, sx=sx, sy=sy)
    px = kf(t, [(57, 1560), (61.4, 1560), (63.4, 1085)])
    w += bird(t, px, FEET + 8, "andar" if 61.4 <= t < 63.4 else ("pousado" if t >= 63.9 else "parado"),
              rot=-7 * ease((t - 63.9) / 0.6), expr="normal" if t < 64.6 else "feliz")
    over = caption(fade(t, 57.8, 61.0), "Talvez o topo fique vazio", y=120)
    over += caption(fade(t, 62.6, 65.4, 0.4, 0.3), "Mas ele não estava sozinho", y=120)
    cam = (kf(t, [(57, 800), (60, 730), (63, 790), (65.5, 800)]),
           kf(t, [(57, 690), (60, 680), (65.5, 660)]),
           kf(t, [(57, 1.3), (60, 1.36), (63, 1.2), (65.5, 1.16)]))
    return w, over, cam


# ---------- 7. juntos ----------
SC = (1050, 545)            # onde a estrela se monta
ST = 1.08


def gift(t, i, t0, src):
    """Ponta i: sai de `src` em t0, fica à espera no seu lugar e junta-se em G_JOIN."""
    if t < t0:
        return ""
    u = ease((t - t0) / 0.9)
    a = math.radians(STAR_A[i])
    join = ease((t - G_JOIN) / 0.9)
    gap = 66 * (1 - join)
    dx, dy = math.cos(a) * gap * ST, math.sin(a) * gap * ST + 7 * math.sin(t * 3 + i * 2) * (1 - join)
    x, y = lerp(src[0], SC[0] + dx, u), lerp(src[1], SC[1] + dy, u) - 140 * math.sin(math.pi * u)
    out = piece(i, x, y, STAR_A[i] + 360 * (1 - u), ST * (0.55 + 0.45 * u))
    q = fade(t, t0 + 0.8, t0 + 1.6, 0.1, 0.4)
    return out + sparkle(x + 90 * math.cos(a), y + 90 * math.sin(a) - 20, 1.1, q)


def s_juntos(t):
    lit = ease((t - G_LIGHT) / 0.5)
    w = pine(t, lights=0.45 + 0.3 * lit) + sky_star(t, *SKY_STAR, halo=0.6)
    # aspirador com a planta
    shake = 9 * math.sin(t * 40) * bump(t, G_FOIL - 0.5, 0.55) + 65 * (1 - ease((t - 65.5) / 1.1))
    w += vac(t, 390 + shake, 962, "turbo" if G_FOIL - 0.5 <= t < G_FOIL + 0.4 else ("feliz" if t > G_JOIN else "atento"), (1, -0.6))
    w += plant(t, 390 + shake, vac_top(962) + 8, 0.74, tremor=1.0 if G_LEAF - 0.6 <= t < G_LEAF else 0.0,
               atencao=1.0 if t >= G_JOIN else 0.0)
    # Mochi
    x, y, rot, expr, sx, sy = 630.0, float(FEET), 0.0, "normal", 1.0, 1.0
    if t < 66.6:
        x = kf(t, [(65.5, 790), (66.6, 630)])
    if G_LEAF + 0.4 <= t < G_FEATHER:
        expr = "shock" if t < G_LEAF + 1.1 else "happy"
    elif G_FEATHER <= t < G_FOIL:
        expr = "shock" if t < G_FEATHER + 0.7 else "happy"
    elif G_FOIL <= t < G_SCARF - 1.2:
        expr = "happy"
        y -= 40 * bump(t, G_FOIL + 0.4, 0.4)
    elif G_SCARF - 1.2 <= t < G_SCARF:
        expr = "normal"
        rot = 8 * math.sin((t - G_SCARF + 1.2) * 5) * 0.6
        sy = 1 - 0.07 * bump(t, G_SCARF - 0.6, 0.6)
    elif G_SCARF <= t < G_JOIN:
        expr = "happy"
        y -= 80 * bump(t, G_SCARF, 0.55)
    elif G_JOIN <= t:
        expr = "shock" if G_LIGHT <= t < G_LIGHT + 0.9 else "happy"
        y -= 75 * bump(t, G_LIGHT + 1.0, 0.55) + 60 * bump(t, G_LIGHT + 1.7, 0.5)
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    # pombo arranca uma pena do tufo
    flinch = bump(t, G_FEATHER - 0.1, 0.5)
    walking = t < 66.7
    w += bird(t, kf(t, [(65.5, 1085), (66.7, 1320)]), FEET + 8 - 40 * flinch,
              "andar" if walking else ("parado" if t < G_JOIN else "convencido"), face=1 if walking else -1,
              expr="surpreso" if G_FEATHER - 0.1 <= t < G_FEATHER + 0.6 else ("feliz" if t > G_LIGHT else None),
              rot=12 * flinch, tufo=25 * flinch)
    # a estrela
    if t < G_JOIN + 0.9:
        w += gift(t, 1, G_LEAF, (450, 560))
        w += gift(t, 3, G_FEATHER, (1280, 750))
        w += gift(t, 0, G_FOIL, (460, 900))
        w += gift(t, 4, G_FOIL + 0.35, (460, 900))
        w += gift(t, 2, G_SCARF, (630, 800))
    else:
        rot_ = 5 * math.sin((t - G_JOIN - 0.9) * 2.4)
        k = 1 + 0.12 * bump(t, G_JOIN + 0.9, 0.4) + 0.1 * bump(t, G_LIGHT, 0.45)
        w += handmade_star(t, SC[0], SC[1] + 6 * math.sin(t * 2), ST * k, rot_, lit)
    if G_JOIN + 0.55 <= t < G_JOIN + 0.9:
        w += handmade_star(t, *SC, ST, 0, 0) if t >= G_JOIN + 0.85 else star_core(SC[0], SC[1], ST * spring(t - G_JOIN - 0.55))
    if G_LIGHT <= t < G_LIGHT + 1.6:
        q = fade(t, G_LIGHT, G_LIGHT + 1.6, 0.1, 0.6)
        for i in range(9):
            a = i * 0.7
            r = 190 + 90 * (t - G_LIGHT)
            w += sparkle(SC[0] + r * math.cos(a), SC[1] + r * 0.8 * math.sin(a), 1.5, q)
    over = burst(fade(t, G_FEATHER - 0.05, G_FEATHER + 0.8, 0.05, 0.3), 1600, 420, "PLIC!", 62, r=115, rot=8)
    over += burst(fade(t, G_FOIL, G_FOIL + 0.9, 0.05, 0.3), 400, 330, "PUF!", 66, r=120, color="#2F5C9E", rot=-8)
    over += caption(fade(t, 65.9, 68.3), "Cada um deu um pedacinho", y=120)
    over += caption(fade(t, 68.8, 70.6), "Uma folha. Uma pena.", y=120)
    over += caption(fade(t, 70.9, 72.6), "Dois papéis brilhantes", y=120)
    over += caption(fade(t, 73.1, 75.3), "E o cachecol dele", y=120)
    over += caption(fade(t, 76.6, 78.9, 0.4, 0.3), "Torta. Colorida. Perfeita.", y=120)
    cam = (kf(t, [(65.5, 830), (72.3, 830), (73.0, 780), (74.6, 780), (75.8, 890)]),
           kf(t, [(65.5, 650), (73, 670), (74.6, 670), (75.8, 620)]),
           kf(t, [(65.5, 1.16), (72.3, 1.2), (73.2, 1.28), (74.6, 1.28), (75.8, 1.2), (79, 1.3)]))
    return w, over, cam


# ---------- 8. topo ----------
TOPO_STAR = (PX + 4, 240)
STS = 0.7


def s_topo(t):
    on = ease((t - U_LIGHTS) / 0.4)
    w = pine(t, lights=0.6 + 0.4 * on) + sky_star(t, *SKY_STAR)
    if t < U_PLACE:
        w += slot(t, op=0.8)
    w += plant(t, 420, atencao=1.0, aceno=math.sin(t * 6) * ease((t - U_LIGHTS) / 0.3))
    # torre de amigos: aspirador, caixote, Mochi
    vx = kf(t, [(79, 520), (81.2, 975)])
    rolling = t < 81.2
    bob = 5 * math.sin(t * 15) if rolling else 0.0
    w += vac(t, vx, 978, "feliz" if t > U_LIGHTS else "atento", (1, -1))
    top = vac_top(978)
    w += crate(vx + 4, top + 8 + bob * 0.3, bob * 0.3, 0.8)
    feet = top + 8 - 120 + bob
    expr = "happy"
    rot = bob * 0.6
    sy = 1 + 0.07 * ease((t - 81.2) / 0.4) * (1 - ease((t - U_TAKE - 0.2) / 0.4))
    if U_TAKE <= t < U_LIGHTS:
        expr = "normal"
    feet -= 45 * bump(t, U_LIGHTS + 0.5, 0.5)
    w += cat(t, vx, feet, expr, s=1.2, rot=rot, sy=sy, shadow=False)
    head_star = (vx + 4, feet - 1.2 * 320 * sy - 55)

    # o pombo leva-a até lá acima
    if t < U_TAKE - 0.9:
        px, py, pose = 1520, FEET + 8, "parado"
    elif t < U_TAKE:
        u = ease((t - U_TAKE + 0.9) / 0.9)
        px, py, pose = lerp(1520, head_star[0] + 190, u), lerp(FEET + 8, head_star[1] + 200, u), "voar"
    elif t < U_PLACE:
        u = ease((t - U_TAKE) / (U_PLACE - U_TAKE))
        px, py, pose = lerp(head_star[0] + 190, TOPO_STAR[0] + 180, u), lerp(head_star[1] + 200, TOPO_STAR[1] + 170, u) - 70 * math.sin(math.pi * u), "voar"
    elif t < 84.6:
        px, py, pose = TOPO_STAR[0] + 180 - 26 * bump(t, U_PLACE + 0.5, 0.35), TOPO_STAR[1] + 170, "voar"
    else:
        u = ease((t - 84.6) / 1.0)
        px, py, pose = lerp(TOPO_STAR[0] + 180, 1490, u), lerp(TOPO_STAR[1] + 170, FEET + 8, u), "voar" if u < 0.999 else "convencido"
    w += bird(t, px, py, pose, face=-1, shadow_y=FEET + 8, expr="feliz" if t >= U_LIGHTS else None)

    if t < U_TAKE:
        sx_, sy_, srot = head_star[0], head_star[1], 4 * math.sin(t * 7) if rolling else 0
    elif t < U_PLACE:
        u = ease((t - U_TAKE) / (U_PLACE - U_TAKE))
        sx_, sy_ = lerp(head_star[0], TOPO_STAR[0], u), lerp(head_star[1], TOPO_STAR[1], u) - 90 * math.sin(math.pi * u)
        srot = 14 * u
    else:
        sx_, sy_ = TOPO_STAR
        srot = kf(t, [(U_PLACE, 14), (U_PLACE + 0.6, 24), (U_PLACE + 0.8, -3)]) if t < U_PLACE + 0.8 else -3 + 10 * math.sin((t - U_PLACE - 0.8) * 14) * math.exp(-(t - U_PLACE - 0.8) * 3)
    w += handmade_star(t, sx_, sy_, STS, srot, 0.45 + 0.55 * on)
    if t >= U_LIGHTS:
        q = fade(t, U_LIGHTS, U_LIGHTS + 2.0, 0.2, 0.5)
        for i in range(12):
            a = i * 0.524 + t
            r = 150 + 130 * ease((t - U_LIGHTS) / 1.2)
            w += sparkle(TOPO_STAR[0] + r * math.cos(a), TOPO_STAR[1] + r * math.sin(a), 1.4, q)
    over = caption(fade(t, 79.4, 81.8), "Agora, lá em cima", y=1010)
    over += caption(fade(t, 84.7, 86.0, 0.3, 0.3), "Chegou!", y=120)
    cam = (kf(t, [(79, 860), (81.6, 1060), (84.4, 1130), (86, 1150)]),
           kf(t, [(79, 640), (81.6, 590), (83.4, 430), (84.6, 440), (86, 520)]),
           kf(t, [(79, 1.05), (81.6, 1.06), (83.4, 1.28), (84.6, 1.2), (86, 1.08)]))
    return w, over, cam


# ---------- 9. brilho ----------
def s_brilho(t):
    w = pine(t, lights=1.0)
    w += handmade_star(t, TOPO_STAR[0], TOPO_STAR[1], STS, -3 + 2 * math.sin(t * 1.6), 1.0)
    u = (t - 89.3) / 1.3
    if 0 < u < 1:
        x, y = lerp(120, 900, u), lerp(230, 430, u)
        w += f'<path d="M{x - 220 * (1 - u * 0.4):.0f} {y - 56 * (1 - u * 0.4):.0f} L{x:.0f} {y:.0f}" stroke="#FFF6C8" stroke-width="7" stroke-linecap="round" opacity="{math.sin(math.pi * u) * 0.8:.2f}"/>'
        w += f'<path d="{star_path(x, y, 22, 0.3, 0, 4)}" fill="#FFF6C8" opacity="{math.sin(math.pi * u):.2f}"/>'
    w += glow(1000, 920, 430, "#FFD98A", 0.9, 8)
    w += plant(t, 510, toque=1.0, lado=1)
    lean = ease((t - 88.0) / 1.0)
    w += cat(t, 780, FEET, "sleep" if t >= 90.0 else "happy", rot=-6 * lean, sy=0.9, sx=1.05)
    w += bird(t, 1400, FEET + 8, "pousado", expr="feliz" if t > 90 else None, rot=-6 * lean)
    w += vac(t, 1670, 970, "feliz" if t < 90.4 else "fechado", (-1, -0.5))
    over = ""
    if t >= MSG:
        k = spring(t - MSG)
        op = ease((t - MSG) / 0.3)
        over = (f'<g opacity="{op:.2f}" transform="translate(960,110) scale({max(k, 0.001):.3f})">'
                '<rect x="-600" y="-80" width="1200" height="160" rx="48" fill="#FFF4DC" stroke="#4A2A14" stroke-width="8"/>'
                '<rect x="-578" y="-60" width="1156" height="120" rx="34" fill="none" stroke="#E0A23E" stroke-width="5"/>'
                f'<text x="0" y="28" font-family="{FONT}" font-weight="bold" font-size="78" fill="#6B2E1E" text-anchor="middle">Feito junto, brilha mais</text></g>')
    cam = (kf(t, [(86, 1090), (88.5, 1040), (92, 1030)]), kf(t, [(86, 540), (92, 515)]), kf(t, [(86, 1.08), (88.5, 1.0), (92, 1.05)]))
    return w, over, cam


def end_card(t):
    if t < T["cartao"]:
        return ""
    op = 1.0                                     # corte limpo por baixo do escurecimento
    out = (f'<g opacity="{op:.2f}"><defs><linearGradient id="fimEs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1440"/>'
           '<stop offset="0.7" stop-color="#2E3470"/><stop offset="1" stop-color="#5A4A7E"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#fimEs)"/>'
           '<path d="M0 930 Q480 870 960 915 T1920 905 L1920 1080 L0 1080Z" fill="#2C5E4C"/>')
    for i in range(70):
        x, y = (i * 277 + 40) % W, (i * 131) % 760 + 20
        out += f'<circle cx="{x}" cy="{y}" r="{2 + i % 3}" fill="#FFF3C4" opacity="{0.4 + 0.35 * math.sin(t * 2 + i):.2f}"/>'
    out += lantern(130, 130, 1.0, "#F59A4C", t) + lantern(1790, 130, 1.0, "#E96A5A", t)
    out += handmade_star(t, 960, 195, 1.05, 4 * math.sin(t * 1.8), 1.0)
    out += (f'<text x="960" y="450" font-family="{FONT}" font-weight="bold" font-size="100" fill="#FFF6EA" text-anchor="middle">Obrigado por ver</text>'
            '<rect x="560" y="520" width="800" height="120" rx="60" fill="#D8343A" stroke="#4A2A14" stroke-width="6"/>'
            f'<text x="960" y="602" font-family="{FONT}" font-weight="bold" font-size="62" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text></g>')
    u = ease((t - T["cartao"]) / 0.8)
    out += f'<g opacity="{op:.2f}">' + plant(t, 1610, 975, 0.8, aceno=math.sin(t * 4)) + bird(t, 1350, 978, "parado", expr="feliz") + vac(t, 760 + 220 * u, 990, "feliz", (0, -1), 0.6) + "</g>"
    hop = 60 * bump(t, 94.2, 0.55)
    out += cat(t, 390, 975 - hop, "happy", s=1.35, op=op, rot=3 * math.sin(t * 2.5))
    return out


SCENES = [("gancho", s_gancho), ("enfeitar", s_enfeitar), ("escada", s_escada), ("poca", s_poca), ("lanterna", s_lanterna),
          ("triste", s_triste), ("juntos", s_juntos), ("topo", s_topo), ("brilho", s_brilho)]
DIPS = ("escada", "poca", "lanterna", "triste", "topo", "brilho", "cartao")


def dip(t):
    op = 0.0
    for n in DIPS:
        c = T[n]
        if c - 0.3 <= t < c + 0.3:
            op = max(op, (0.45 if n == "escada" else 0.85) * (1 - abs(t - c) / 0.3))
    if t > TOTAL - 0.8:
        op = max(op, ease((t - (TOTAL - 0.8)) / 0.8))
    return f'<rect width="{W}" height="{H}" fill="#070A1E" opacity="{op:.2f}"/>' if op > 0.01 else ""


def frame_svg(t):
    head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
    if t >= T["cartao"]:
        return head + end_card(t) + dip(t) + "</svg>"
    name = [n for n, _ in SCENES if T[n] <= t][-1]
    world, over, (cx, cy, z) = dict(SCENES)[name](t)
    body = sky(t) + hills(t) + string_lanterns(t) + ground(t) + world + fireflies(t)
    body = f'<g transform="translate({W / 2},{H / 2}) scale({z:.4f}) translate({-cx:.1f},{-cy:.1f})">{body}</g>'
    return f'{head}{body}{over}{end_card(t)}{dip(t)}</svg>'


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p + ".tmp")
        os.replace(p + ".tmp", p)


def mini():
    """Miniatura 1280x720: o Mochi de olhos arregalados, o pinheiro sem estrela e um título curto."""
    t = 0.62
    world = pine(t, lights=1.0) + slot(t) + cat(t, 1590, 1010, "shock", s=1.85, rot=-4, mouth=0.0)
    body = sky(t) + hills(t) + string_lanterns(t) + ground(t) + world + fireflies(t)
    title = (f'<g font-family="{FONT}" font-weight="bold" text-anchor="middle" stroke-linejoin="round">'
             f'<text x="500" y="215" font-size="150" fill="none" stroke="#2A1208" stroke-width="30">FALTA A</text>'
             f'<text x="500" y="215" font-size="150" fill="#FFF4DC">FALTA A</text>'
             f'<text x="500" y="385" font-size="164" fill="none" stroke="#2A1208" stroke-width="32">ESTRELA!</text>'
             f'<text x="500" y="385" font-size="164" fill="#FFD84A">ESTRELA!</text></g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 {W} {H}">'
           f'<g transform="translate(960,540) scale(1.15) translate(-1060,-600)">{body}</g>{title}</svg>')
    tmp = os.path.join(os.environ.get("MOCHI_PREV", DIR), "mini_estrela.png")
    cairosvg.svg2png(bytestring=svg.encode(), write_to=tmp)
    from PIL import Image
    out = os.path.abspath(os.path.join(DIR, "..", "imagens", "mini_estrela.jpg"))
    Image.open(tmp).convert("RGB").save(out, quality=92)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "mini":
        mini()
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        out_dir = os.environ.get("MOCHI_PREV", DIR)
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(out_dir, f"prev_estrela_{s}.png"))
        sys.exit()
    shutil.rmtree(FRAMES, ignore_errors=True)
    os.makedirs(FRAMES)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=12)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_estrela.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_estrela.wav")), "-vf", MOCHI_VF, "-c:v", "libx264",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-crf", "21", "-maxrate", "3200k", "-bufsize", "6400k", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)
