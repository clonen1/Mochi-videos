"""'Praia' (1920x1080, 24 fps, 92 s). O Mochi quer o castelo de areia perfeito. Mensagem: hoje já fizeste o suficiente.

chegada (0-10) | castelo (10-23) | vento (23-35) | mar (35-47) | pombo (47-57) | nada (57-65.5) | juntos (65.5-76) | sol (76-86) | cartão
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF, mochi  # noqa: F401  (o Mochi é desenhado por mochi(...), via M)
from mochi_longo import FONT, FPS, H, M, W, burst, caption, clamp, ease, ease_out, fade, lerp, sparkle, spring, walk_bob
from mochi_props_chuva import thought
from mochi_props_pombo import pombo
from mochi_props_praia import (beach, bucket, castle, crumbs, flag, gust, light, little_castle, shell, splash, wave)
from tempos_praia import *  # noqa: F401,F403

DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_praia")
FEET = 935
CX, CY = 1080, 925          # base do castelo
S = 1.5                     # escala do Mochi
FLAG_TOP = 212              # altura (acima de CY) onde se espeta a bandeira no castelo grande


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


def cat(t, x, y, expr="normal", s=S, **kw):
    kw.setdefault("mouth", meow(t))
    return M(t, x, y, s, expr, **kw)


def bird(t, x, y, pose="parado", face=-1, s=1.0, expr=None, rot=0.0, flag_in_beak=False, shell_in_beak=False, shadow_y=None):
    sy = y if shadow_y is None else shadow_y
    k = clamp(1 - (sy - y) / 500)
    out = f'<ellipse cx="{x:.0f}" cy="{sy + 4:.0f}" rx="{105 * s * k:.0f}" ry="{14 * s * k:.0f}" fill="#000" opacity="{0.16 * k:.2f}"/>'
    out += (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({s})">'
            f'{pombo(pose, t, expr=expr, face=face, bico=coo(t), blink=(t % 3.3) < 0.12, tufo=6 * math.sin(t * 4))}</g>')
    # ponta do bico (ver mochi_props_pombo)
    bx, by = {"voar": (-190, -172), "pousado": (-146, -166), "convencido": (-140, -226)}.get(pose, (-150, -197))
    px, py = x - face * bx * s, y + by * s
    if flag_in_beak:
        out += f'<g transform="translate({px - face * 44:.0f},{py + 34:.0f})">{flag(t, 0.6, ang=face * 52, s=0.9)}</g>'
    if shell_in_beak:
        out += shell(px, py + 8, 0.8)
    return out


def at(x, y, inner):
    return f'<g transform="translate({x:.0f},{y:.0f})">{inner}</g>'


# ---------- luz ----------
def ambiente(t):
    ouro = kf(t, [(0, 0.0), (47, 0.04), (57, 0.12), (62, 0.34), (68, 0.55), (74, 0.74), (79, 0.92), (86, 1.0)])
    vento = kf(t, [(0, 0.35), (23, 0.35), (24.5, 1.0), (30, 0.9), (31, 0.35), (47, 0.4), (60, 0.2), (76, 0.08), (92, 0.05)])
    sun = kf(t, [(0, 200), (60, 230), (76, 360), (86, 458), (92, 470)])
    return ouro, vento, sun


# ---------- 1. chegada ----------
def s_chegada(t):
    x = kf(t, [(0, 330), (A_IN, 760)])
    y, rot, expr = float(FEET), 0.0, "normal"
    if t < A_IN:
        bob, rot = walk_bob(t, 3.0, 16)
        y += bob
        expr = "happy"
    elif t < 5.9:
        rot = 4 * math.sin((t - A_IN) * 3.4)       # olha em volta
    else:
        expr = "happy"
        y -= 45 * bump(t, 9.0, 0.5)
    w = cat(t, x, y, expr, rot=rot)
    if t < A_IN:
        w += at(x + 178, y - 108 + 6 * math.sin(t * 9), bucket(12 * math.sin(t * 6), 0.95))
    else:
        u = ease((t - A_IN) / 0.5)
        w += at(lerp(x + 178, x + 245, u), lerp(FEET - 108, FEET - 48, u), bucket(0, 0.95))
    k = spring(t - A_DREAM[0]) * (1 - ease((t - A_DREAM[1] + 0.3) / 0.3))
    inner = f'<g transform="translate(0,62) scale(0.52)">{castle()}{at(0, -FLAG_TOP, flag(t))}</g>' + sparkle(-110, -50, 1.1) + sparkle(112, -30, 0.9)
    w += thought(1220, 350, inner, k, (880, 520))
    over = caption(fade(t, 0.4, 3.0), "Praia fora de época")
    over += caption(fade(t, 3.3, 5.8), "Só o vento e ele")
    over += caption(fade(t, 6.2, 9.7), "Hoje: o castelo perfeito")
    return w, over


# ---------- 2. castelo ----------
def built(t):
    base = sum(ease((t - p) / 0.35) for p in C_PATS) / 3
    towers = [ease((t - b - 0.55) / 0.35) for b in C_BUCKET]
    return base, towers


def s_castelo(t):
    base, (l, r, m) = built(t)
    x, y, rot, expr, sx, sy = 715.0, float(FEET), 0.0, "normal", 1.0, 1.0
    bx, by, brot = 1005.0 + 0, FEET - 48.0, 0.0
    bx = 1460.0 if t >= C_BUCKET[-1] + 1.0 else bx
    if t < C_BUCKET[0] - 0.7:
        bx = 520.0
        for p in C_PATS:
            if p - 0.35 <= t < p + 0.25:
                y -= 70 * bump(t, p - 0.35, 0.35)
                rot = 11 * bump(t, p - 0.35, 0.6)
                if t >= p:
                    sy, sx = 0.9, 1.07
        expr = "happy" if t > C_PATS[-1] + 0.3 else "angry"
    elif t < C_FLAG - 0.9:
        expr = "angry"
        bx = 520.0
        for i, b in enumerate(C_BUCKET):
            tx = CX + (-122, 122, 0)[i]
            ty = CY - (150, 150, 205)[i]
            if b - 0.7 <= t < b + 1.0:
                if t < b:                       # leva o balde e vira-o
                    u = ease((t - b + 0.7) / 0.7)
                    bx, by = lerp(520, tx, u), lerp(FEET - 48, ty - 70, u) - 120 * math.sin(math.pi * u)
                    brot = 180 * u
                elif t < b + 0.55:
                    bx, by, brot = tx, ty - 70 + 70 * ease((t - b) / 0.18), 180
                else:                           # levanta o balde: torre!
                    u = ease((t - b - 0.55) / 0.45)
                    bx, by, brot = lerp(tx, 520, u), lerp(ty, FEET - 48, u) - 150 * math.sin(math.pi * u), 180 - 180 * u
                rot = 8 * bump(t, b - 0.6, 1.2)
                y -= 45 * bump(t, b - 0.55, 0.55)
            if b + 0.8 <= t < b + 1.35:
                expr = "happy"
    else:
        bx = 520.0
        expr = "happy"
        if t < C_FLAG:
            y -= 90 * bump(t, C_FLAG - 0.7, 0.75)
            rot = 12 * bump(t, C_FLAG - 0.7, 0.75)
        else:
            y -= 60 * bump(t, C_FLAG + 0.9, 0.5)
    w = at(CX, CY, castle(base, l, r, m))
    if C_FLAG - 0.9 <= t:
        u = ease((t - C_FLAG + 0.9) / 0.9)
        fx, fy = lerp(840, CX, u), lerp(FEET - 150, CY - FLAG_TOP, u) - 130 * math.sin(math.pi * u)
        flg = at(fx, fy, flag(t, 0.35, ang=-25 * (1 - u)))
    else:
        flg = ""
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy) + flg + at(bx, by, bucket(brot, 0.95))
    for p in C_PATS:
        w += crumbs(CX - 120, CY - 20, (t - p) / 0.6)
    for i, b in enumerate(C_BUCKET):
        w += crumbs(CX + (-122, 122, 0)[i], CY - 50, (t - b - 0.1) / 0.6, 120)
    if t >= C_FLAG:
        k = fade(t, C_FLAG, C_FLAG + 2.8, 0.3, 0.6)
        for i, (px, py, s) in enumerate([(1290, 640, 1.4), (900, 590, 1.0), (1210, 520, 1.1), (1340, 780, 0.9)]):
            w += sparkle(px, py, s * (0.75 + 0.25 * math.sin(t * 6 + i)), k)
    over = caption(fade(t, 10.3, 13.0), "Primeiro, a muralha")
    over += caption(fade(t, 14.2, 18.9), "Uma torre. Duas. Três.")
    over += caption(fade(t, 20.5, 22.8), "Perfeito.")
    return w, over


# ---------- 3. vento ----------
def s_vento(t):
    erode = kf(t, [(24.6, 0), (25.8, 0.4), (27.6, 0.45), (29.4, 0.9), (V_FIX[0], 0.9), (V_FIX[0] + 0.5, 0.62), (V_FIX[1], 0.62),
                   (V_FIX[1] + 0.5, 0.3), (V_FIX[2], 0.3), (V_FIX[2] + 0.5, 0.0)])
    x, y, rot, expr, sx, sy, flip = 715.0, float(FEET), 0.0, "happy", 1.0, 1.0, 1
    if V_GUST[0] <= t < V_SHIELD:
        expr = "shock"
        rot = 7 * ease((t - V_GUST[0]) / 0.5) + 1.5 * math.sin(t * 17)
    elif V_SHIELD <= t < V_FACE:
        u = ease((t - V_SHIELD) / 0.8)
        x = lerp(715, 800, u)
        y -= 90 * bump(t, V_SHIELD, 0.8)
        expr = "angry"
        sx = 1 + 0.1 * u
        rot = 9 + 2 * math.sin(t * 14)
    elif V_FACE <= t < 30.6:
        x = lerp(800, 640, ease_out((t - V_FACE) / 0.7))
        y -= 100 * bump(t, V_FACE, 0.7)
        expr = "ko" if t < 29.8 else "sad"
        rot = -14 * bump(t, V_FACE, 1.0) + (8 * math.sin(t * 28) if 29.8 <= t < 30.5 else 0)    # sacode a areia
    elif 30.6 <= t:
        x = lerp(640, 715, ease((t - 30.6) / 0.4))
        expr = "angry"
        for p in V_FIX:
            if p - 0.3 <= t < p + 0.3:
                y -= 65 * bump(t, p - 0.3, 0.35)
                rot = 11 * bump(t, p - 0.3, 0.6)
                if t >= p:
                    sy, sx = 0.9, 1.07
        if t >= 33.7:
            expr = "happy"
    wind = ambiente(t)[1]
    fang = kf(t, [(23, 0), (24.6, 34), (25.8, 46), (29.4, 66), (31.2, 38), (33.3, 6)])
    fy = CY - lerp(FLAG_TOP, 128, clamp(erode * 1.2))
    w = at(CX, CY, castle(erode=erode)) + at(CX, fy, flag(t, wind, ang=fang + 4 * math.sin(t * 13) * wind))
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy, flip=flip)
    roll = kf(t, [(23, 0), (V_GUST[0], 0), (26.5, 1)])
    w += at(lerp(1460, 2200, roll), FEET - 48 - 40 * abs(math.sin(roll * 11)), bucket(roll * 900, 0.95))
    if V_FACE <= t < 29.9:
        for i in range(26):
            px = x - 80 + (i * 37) % 170
            py = y - 420 + (i * 53) % 210 + 120 * max(0, t - 29.2) ** 2 * 3
            w += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{4 + i % 4}" fill="#E6C88F" stroke="#8A6236" stroke-width="2"/>'
    for p in V_FIX:
        w += crumbs(CX + 120, CY - 40, (t - p) / 0.6)
    over = burst(fade(t, V_GUST[0], V_GUST[0] + 1.5, 0.1, 0.5), 400, 300, "VUUU!", 70, r=150, color="#3E5C86", rot=-8)
    over += burst(fade(t, V_FACE, V_FACE + 1.1, 0.05, 0.4), 1450, 320, "PFFF!", 70, r=145, rot=7)
    over += caption(fade(t, 23.3, 25.6), "O vento tinha opiniões")
    over += caption(fade(t, 26.0, 28.1), "Ele fez de muralha")
    over += caption(fade(t, 31.0, 34.6), "Tudo bem. Outra vez.")
    return w, over


# ---------- 4. mar ----------
def s_mar(t):
    reach = kf(t, [(35, 0.0), (S_SEE - 0.8, 0.0), (S_SEE + 0.4, 0.22), (38.6, 0.16), (S_HIT + 0.35, 1.0), (41.1, 0.96), (S_BACK + 0.6, 0.0)])
    melt = ease((t - S_HIT + 0.05) / 0.9)
    x, y, rot, expr, sx, sy = 715.0, float(FEET), 0.0, "happy", 1.0, 1.0
    if t < S_SEE:
        rot = 4 * math.sin(t * 3)
        y -= 18 * abs(math.sin(t * 4))
    elif t < 38.6:
        expr = "shock"
        y -= 70 * bump(t, S_SEE, 0.5)
    elif t < S_HIT - 0.2:
        expr = "angry"                 # fica à frente, a ralhar com o mar
        x = lerp(715, 800, ease((t - 38.6) / 0.5))
        rot = 5 * math.sin(t * 16)
    elif t < S_BACK:
        u = clamp((t - S_HIT + 0.2) / 0.9)
        x = lerp(800, 560, ease_out(u))
        y -= 230 * math.sin(math.pi * u)
        rot = -16 * math.sin(math.pi * u)
        expr = "shock"
    else:
        x = lerp(560, 750, ease((t - 43.4) / 1.6))
        if 43.4 <= t < 45.0:
            bob, rot = walk_bob(t, 2.0, 9)
            y += bob
        expr = "sad"
    w = at(CX, CY, castle(melt=melt))
    flx = lerp(CX, 1175, ease((t - S_HIT) / 1.4))
    fly = kf(t, [(S_HIT, CY - FLAG_TOP), (S_HIT + 0.5, CY - 60), (S_HIT + 1.4, CY - 40)])
    fang = kf(t, [(S_HIT, 0), (S_HIT + 0.5, 60), (41.4, 25), (S_BACK + 0.4, 16)])
    w += at(flx, fly, flag(t, 0.4, ang=fang))
    front = cat(t, x, y, expr, rot=rot, sx=sx, sy=sy, shadow=reach < 0.5)
    w += front + wave(t, reach)
    w += splash(CX, CY - 40, (t - S_HIT) / 1.1)
    over = burst(fade(t, S_HIT, S_HIT + 1.4, 0.05, 0.5), 1500, 290, "CHUÁ!", 76, r=150, color="#2F6C9E", rot=6)
    over += caption(fade(t, 35.3, 37.2), "Agora sim")
    over += caption(fade(t, 37.7, 39.8), "O mar também quis ver")
    over += caption(fade(t, 43.0, 46.6), "Ficou um montinho")
    return w, over


# ---------- 5. pombo ----------
def s_pombo(t):
    x, y, rot, expr, sx, sy = 750.0, float(FEET), 0.0, "sad", 1.0, 1.0
    has = t >= P_GRAB
    if t < P_LAND:
        px = kf(t, [(47, 2150), (P_LAND, 1370)])
        py = kf(t, [(47, 340), (P_LAND, FEET)])
        bd = dict(pose="voar", face=-1, shadow_y=FEET)
    elif t < P_GRAB:
        px = kf(t, [(P_LAND, 1370), (49.5, 1370), (P_GRAB, 1325)])
        py = FEET
        bd = dict(pose="andar" if 49.5 <= t else "parado", face=-1)
    elif t < P_FLY:
        px, py = 1325, FEET
        bd = dict(pose="convencido", face=1)
    else:
        px = kf(t, [(P_FLY, 1325), (55.2, 2250)])
        py = FEET - 380 * ease((t - P_FLY) / 2.2) + 20 * math.sin(t * 6)
        bd = dict(pose="voar", face=1, shadow_y=FEET)
    if P_LAND - 0.3 <= t < P_GRAB:
        expr = "shock" if t < 49.8 else "angry"
    elif P_GRAB <= t < P_FLY:
        expr = "shock"
        y -= 80 * bump(t, P_GRAB + 0.1, 0.5)
    elif P_FLY <= t < 54.8:
        u = (t - P_FLY) / 2.5
        x = lerp(750, 1380, ease(u))
        bob, rot = walk_bob(t, 4.0, 34)
        y += bob
        rot += 5
        expr = "angry"
    elif t >= 54.8:
        x = 1380
        expr = "sad"
        sy = 1 - 0.05 * ease((t - 55.6) / 0.8)
    w = at(CX, CY, castle(melt=1.0))
    if not has:
        w += at(1175, CY - 40, flag(t, 0.4, ang=16))
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    w += bird(t, px, py, flag_in_beak=has, **bd)
    over = caption(fade(t, 47.4, 49.7), "Só faltava ele")
    over += caption(fade(t, 50.9, 53.3), "A bandeirinha não!")
    over += caption(fade(t, 54.6, 56.8), "Foi-se")
    return w, over


# ---------- 6. nada ----------
def s_nada(t):
    x = kf(t, [(57, 940), (N_SIT, 860)])
    y, rot, expr = float(FEET), 0.0, "sad"
    if t < N_SIT:
        bob, rot = walk_bob(t, 2.0, 8)
        y += bob
    u = ease((t - N_SIT) / 0.8)
    sy, sx = 1 - 0.13 * u, 1 + 0.07 * u
    if N_GIVE + 0.5 <= t:
        expr = "shock" if t < N_GIVE + 1.4 else "normal"
        rot = 4 * ease((t - N_GIVE - 0.5) / 0.4)
    elif N_BACK + 1.2 <= t:
        expr = "angry" if t < 62.6 else "sad"
    w = at(420, CY - 10, f'<g transform="scale(0.75)">{castle(melt=1.0)}</g>')
    w += cat(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    carrying = t < N_GIVE
    if t >= N_BACK:
        if t < N_BACK + 1.4:
            px = kf(t, [(N_BACK, 2150), (N_BACK + 1.4, 1480)])
            py = kf(t, [(N_BACK, 420), (N_BACK + 1.4, FEET)])
            w += bird(t, px, py, "voar", shadow_y=FEET, flag_in_beak=True)
        else:
            px = kf(t, [(N_BACK + 1.7, 1480), (N_GIVE - 0.1, 1270)])
            pose = "andar" if N_BACK + 1.7 <= t < N_GIVE - 0.1 else "parado"
            w += bird(t, px, FEET, pose, flag_in_beak=carrying, expr="feliz" if t >= N_GIVE + 0.6 else None,
                      rot=-14 * bump(t, N_GIVE - 0.2, 0.7))
    if not carrying:
        v = ease((t - N_GIVE) / 0.45)
        w += at(1075, lerp(FEET - 150, FEET + 6, v), flag(t, 0.2, ang=lerp(-50, 4, v)))
    over = caption(fade(t, 57.5, 60.1), "Já não sobrava nada")
    over += caption(fade(t, 63.6, 65.4), "Ou quase nada")
    return w, over


# ---------- 7. juntos ----------
LX = 1080


def s_juntos(t):
    k = 0.28 * ease((t - J_PATS[0]) / 0.3) + 0.24 * ease((t - J_PATS[1]) / 0.3) + 0.24 * ease((t - J_PATS[2]) / 0.3) + 0.24 * ease((t - J_PATS[3]) / 0.3)
    x, y, rot, expr, sx, sy = 780.0, float(FEET), 0.0, "normal", 1.0, 1.0
    for p in J_PATS:
        if p - 0.35 <= t < p + 0.3:
            y -= 55 * bump(t, p - 0.35, 0.35)
            rot = 11 * bump(t, p - 0.35, 0.65)
            expr = "happy"
            if t >= p:
                sy, sx = 0.92, 1.05
    if t >= J_FLAG - 0.9:
        expr = "happy"
        if t < J_FLAG:
            rot = 10 * bump(t, J_FLAG - 0.8, 0.9)
            y -= 50 * bump(t, J_FLAG - 0.8, 0.8)
        y -= 60 * bump(t, J_DONE + 0.5, 0.55)
    # pombo: vai buscar uma concha, pousa-a, e dá o toque final
    shell_set = t >= J_SHELL + 0.5
    if t < 66.2:
        px, pose, face, carry = 1350, "parado", -1, False
    elif t < 67.5:
        px, pose, face, carry = kf(t, [(66.2, 1350), (67.5, 1600)]), "andar", 1, False
    elif t < J_SHELL + 0.4:
        px, pose, face, carry = kf(t, [(67.6, 1600), (J_SHELL + 0.4, 1265)]), "andar", -1, True
    else:
        px = kf(t, [(J_SHELL + 0.6, 1265), (J_SHELL + 1.5, 1370)])
        pose, face, carry = "parado", -1, False
        if t >= J_DONE + 0.2:
            pose = "convencido"
    peck = -16 * bump(t, J_SHELL + 0.25, 0.55) - 12 * bump(t, J_PATS[2] - 0.2, 0.4) - 12 * bump(t, J_PATS[3] - 0.2, 0.4)
    cast = at(LX, CY, little_castle(k, ease((t - J_SHELL - 0.45) / 0.35) if shell_set else 0))
    if t < J_FLAG - 0.9:
        fx, fy, fa = 975, FEET + 6, 4
    else:
        u = ease((t - J_FLAG + 0.9) / 0.9)
        fx, fy, fa = lerp(975, LX, u), lerp(FEET + 6, CY - 120, u) - 150 * math.sin(math.pi * u), lerp(4, -7, u)
    w = cat(t, x, y, expr, rot=rot, sx=sx, sy=sy) + cast
    w += at(fx, fy, flag(t, 0.12, ang=fa))
    w += bird(t, px, FEET, pose, face=face, rot=peck, shell_in_beak=carry)
    for p in J_PATS:
        w += crumbs(LX - 40, CY - 30, (t - p) / 0.6, 110)
    if t >= J_DONE:
        q = fade(t, J_DONE, J_DONE + 2.4, 0.3, 0.7)
        w += sparkle(1190, 700, 1.3, q) + sparkle(970, 660, 0.9, q) + sparkle(1150, 610, 0.8, q)
    over = caption(fade(t, 66.0, 68.6), "Desta vez, a dois")
    over += caption(fade(t, 69.2, 71.7), "Sem pressa")
    over += caption(fade(t, 73.1, 75.8), "Pequeno. Torto. Deles.")
    return w, over


# ---------- 8. pôr do sol ----------
def s_sol(t):
    u = ease((t - 76) / (E_SIT - 76 + 0.4))
    x = lerp(780, 800, u)
    sy, sx = 1 - 0.1 * u, 1 + 0.05 * u
    rot = lerp(0, 6, ease((t - 82.6) / 1.4))
    expr = "happy" if t >= 82.0 else "normal"
    if E_WAVE[0] + 0.7 <= t < E_WAVE[0] + 1.9:
        expr = "shock"
    if t >= 84.6:
        expr = "sleep"
    reach = 0.58 * bump(t, E_WAVE[0], E_WAVE[1] - E_WAVE[0])
    w = wave(t, reach, 620, 1620)
    w += cat(t, x, FEET, expr, rot=rot, sx=sx, sy=sy)
    w += at(LX, CY, little_castle(1, 1)) + at(LX, CY - 120, flag(t, 0.08, ang=-7))
    bx = kf(t, [(76, 1370), (77.2, 1360)])
    w += bird(t, bx, FEET, "pousado" if t >= E_SIT + 0.3 else "parado", rot=-5 * ease((t - 82.8) / 1.4),
              expr="feliz" if t >= 83.4 else "normal")
    over = caption(fade(t, 76.4, 78.9), "O céu abriu ao fim do dia")
    if t >= E_MSG:
        k = spring(t - E_MSG)
        op = ease((t - E_MSG) / 0.3)
        over += (f'<g opacity="{op:.2f}" transform="translate(960,170) scale({max(k, 0.001):.3f})">'
                 '<rect x="-690" y="-86" width="1380" height="172" rx="50" fill="#FFF4DC" stroke="#4A2A14" stroke-width="8"/>'
                 '<rect x="-668" y="-65" width="1336" height="130" rx="36" fill="none" stroke="#E0A23E" stroke-width="5"/>'
                 f'<text x="0" y="27" font-family="{FONT}" font-weight="bold" font-size="76" fill="#6B2E1E" text-anchor="middle">Hoje já fizeste o suficiente</text></g>')
    return w, over


def end_card(t):
    if t < T["cartao"]:
        return ""
    op = ease((t - T["cartao"]) / 0.7)
    out = (f'<g opacity="{op:.2f}"><defs><linearGradient id="fimPr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2F2A55"/>'
           '<stop offset="0.7" stop-color="#8A4A6C"/><stop offset="1" stop-color="#D9805C"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#fimPr)"/>'
           '<path d="M0 930 Q480 885 960 925 T1920 915 L1920 1080 L0 1080Z" fill="#E9B476"/>')
    for i in range(34):
        x, y = (i * 173 + 40) % W, (i * 97) % 520 + 30
        out += f'<circle cx="{x}" cy="{y}" r="{2 + i % 3}" fill="#FFF3C4" opacity="{0.35 + 0.3 * math.sin(t * 2 + i):.2f}"/>'
    out += (f'<text x="960" y="300" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Obrigado por ver</text>'
            '<rect x="560" y="400" width="800" height="112" rx="56" fill="#D8343A" stroke="#4A2A14" stroke-width="6"/>'
            f'<text x="960" y="478" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text>'
            f'<text x="960" y="610" font-family="{FONT}" font-size="50" fill="#FFF6EA" text-anchor="middle">Há vídeos novos toda a semana</text></g>')
    out += f'<g opacity="{op:.2f}">{at(960, 985, little_castle(1, 1))}{at(960, 865, flag(t, 0.15, ang=-7))}{bird(t, 1420, 990, "parado", s=0.95)}</g>'
    out += cat(t, 360, 990, "happy", s=1.3, op=op)
    return out


SCENES = [("chegada", s_chegada), ("castelo", s_castelo), ("vento", s_vento), ("mar", s_mar), ("pombo", s_pombo),
          ("nada", s_nada), ("juntos", s_juntos), ("sol", s_sol)]

# câmara: (tempo, zoom, foco_x, foco_y)
CAMS = {
    "chegada": [(0, 1.0, 960, 800), (4.2, 1.04, 800, 850), (10, 1.1, 950, 800)],
    "castelo": [(10, 1.12, 1000, 900), (19, 1.18, 1000, 900), (20.6, 1.28, 1040, 880), (23, 1.31, 1040, 880)],
    "vento": [(23, 1.04, 960, 880), (28.2, 1.08, 940, 880), (28.8, 1.24, 760, 850), (30.6, 1.24, 760, 850), (31.4, 1.1, 950, 900)],
    "mar": [(35, 1.08, 950, 900), (38.4, 1.0, 960, 800), (42.5, 1.0, 960, 800), (47, 1.2, 970, 900)],
    "pombo": [(47, 1.06, 1100, 880), (50.4, 1.2, 1120, 900), (52.4, 1.18, 1120, 880), (54.4, 1.0, 960, 800), (57, 1.1, 1300, 880)],
    "nada": [(57, 1.0, 960, 800), (60, 1.04, 900, 850), (62.6, 1.12, 1060, 890), (65.5, 1.25, 1060, 890)],
    "juntos": [(65.5, 1.08, 1060, 880), (72, 1.2, 1070, 890), (76, 1.25, 1070, 880)],
    "sol": [(76, 1.24, 1080, 880), (79, 1.0, 960, 760), (86, 1.08, 1100, 700)],
}


def dip(t):
    op = 0.0
    for c in (T["nada"], T["sol"]):
        if c - 0.45 <= t < c + 0.45:
            op = max(op, 0.6 * (1 - abs(t - c) / 0.45))
    if t > TOTAL - 1.0:
        op = max(op, ease((t - (TOTAL - 1.0)) / 1.0))
    return f'<rect width="{W}" height="{H}" fill="#141228" opacity="{op:.2f}"/>' if op > 0.01 else ""


def frame_svg(t):
    name = [n for n, _ in SCENES if T[n] <= t][-1]
    world, over = dict(SCENES)[name](min(t, T["cartao"] + 0.8) if name == "sol" else t)
    ouro, vento, sun = ambiente(t)
    wk = kf(t, [(0, 0.22), (V_GUST[0] - 0.4, 0.22), (V_GUST[0] + 0.3, 1.0), (26.0, 0.65), (V_GUST[1] + 0.3, 1.0), (29.4, 0.9), (30.8, 0.15),
                (47, 0.2), (60, 0.0)])
    body = beach(t, ouro, vento, sun) + world + gust(t, wk) + light(ouro)
    pts = CAMS[name]
    z = kf(t, [(p[0], p[1]) for p in pts])
    fx = kf(t, [(p[0], p[2]) for p in pts])
    fy = kf(t, [(p[0], p[3]) for p in pts])
    body = f'<g transform="translate({fx:.1f},{fy:.1f}) scale({z:.4f}) translate({-fx:.1f},{-fy:.1f})">{body}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="#2A1C14"/>{body}{over}{end_card(t)}{dip(t)}</svg>')


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        out_dir = os.environ.get("MOCHI_PREV", DIR)
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(out_dir, f"prev_praia_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=24)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_praia.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_praia.wav")), "-vf", MOCHI_VF, "-c:v", "libx264",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-crf", "21", "-maxrate", "3200k", "-bufsize", "6400k", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print(out)
