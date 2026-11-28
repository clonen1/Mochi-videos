"""'Chuva' (1920x1080, 24 fps, 96 s). O Mochi, a lista de tarefas e a planta que o ouve. Mensagem: descansar também conta.

lista (0-10) | planta (10-18) | gota (18-29) | caixa (29-40) | novelo (40-51) | conta (51-65) | sono (65-75) | manhã (75-90.5) | cartão
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF
from mochi_longo import FONT, FPS, H, INK, M, W, burst, caption, clamp, ease, ease_out, fade, lerp, sparkle, spring, walk_bob, zzz
from mochi_props_chuva import (LAMP_X, LAMP_Y, STOOL_TOP, STOOL_X, big_list, box_back, box_flat, box_front, drop, hud, light, room,
                               stool, switch_click, thought, thread, wraps, yarn)
from mochi_props_planta import planta
from tempos_chuva import *  # noqa: F401,F403

DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_chuva")
FEET = 935
PS = 1.0                      # escala da planta
MARK_T = [G_MARK, B_MARK, Y_MARK, S_MARK]


def meow(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.6:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.6)) ** 0.8
    return 0.0


def kf(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return lerp(va, vb, ease((t - a) / (b - a)))
    return pts[-1][1]


def bump(t, a, d):
    """0 -> 1 -> 0 entre a e a + d."""
    return math.sin(math.pi * (t - a) / d) if a <= t < a + d else 0.0


def nods(t, a, n=2, d=0.55):
    return abs(math.sin(math.pi * (t - a) / d)) if a <= t < a + n * d else 0.0


# ---------- luz e tempo ----------
def ambiente(t):
    noite = kf(t, [(0, 0.0), (29, 0.05), (40, 0.18), (51, 0.5), (56, 0.85), (66, 1.0)])
    manha = kf(t, [(MOON[1] + 0.9, 0.0), (T["manha"] + 1.6, 1.0)])
    chuva = kf(t, [(0, 1.0), (S_SLEEP, 1.0), (MOON[0] + 1.0, 0.0)])
    lamp = (clamp((t - LAMP_ON) / 0.25)) * (1 - ease((t - T["manha"] - 0.4) / 1.2))
    lua = ease((t - MOON[0]) / 1.4) * (1 - ease((t - T["manha"]) / 1.0))
    return noite, manha, chuva, lamp, lua


# ---------- planta ----------
def plant_state(t):
    s = dict(murcha=1.0, atencao=0.0, aceno=0.0, tremor=0.0, toque=0.0, descanso=0.0, folha_nova=0.0, flor=0.0)
    # ouve o miau: arrebita (e volta a murchar)
    s["atencao"] = fade(t, P_HEAR + 0.25, P_HEAR + 2.0, 0.25, 0.7)
    s["murcha"] = 1.0 - 0.22 * s["atencao"]
    s["tremor"] += 0.7 * bump(t, G_BONK + 0.1, 0.8) + 0.9 * bump(t, B_BURST + 0.1, 1.0)
    s["aceno"] += 0.4 * bump(t, Y_MARK - 0.2, 0.8)
    if t >= T["conta"]:
        listen = ease((t - 54.8) / 1.0)
        s["murcha"] = 1.0 - 0.28 * listen
        s["atencao"] = 0.55 * listen * (1 - ease((t - S_SLEEP) / 1.2))
        s["aceno"] += nods(t, TH[0] + 0.8, 2) * 0.9
        s["tremor"] += bump(t, TH[1] + 0.7, 1.2) * 1.0            # ri-se da caixa
        s["aceno"] += nods(t, TH[2] + 0.9, 2) * 0.9
        s["toque"] = fade(t, LEAF_PAT, LEAF_PAT + 2.6, 0.9, 0.8)
        s["aceno"] += 0.5 * (bump(t, S_FIGHT[0] + 0.9, 0.7) + bump(t, S_FIGHT[1] + 0.9, 0.7))
    if t >= S_BLANKET:
        s["toque"] = ease((t - S_BLANKET) / 1.4) * (1 - ease((t - (M_WAKE + 0.5)) / 1.0))
        s["descanso"] = ease((t - S_BLANKET - 0.6) / 1.6) * (1 - ease((t - T["manha"] - 1.0) / 1.8))
        s["murcha"] = kf(t, [(S_BLANKET, 0.72), (MOON[1], 0.4), (T["manha"] + 1.0, 0.3), (M_LEAF + 0.3, 0.0)])
    if t >= T["manha"]:
        s["folha_nova"] = ease((t - M_LEAF) / 1.6)
        s["flor"] = ease((t - M_FLOWER) / 2.0)
        s["atencao"] = 0.5 * bump(t, MEOWS[3] + 0.2, 1.3)
        s["aceno"] += nods(t, M_TICK + 0.5, 2) * 0.9 + nods(t, 89.4, 2) * 0.7
    return s


def plant(t):
    return f'<g transform="translate({STOOL_X},{STOOL_TOP - 4}) scale({PS})">{planta(t, **plant_state(t))}</g>'


# ---------- cenas: devolvem (mundo, por_cima) ----------
def mochi(t, x, y, expr="normal", s=1.6, **kw):
    kw.setdefault("mouth", meow(t))
    return M(t, x, y, s, expr, **kw)


def s_lista(t):
    x = kf(t, [(0, 120), (L_IN, 600)])
    y, rot, expr = FEET, 0.0, "normal"
    if t < L_IN:
        bob, rot = walk_bob(t, 3.2, 16)
        y += bob
        expr = "happy"
    elif t >= L_ROWS[3] + 0.3:
        expr = "angry"            # cara de quem está decidido
        y -= 60 * bump(t, L_ROWS[3] + 0.5, 0.45)
    elif t >= L_OPEN:
        expr = "happy" if (t % 1.8) < 0.7 else "normal"
        y -= 16 * sum(bump(t, r, 0.35) for r in L_ROWS)
    w = stool() + plant(t)
    w += mochi(t, x, y, expr, rot=rot)
    # rolinho que ele traz
    if t < L_OPEN:
        rx = x + 190
        w += (f'<g transform="translate({rx:.0f},{FEET - 30}) rotate({(t * 260 if t < L_IN else 0):.0f})"><circle r="30" fill="#EBD3A6" stroke="#4A2A14" stroke-width="6"/>'
              '<path d="M0 0 q10 -8 14 4 q-6 16 -22 6 q-12 -18 8 -26" fill="none" stroke="#4A2A14" stroke-width="4"/></g>')
    lop = ease((t - L_OPEN) / 0.2) * (1 - ease((t - L_CLOSE) / 0.5))
    unroll = ease_out((t - L_OPEN) / 0.9) * (1 - ease((t - L_CLOSE) / 0.5))
    reveal = sum(ease((t - r) / 0.35) for r in L_ROWS)
    over = big_list(1330, 180, unroll, reveal, op=lop)
    over += hud(ease((t - L_CLOSE - 0.2) / 0.5), [0, 0, 0, 0])
    over += caption(fade(t, 0.5, 3.3), "Tarde de chuva no sótão")
    over += caption(fade(t, 3.6, 6.9), "Hoje há muito que fazer")
    over += caption(fade(t, 7.2, 9.7), "Sobretudo a última")
    return w, over


def s_planta(t):
    x = kf(t, [(T["planta"], 600), (11.4, 900)])
    y, rot, expr = FEET, 0.0, "normal"
    if t < 11.4:
        bob, rot = walk_bob(t, 3.2, 14)
        y += bob
    elif P_HEAR + 0.9 <= t < P_HEAR + 2.2:
        expr = "happy"
        y -= 55 * bump(t, P_HEAR + 0.9, 0.5)
    elif 16.0 <= t < 17.7:
        expr = "sad"
    rot += 5 * bump(t, 12.0, 1.4)
    w = stool() + plant(t) + mochi(t, x, y, expr, rot=rot)
    if P_HEAR + 0.5 <= t < P_HEAR + 2.0:
        k = fade(t, P_HEAR + 0.5, P_HEAR + 2.0, 0.2, 0.4)
        w += sparkle(1420, 520, 1.5, k) + sparkle(1190, 500, 1.1, k) + sparkle(1440, 640, 0.9, k)
    over = hud(1.0, [0, 0, 0, 0])
    over += caption(fade(t, 10.5, 13.2), "Esta é a planta")
    over += caption(fade(t, 13.5, 15.9), "Ele jura que ela o ouve")
    over += caption(fade(t, 16.1, 18.1), "Hoje está murchinha")
    return w, over


DROP_PATH = [(18.0, (1080, 175)), (G_START, (1070, 215)), (G_JUMPS[0], (1030, 330)), (G_JUMPS[0] + 0.45, (830, 300)),
             (G_JUMPS[1], (850, 390)), (G_JUMPS[1] + 0.45, (1095, 345)), (G_BONK, (1050, 450)), (G_BONK + 0.6, (790, 400)),
             (G_BONK + 1.4, (790, 410)), (28.9, (778, 640))]


def drop_pos(t):
    return kf(t, [(a, p[0]) for a, p in DROP_PATH]), kf(t, [(a, p[1]) for a, p in DROP_PATH])


def s_gota(t):
    x = kf(t, [(18, 900), (19.5, 1000), (G_JUMPS[0], 1000), (G_JUMPS[0] + 0.9, 880), (G_JUMPS[1], 880), (G_JUMPS[1] + 0.9, 900),
               (23.9, 900), (G_BONK, 1050)])
    y, rot, expr, sx, sy = float(FEET), 0.0, "normal", 1.0, 1.0
    dx, dy = drop_pos(t)
    if G_START <= t < G_JUMPS[0]:
        expr = "angry"
        rot = 5 * math.sin(t * 15) * ease((t - G_START - 0.6) / 0.5)      # abanar antes de saltar
        sy, sx = 0.93, 1.05
    for j in G_JUMPS:
        if j <= t < j + 0.9:
            y -= 250 * bump(t, j, 0.9)
            expr = "happy"
            rot = -8 * bump(t, j, 0.9)
        elif j + 0.9 <= t < j + 1.2:
            sy, sx, expr = 0.9, 1.07, "shock"
    if 24.1 <= t < G_BONK:
        u = (t - 24.1) / (G_BONK - 24.1)
        y -= 150 * math.sin(math.pi / 2 * u)
        expr = "happy"
    elif G_BONK <= t < G_BONK + 0.7:
        expr, sx, sy, y = "shock", 1.12, 0.92, FEET - 150 + 8 * math.sin(t * 40)
    elif G_BONK + 0.7 <= t < G_BONK + 1.9:
        u = ease((t - G_BONK - 0.7) / 1.2)
        y = lerp(FEET - 150, FEET, u)
        expr = "ko"
    elif G_BONK + 1.9 <= t:
        expr = "sad" if t < 27.9 else "normal"
    w = stool() + plant(t)
    # a gota está lá fora: desenha-se antes do Mochi
    trail = f'<path d="M{dx:.0f} {dy - 90:.0f} L{dx:.0f} {dy - 30:.0f}" stroke="#E8F4FF" stroke-width="7" stroke-linecap="round" opacity="0.5"/>'
    w += trail + drop(dx, dy, 1.15 * ease((t - 18.4) / 0.5))
    w += mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    if t >= G_BONK + 0.7 and t < G_BONK + 2.1:
        w += "".join(sparkle(x + 130 * math.cos(t * 6 + i * 2.1), y - 500 + 30 * math.sin(t * 6 + i * 2.1), 1.0) for i in range(3))
    over = hud(1.0, [ease((t - G_MARK) / 0.5), 0, 0, 0], 0, t)
    over += burst(fade(t, G_BONK, G_BONK + 1.2, 0.05, 0.4), 1460, 300, "TOC!", 80, r=130, rot=7)
    over += caption(fade(t, 18.6, 21.4), "Tarefa 1: apanhar a gota")
    over += caption(fade(t, 22.0, 24.4), "Ela não colabora")
    over += caption(fade(t, 26.1, 28.8), "A gota estava lá fora")
    return w, over


BOXX = 760


def s_caixa(t):
    x = kf(t, [(29, 1050), (30.6, 520), (B_IN, 520)])
    y, rot, expr, sx, sy, flip = float(FEET), 0.0, "normal", 1.0, 1.0, 1
    inside = B_IN + 0.8 <= t < B_BURST
    if t < 30.6:
        bob, rot = walk_bob(t, 3.2, 14)
        y += bob
    elif t < B_IN:
        expr = "happy"
        sy, sx = 0.93, 1.05
        rot = 5 * math.sin(t * 15)
    elif t < B_IN + 0.8:
        u = (t - B_IN) / 0.8
        x = lerp(520, BOXX, u)
        y = lerp(FEET, FEET - 20, u) - 260 * math.sin(math.pi * u)
        expr = "happy"
    elif t < B_BURST:
        x, y = BOXX, FEET - 20
        if t < B_SQUEEZE + 0.7:
            expr = "happy"
        elif t < 34.6:
            expr = "angry"
            k = 1 if (t % 0.9) < 0.55 else 0.25
            sx, sy = 1 + 0.05 * k * math.sin(t * 13), 1 - 0.05 * k * abs(math.sin(t * 13))
            rot = 3.5 * k * math.sin(t * 9)
        else:
            expr = "happy"            # finge que cabe
            rot = 0
    elif t < B_BURST + 1.5:
        x = BOXX
        y = FEET - 130 * bump(t, B_BURST, 0.7)
        expr = "shock"
    else:
        x = BOXX
        expr = "normal" if t < 38.6 else "angry"
    w = stool() + plant(t)
    bulge = ease((t - (B_IN + 0.8)) / 0.3) * 0.5 + 0.5 * ease((t - B_SQUEEZE) / 2.0) + (0.18 * math.sin(t * 30) if 34.9 <= t < B_BURST else 0)
    if t < B_BURST:
        w += f'<g transform="translate({BOXX},{FEET + 8})">{box_back()}</g>'
    else:
        w += f'<g transform="translate({BOXX},{FEET - 4})">{box_flat(t - B_BURST)}</g>'
    w += mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy, flip=flip, shadow=not inside)
    if t < B_BURST:
        w += f'<g transform="translate({BOXX},{FEET + 8}) rotate({2 * math.sin(t * 26) if 34.9 <= t else 0:.1f})">{box_front(bulge if inside else 0)}</g>'
    if B_BURST <= t < B_BURST + 0.9:
        u = (t - B_BURST) / 0.9
        for i in range(9):
            a = -math.pi * (0.08 + 0.84 * i / 8)
            px, py = BOXX + math.cos(a) * 380 * u, FEET - 80 + math.sin(a) * 280 * u + 280 * u * u
            w += (f'<rect x="{px - 20:.0f}" y="{py - 12:.0f}" width="40" height="24" rx="4" fill="#D9A465" stroke="#4A2A14" stroke-width="4" '
                  f'transform="rotate({u * 400 + i * 40:.0f},{px:.0f},{py:.0f})" opacity="{1 - u * u:.2f}"/>')
    over = hud(1.0, [1, ease((t - B_MARK) / 0.5), 0, 0], 1, t)
    over += burst(fade(t, B_BURST, B_BURST + 1.2, 0.05, 0.4), 1100, 280, "RAAAS!", 70, r=160, rot=-6)
    over += caption(fade(t, 29.4, 31.9), "Tarefa 2: caber na caixa")
    over += caption(fade(t, 34.5, 36.0), "Cabe. Perfeitamente.")
    over += caption(fade(t, 37.2, 39.7), "A caixa encolheu")
    return w, over


def s_novelo(t):
    x = kf(t, [(40, 760), (41.4, 880)])
    y, rot, expr, sx, sy = float(FEET), 0.0, "normal", 1.0, 1.0
    if t < 41.4:
        bob, rot = walk_bob(t, 3.2, 14)
        y += bob
        expr = "happy"
    head_top = FEET - 470
    hits = Y_TOSS
    # trajetória do novelo: chão -> três toques de cabeça -> volta ao chão a rolar à volta dele
    if t < hits[0] - 0.6:
        bx, by = kf(t, [(40, 1500), (41.4, 1110)]), FEET - 46
        rr = -t * 220
    elif t < hits[0]:
        u = (t - hits[0] + 0.6) / 0.6
        bx, by = lerp(1110, 890, u), lerp(FEET - 46, head_top, u) - 260 * math.sin(math.pi * u)
        rr = t * 300
    elif t < hits[2]:
        i = 0 if t < hits[1] else 1
        u = (t - hits[i]) / (hits[i + 1] - hits[i])
        bx = 890 + (30 if i == 0 else -30) * math.sin(math.pi * u)
        by = head_top - (170 + 60 * i) * math.sin(math.pi * u)
        rr = t * 300
    elif t < Y_WRAP:
        u = (t - hits[2]) / (Y_WRAP - hits[2])
        bx, by = lerp(890, 1090, u), lerp(head_top, FEET - 46, u * u) - 200 * math.sin(math.pi * u)
        rr = t * 300
    else:
        u = t - Y_WRAP
        k = clamp(u / 2.0)
        a = u * 4.2
        r = 230 * (1 - ease((u - 1.5) / 0.8))
        bx = x + math.sin(a) * r + 215 * ease((u - 1.5) / 0.8)
        by = FEET - 46 - 60 * abs(math.sin(a * 0.5)) * (1 - k)
        rr = u * 400 * (1 - ease((u - 1.6) / 0.8))
    for h in hits:
        if h - 0.05 <= t < h + 0.3:
            sy, sx = 0.9, 1.07
    if hits[0] - 0.6 <= t < hits[2]:
        expr = "happy"
        y -= 40 * sum(bump(t, h - 0.25, 0.4) for h in hits)
    elif hits[2] <= t < Y_WRAP:
        expr = "shock"
    elif Y_WRAP <= t < Y_WRAP + 2.2:
        expr = "shock"
        rot = 8 * math.sin(t * 7) * (1 - ease((t - Y_WRAP - 1.4) / 0.8))
    elif t >= Y_WRAP + 2.2:
        expr = "sad"
        sy, sx = 1 - 0.05 * ease((t - 48.6) / 1.0), 1 + 0.03 * ease((t - 48.6) / 1.0)
    w = stool() + plant(t)
    behind = t >= Y_WRAP and math.cos((t - Y_WRAP) * 4.2) < 0 and t < Y_WRAP + 1.5
    ball = yarn(bx, by, 48, rr)
    if behind:
        w += ball
    w += mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    if t >= Y_WRAP:
        kk = clamp((t - Y_WRAP) / 2.0)
        w += f'<g transform="rotate({rot:.1f},{x:.0f},{y:.0f})">{wraps(x, y, kk)}</g>'
        w += thread(f"M{x + 146:.0f} {y - 66:.0f} Q{(x + 146 + bx) / 2:.0f} {FEET + 24} {bx:.0f} {by + 40:.0f}", ease((t - Y_WRAP - 1.7) / 0.5), 7)
    if not behind:
        w += ball
    over = hud(1.0, [1, 1, ease((t - Y_MARK) / 0.5), 0], 2, t)
    over += burst(fade(t, hits[0], hits[0] + 0.6, 0.05, 0.25), 1440, 300, "PUM!", 66, r=105, rot=6)
    over += caption(fade(t, 40.4, 42.9), "Tarefa 3: animar a planta")
    over += caption(fade(t, 43.1, 45.2), "Com um grande espetáculo")
    over += caption(fade(t, 47.1, 50.7), "Ficou animado... o novelo")
    return w, over


def icon_drop():
    return f'<g transform="translate(0,-4)">{drop(0, 0, 2.0)}</g>'


def icon_box():
    return f'<g transform="translate(0,22) scale(0.7)">{box_flat(1)}</g><g transform="translate(0,-34)">{burst(1, 0, 0, "?", 44, r=40)}</g>'


def icon_yarn():
    return yarn(0, 0, 62, 20) + thread("M-40 46 Q-130 90 -120 10 Q-110 -50 -50 -30", 1, 7)


def s_conta(t):
    x = kf(t, [(51, 880), (51.5, 880), (LAMP_ON - 0.7, 1465), (LAMP_ON + 0.5, 1465), (55.6, 960)])
    y, rot, expr, sx, sy, flip = float(FEET), 0.0, "sad", 1.0, 1.0, 1
    if 51.5 <= t < LAMP_ON - 0.7 or LAMP_ON + 0.5 <= t < 55.6:
        bob, rot = walk_bob(t, 2.4, 11)
        y += bob
    if LAMP_ON - 0.45 <= t < LAMP_ON + 0.15:
        y -= 60 * bump(t, LAMP_ON - 0.45, 0.6)
    if LAMP_ON <= t < LAMP_ON + 1.4:
        expr = "happy"
    if TH[0] - 0.2 <= t < TH_END:
        expr = "sad"
        if TH[1] <= t < TH[2]:
            expr = "angry"
        if TH[2] <= t < TH_END:
            expr = "shock" if t < TH[2] + 1.0 else "sad"
        rot = 3.5 * math.sin((t - TH[0]) * 3.4)
        y -= 14 * abs(math.sin((t - TH[0]) * 4.5))
    if LEAF_PAT + 0.7 <= t:
        expr = "happy"
        rot = 5 * ease((t - LEAF_PAT - 0.7) / 0.6)
        x = lerp(960, 1000, ease((t - LEAF_PAT - 0.4) / 0.8))
    # a planta fica à frente: o Mochi passa por trás e a folha pousa-lhe na cara
    w = mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy, flip=flip) + stool() + plant(t)
    for i, ic in enumerate((icon_drop, icon_box, icon_yarn)):
        a, b = TH[i], TH[i] + 2.15
        if a <= t < b:
            k = spring(t - a) * (1 - ease((t - b + 0.25) / 0.25))
            w += thought(640, 385, ic(), k, (815, 520))
    if LEAF_PAT + 0.9 <= t < LEAF_PAT + 2.4:
        k = fade(t, LEAF_PAT + 0.9, LEAF_PAT + 2.4, 0.3, 0.5)
        w += sparkle(1150, 560, 1.2, k) + sparkle(1100, 470, 0.8, k)
    over = hud(1 - ease((t - 52.6) / 0.6), [1, 1, 1, 0])
    over += switch_click(LAMP_X - 150, LAMP_Y - 110, fade(t, LAMP_ON, LAMP_ON + 1.0, 0.1, 0.3))
    over_c = caption(fade(t, 51.3, 53.5), "Cai a noite") + caption(fade(t, 54.2, 56.4), "E conta-lhe tudo")
    over_c += caption(fade(t, 58.1, 60.1), "Sobretudo a caixa")
    over_c += caption(fade(t, 60.8, 62.4), "E o novelo!")
    over_c += caption(fade(t, 62.8, 65.1), "Ela ouviu até ao fim")
    return w, over + over_c


SLX = 975


def s_sono(t):
    x, y, rot, expr, sx, sy = float(SLX), float(FEET), 0.0, "normal", 1.0, 1.0
    x = lerp(1000, SLX, ease((t - 65) / 0.8))
    rot = 5 * (1 - ease((t - 65) / 0.6))
    blink = None
    droop = 0.0
    for f in S_FIGHT:
        if f <= t < f + 1.2:            # os olhos fecham, a cabeça pesa...
            u = (t - f) / 1.2
            expr = "sleep"
            droop = ease(u)
        elif f + 1.2 <= t < f + 1.75:   # ...e acorda de repente
            expr = "shock"
            y -= 75 * bump(t, f + 1.2, 0.45)
    if droop:
        rot = 9 * droop
        sy = 1 - 0.08 * droop
    if 65.0 <= t < S_FIGHT[0]:
        expr = "angry"
    if S_FIGHT[1] + 1.75 <= t < S_SLEEP:
        expr = "angry"
    if t >= S_SLEEP:
        u = ease((t - S_SLEEP) / 1.4)
        expr = "sleep"
        sy, sx = lerp(1.0, 0.8, u), lerp(1.0, 1.1, u)
        rot = 6 * u
        sy *= 1 + 0.022 * math.sin(t * 2.0) * u
    w = stool() + mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy, blink=blink, breathe=t < S_SLEEP) + plant(t)
    if t >= S_SLEEP + 1.0:
        w += zzz(t, 700, 520, 3, 56)
    mk = ease((t - S_MARK) / 0.7)
    over = hud(fade(t, 65.2, 73.0, 0.5, 0.7), [1, 1, 1, mk], 3 if t < S_MARK else -1, t)
    over += caption(fade(t, 65.4, 67.7), "Falta uma: não dormir")
    over += caption(fade(t, 68.1, 69.7), "Fácil. Muito fácil.")
    over += caption(fade(t, 72.0, 74.8), "E a chuva fez o resto")
    return w, over


def s_manha(t):
    x, y, rot, expr, sx, sy = float(SLX), float(FEET), 6.0, "sleep", 1.1, 0.8
    s = 1.6
    if t < M_WAKE:
        sy *= 1 + 0.022 * math.sin(t * 2.0)
    elif t < M_WAKE + 1.4:        # espreguiça-se
        u = ease((t - M_WAKE) / 0.5)
        v = bump(t, M_WAKE + 0.3, 1.1)
        rot = lerp(6, 0, u)
        sx, sy = lerp(1.1, 1.0, u) - 0.07 * v, lerp(0.8, 1.0, u) + 0.12 * v
        expr = "happy" if t > M_WAKE + 0.3 else "sleep"
    else:
        rot, sx, sy, expr = 0.0, 1.0, 1.0, "normal"
        x = lerp(SLX, 900, ease((t - M_WAKE - 1.4) / 0.6))
        if M_SEE <= t < M_FLOWER + 1.2:
            expr = "shock"
            y -= 90 * bump(t, M_SEE, 0.5)
        elif t >= M_FLOWER + 1.2:
            expr = "happy" if t < M_LIST + 0.4 else "normal"
            y -= 45 * bump(t, MEOWS[3], 0.45)
        if t >= M_LIST:
            x = lerp(900, 500, ease((t - M_LIST) / 0.9))
            if M_TICK <= t:
                expr = "happy"
                y -= 55 * bump(t, M_TICK + 0.3, 0.5)
    # volta a enroscar-se no fim
    if t >= 87.6:
        x = lerp(500, SLX - 20, ease((t - 87.6) / 1.3))
        if t < 88.9:
            bob, rot = walk_bob(t, 2.6, 12)
            y = FEET + bob
            expr = "happy"
        else:
            u = ease((t - 88.9) / 0.9)
            expr = "sleep"
            sy, sx, rot = lerp(1.0, 0.8, u), lerp(1.0, 1.1, u), 6 * u
    w = stool() + mochi(t, x, y, expr, s=s, rot=rot, sx=sx, sy=sy, breathe=True) + plant(t)
    if t < M_WAKE - 0.3:
        w += zzz(t, 700, 520, 3, 56)
    if M_LEAF + 0.4 <= t < M_LIST + 0.5:
        k = fade(t, M_LEAF + 0.4, M_LIST + 0.5, 0.5, 0.6)
        for i, (px, py, s_) in enumerate([(1180, 420, 1.2), (1470, 450, 1.5), (1420, 330, 0.9), (1220, 330, 0.8), (1500, 600, 1.0)]):
            w += sparkle(px, py, s_ * (0.7 + 0.3 * math.sin(t * 5 + i)), k)
    over = ""
    lop = ease((t - M_LIST) / 0.25) * (1 - ease((t - 87.2) / 0.4))
    over += big_list(1000, 175, ease_out((t - M_LIST) / 0.7), 4.0, (1, 1, 1, 1), ease((t - M_STRIKE) / 0.6),
                     clamp((t - M_WRITE) / 0.9), ease((t - M_TICK) / 0.4), op=lop)
    over += caption(fade(t, 75.5, 77.8), "De manhã...")
    over += caption(fade(t, 79.8, 83.0), "Uma folha nova. E uma flor!")
    over += caption(fade(t, 83.5, 86.9), "Faltava uma tarefa na lista")
    if t >= M_MSG + 0.5:
        k = spring(t - M_MSG - 0.5)
        op = ease((t - M_MSG - 0.5) / 0.3)
        over += (f'<g opacity="{op:.2f}" transform="translate(960,150) scale({max(k, 0.001):.3f})">'
                 '<rect x="-620" y="-82" width="1240" height="164" rx="48" fill="#FFF4DC" stroke="#4A2A14" stroke-width="8"/>'
                 '<rect x="-600" y="-62" width="1200" height="124" rx="34" fill="none" stroke="#E0A23E" stroke-width="5"/>'
                 f'<text x="0" y="27" font-family="{FONT}" font-weight="bold" font-size="78" fill="#6B2E1E" text-anchor="middle">Descansar também conta</text></g>')
    return w, over


def end_card(t):
    if t < T["cartao"]:
        return ""
    op = ease((t - T["cartao"]) / 0.7)
    out = (f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#1E1B2E"/>')
    for i in range(60):
        x, y = (i * 173) % W, (i * 97 + t * (260 + i % 5 * 30)) % H
        out += f'<line x1="{x}" y1="{y:.0f}" x2="{x - 5}" y2="{y + 28:.0f}" stroke="#8FA8E0" stroke-width="3" stroke-linecap="round" opacity="0.22"/>'
    out += (f'<text x="860" y="360" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Obrigado por ver</text>'
            '<rect x="460" y="470" width="800" height="112" rx="56" fill="#D8343A"/>'
            f'<text x="860" y="548" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text>'
            f'<text x="860" y="700" font-family="{FONT}" font-size="50" fill="#FFF6EA" text-anchor="middle">Há vídeos novos toda a semana</text></g>')
    out += M(t, 1550, 940, 1.35, "happy", op=op, mouth=meow(t))
    out += (f'<g opacity="{op:.2f}" transform="translate(300,940) scale(0.95)">'
            f'{planta(t, folha_nova=1.0, flor=1.0, aceno=nods(t, 92.9, 3), uid="plfim")}</g>')
    return out


SCENES = [("lista", s_lista), ("planta", s_planta), ("gota", s_gota), ("caixa", s_caixa), ("novelo", s_novelo),
          ("conta", s_conta), ("sono", s_sono), ("manha", s_manha)]

# câmara: (tempo, zoom, foco_x, foco_y), interpolada dentro de cada cena
CAMS = {
    "lista": [(0, 1.06, 700, 900), (4.0, 1.0, 960, 900)],
    "planta": [(10, 1.0, 960, 900), (11.8, 1.26, 1150, 905), (18, 1.31, 1160, 905)],
    "gota": [(18, 1.06, 960, 700), (29, 1.11, 960, 700)],
    "caixa": [(29, 1.04, 800, 900), (32, 1.1, 780, 900), (34.4, 1.2, 770, 920), (36, 1.22, 770, 920), (36.5, 1.05, 850, 900)],
    "novelo": [(40, 1.0, 960, 900), (51, 1.1, 1000, 905)],
    "conta": [(51, 1.0, 960, 900), (54.6, 1.0, 960, 900), (56.4, 1.22, 960, 900), (65, 1.28, 990, 900)],
    "sono": [(65, 1.2, 1080, 900), (71.4, 1.26, 1100, 900), (73.4, 1.04, 960, 560), (75, 1.0, 960, 560)],
    "manha": [(75, 1.0, 960, 560), (77.4, 1.12, 1050, 880), (79.4, 1.3, 1230, 740), (82.7, 1.34, 1230, 740),
              (83.8, 1.0, 960, 900), (88.0, 1.0, 960, 900), (90.5, 1.18, 1120, 900)],
}
CUTS = [T["sono"], T["manha"]]


def dip(t):
    op = 0.0
    c = T["manha"]
    if c - 0.5 <= t < c + 0.5:
        op = 0.75 * (1 - abs(t - c) / 0.5)
    if t < 0.5:
        op = max(op, 1 - t / 0.5)
    if t > TOTAL - 1.0:
        op = max(op, ease((t - (TOTAL - 1.0)) / 1.0))
    return f'<rect width="{W}" height="{H}" fill="#141228" opacity="{op:.2f}"/>' if op > 0.01 else ""


def frame_svg(t):
    name = [n for n, _ in SCENES if T[n] <= t][-1]
    world, over = dict(SCENES)[name](t)
    noite, manha, chuva, lamp, lua = ambiente(t)
    puxao = bump(t, LAMP_ON - 0.25, 0.55)
    body = room(t, noite, manha, chuva, lamp, lua, puxao) + world + light(t, noite, manha, lamp)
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
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(out_dir, f"prev_chuva_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=24)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_chuva.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_chuva.wav")), "-vf", MOCHI_VF, "-c:v", "libx264",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-crf", "21", "-maxrate", "3200k", "-bufsize", "6400k", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print(out)
