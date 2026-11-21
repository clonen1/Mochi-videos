"""'O Mochi tenta fazer o seu cartão de identificação' (1920x1080, 24 fps, 102 s). Sem falas: conta-se com animação.

casa (0-9) | lápis de cera (9-28) | tinta (28-47) | selfie (47-66) | o site (66-88) | cartões (88-102)
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF
from mochi_longo import (H, W, FPS, FONT, INK, M, burst, caption, clamp, ease, fade, fuji, lerp, sparkle, spring, walk_bob)
from mochi_props_cartaoid import (arm, ball, crayon, id_card, ink_pad, mp, paw_print, phone_body, scribble, shot, slot_photos)
from tempos_cartaoid import *  # noqa: F401,F403
from video_desaparecido import cursor, paw_icon
from video_trabalhos import room_bg

VAQUINHA = "gofund.me/5d9e87b27"
CUTS = [T["e1"], T["e2"], T["e3"], T["site"], T["cartaoA"], T["cartaoL"], T["cartaoB"]]
FLOOR = 935
S = 1.5
CC = (1370, 400)          # centro do cartão na parede
PILE = [(230, FLOOR - 22), (345, FLOOR - 20), (288, FLOOR - 60)]
FUR = "#F2A14A"


def meow(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.55:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.55)) ** 0.8
    return 0.0


def dip(t):
    op = 0.0
    for c in CUTS:
        if c - 0.3 <= t < c + 0.3:
            op = max(op, 1 - abs(t - c) / 0.3)
    if t < 0.6:
        op = max(op, 1 - t / 0.6)
    if t > TOTAL - 1.2:
        op = max(op, ease((t - (TOTAL - 1.2)) / 1.2))
    return f'<rect width="{W}" height="{H}" fill="#1E1B2E" opacity="{op:.2f}"/>' if op > 0.01 else ""


# ---------- cartões de título ----------
def title_card(lt, n, name, c1, c2, icon):
    if lt >= 2.5:
        return ""
    a = ease(lt / 0.5)
    b = ease((lt - 0.15) / 0.5)
    ic = spring((lt - 0.4) / 1.0) if lt > 0.4 else 0
    op = 1 - ease((lt - 1.9) / 0.6)
    return (f'<g opacity="{op:.2f}"><defs><linearGradient id="tc{n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#tc{n})"/>'
            f'<g transform="translate({-900 * (1 - min(a, 1)):.0f},0)"><circle cx="380" cy="470" r="150" fill="#FFF6EA" stroke="{INK}" stroke-width="10"/>'
            f'<text x="380" y="530" font-family="{FONT}" font-weight="bold" font-size="190" fill="#D8343A" text-anchor="middle">{n}</text></g>'
            f'<g transform="translate({-900 * (1 - min(b, 1)):.0f},0)"><text x="620" y="440" font-family="{FONT}" font-weight="bold" font-size="76" fill="#FFF6EA" '
            f'stroke="{INK}" stroke-width="3">Tentativa {n}</text>'
            f'<text x="620" y="570" font-family="{FONT}" font-weight="bold" font-size="112" fill="#FFFFFF" stroke="{INK}" stroke-width="5">{name}</text></g>'
            f'<g transform="translate(1560,520) scale({max(ic, 0.001):.2f})">{icon}</g></g>')


def icon_crayon():
    return crayon(0, 90, rot=-25, s=1.9)


def icon_ink():
    return ink_pad(0, 60).replace('scale', 'scale') + paw_print(0, -70, 1.5, "#3F6FB0")


def icon_phone():
    return phone_body(0, 0, -8, "", w=190, h=320)


# ---------- cenário ----------
def base(balls):
    out = room_bg()
    for i in range(balls):
        x, y = PILE[i]
        out += ball(x, y, 1.0, i * 40)
    return out


def board():
    return (f'<rect x="1270" y="100" width="400" height="80" fill="#FFE9CF"/><rect x="1030" y="170" width="680" height="460" rx="14" fill="#D9A96B" stroke="{INK}" stroke-width="8"/>'
            f'<rect x="1046" y="186" width="648" height="428" rx="8" fill="#C9965B"/>')


def place(cx, cy, sc, rot, inner):
    k = 600 / 660 * sc
    return f'<g transform="translate({cx:.0f},{cy:.0f}) rotate({rot:.0f}) scale({k:.3f}) translate(-330,-210)">{inner}</g>'


def fly(lt, t0, inner, idx, dur=1.2):
    """O cartão amachuca-se e voa para a pilha. Devolve (svg do cartão, True se ainda no quadro)."""
    k = clamp((lt - t0) / dur)
    if k <= 0:
        return place(CC[0], CC[1], 1.0, 0, inner), True
    if k >= 1:
        return "", False
    e = ease(k)
    px, py = PILE[idx]
    x = lerp(CC[0], px, e)
    y = lerp(CC[1], py, e) - 260 * math.sin(math.pi * e)
    return place(x, y, lerp(1.0, 0.12, e), 540 * e, inner), True


def done_card(t, uid="d"):
    photo = M(t, 146, 457, 1.15, "happy", shadow=False, blink=False, breathe=False)
    return id_card(name="Mochi", species="Gato", color="Laranja", photo=photo, uid=uid)


# ---------- cenas ----------
def s_casa(lt):
    out = base(0)
    out += (f'<rect x="150" y="190" width="520" height="360" rx="10" fill="#FFF6EA" stroke="{INK}" stroke-width="10"/>'
            f'<rect x="170" y="210" width="480" height="320" fill="#BFE3F5"/>' + fuji(190, 520, 440, 290))
    out += board()
    mx = lerp(-250, 760, ease(lt / 3.0))
    walking = lt < 3.0
    bob = walk_bob(lt, 3.4, 10)[0] if walking else 0
    out += M(lt, mx, FLOOR + bob, S, "normal", mouth=meow(lt))
    if lt >= C_CARD:
        k = spring((lt - C_CARD) / 0.8)
        out += place(CC[0], CC[1], max(k, 0.01), 0, id_card(uid="i0"))
    out += caption(fade(lt, 0.9, 3.3), "Para ir ao Japão...")
    out += caption(fade(lt, 3.6, 6.2), "falta um cartão de identificação.")
    out += caption(fade(lt, 6.4, 8.6), "Eu faço um!")
    return out


def s_e1(lt):
    mx = 880
    out = base(0) + board()
    rest = mp(mx, FLOOR, S, 330, 340)
    sh = mp(mx, FLOOR, S, 275, 275)
    cx0, cy0 = CC[0] - 300, CC[1] - 190     # canto do cartão (espaço 660x420 -> ecrã)
    sc = 600 / 660

    def to_scr(x, y):
        return cx0 + x * sc, cy0 + y * sc
    inner = id_card(uid="i1")
    tip = rest
    draw_done = False
    pts = scribble(11, 150, (30, 95, 630, 395))
    n_out = 0.0
    ov = ""
    if D_ARM <= lt:
        k = ease(clamp((lt - D_ARM) / 0.5))
        a = clamp((lt - D_OUT[0]) / (D_OUT[1] - D_OUT[0]))
        ang = a * 2 * math.pi
        circ = (330 + 70 * math.sin(ang - 0.5 * 0), 250 - 70 * math.cos(ang))
        tgt = to_scr(*circ)
        tip = (lerp(rest[0], tgt[0], k), lerp(rest[1], tgt[1], k)) if lt < D_OUT[0] + 0.1 else tgt
        # contorno certinho
        poly = " ".join(f"{330 + 70 * math.sin(i / 40 * 2 * math.pi):.0f},{250 - 70 * math.cos(i / 40 * 2 * math.pi):.0f}" for i in range(int(40 * a) + 1))
        if a > 0:
            ov += f'<polyline points="{poly}" fill="none" stroke="#D8343A" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>'
        w = clamp((lt - D_WILD[0]) / (D_WILD[1] - D_WILD[0]))
        if w > 0 and lt < D_SNAP:
            nf = w * (len(pts) - 1)
            n = int(nf)
            for i in range(1, n + 1):
                ov += (f'<line x1="{pts[i - 1][0]:.0f}" y1="{pts[i - 1][1]:.0f}" x2="{pts[i][0]:.0f}" y2="{pts[i][1]:.0f}" stroke="{pts[i][2]}" stroke-width="22" stroke-linecap="round"/>')
            tgt = to_scr(*pts[n][:2])
            tip = tgt
        elif lt >= D_WILD[1]:
            n = len(pts) - 1
            for i in range(1, n + 1):
                ov += (f'<line x1="{pts[i - 1][0]:.0f}" y1="{pts[i - 1][1]:.0f}" x2="{pts[i][0]:.0f}" y2="{pts[i][1]:.0f}" stroke="{pts[i][2]}" stroke-width="22" stroke-linecap="round"/>')
            tip = to_scr(*pts[-1][:2]) if lt < D_SNAP else rest
        if lt >= D_SNAP:
            k2 = ease(clamp((lt - D_SNAP) / 0.6))
            tip = (lerp(to_scr(*pts[-1][:2])[0], rest[0], k2), lerp(to_scr(*pts[-1][:2])[1], rest[1], k2))
    expr = "normal"
    if lt >= D_SHOCK:
        expr = "shock"
    if lt >= D_SAD:
        expr = "sad"
    out += M(lt, mx, FLOOR, S, expr, mouth=meow(9 + lt))
    card_svg, alive = fly(lt, D_BALL, inner + f'<g>{ov}</g>', 0)
    out += card_svg
    if not alive:
        out += ball(*PILE[0], 1.0, 0)
    held = lt < D_SNAP
    if D_ARM <= lt:
        out += arm(sh[0], sh[1], tip[0], tip[1])
        out += f'<circle cx="{tip[0]:.0f}" cy="{tip[1]:.0f}" r="22" fill="{FUR}" stroke="#8B4A1E" stroke-width="6"/>'
        if held:
            out += crayon(tip[0] + 6, tip[1] + 10, -25, s=0.9)
    if lt >= D_SNAP:
        u = lt - D_SNAP
        out += crayon(tip[0] + 6, tip[1] + 10, -25, broken=True, s=0.9) if u < 0.4 else ""
        out += crayon(rest[0] + 120 + u * 60, min(FLOOR - 10, rest[1] + 40 + 500 * u * u), -70 + u * 200, broken=True, s=0.9) if u >= 0.4 else ""
        out += crayon(rest[0] + 60 - u * 80, min(FLOOR - 8, rest[1] + 20 + 520 * u * u), 100 - u * 160, broken=True, s=0.7, col="#D8343A")
    out += burst(fade(lt, D_SNAP, D_SNAP + 1.1, 0.1, 0.4), 700, 330, "CRAC!", 84, r=120, rot=-8)
    out += caption(fade(lt, 2.7, 5.4), "Vou desenhar à mão.")
    out += caption(fade(lt, D_SAD + 0.4, 15.6), "Parece um borrão.")
    out += title_card(lt, 1, "Lápis de cera", "#E8744A", "#A84A24", icon_crayon())
    return out


def s_e2(lt):
    mx = 880
    out = base(1) + board()
    padx = 1160
    out += ink_pad(padx, FLOOR + 6)
    sh = mp(mx, FLOOR, S, 275, 275)
    rest = mp(mx, FLOOR, S, 330, 340)
    padtop = (padx - 20, FLOOR - 62)
    to_c = lambda x, y: (CC[0] - 300 + x * 600 / 660, CC[1] - 190 + y * 600 / 660)
    inner = id_card(uid="i2")
    ov = ""
    tip = rest
    blue = False
    ptgt = to_c(330, 270)
    if lt >= I_DIP[0]:
        k = ease(clamp((lt - I_DIP[0]) / 1.0))
        tip = (lerp(rest[0], padtop[0], k), lerp(rest[1], padtop[1], k))
        if lt >= I_DIP[0] + 1.1:
            blue = True
            k2 = ease(clamp((lt - (I_DIP[0] + 1.1)) / (I_PRESS - 0.5 - (I_DIP[0] + 1.1))))
            tip = (lerp(padtop[0], ptgt[0], k2), lerp(padtop[1], ptgt[1], k2))
            if lt >= I_PRESS + 0.7:
                tip = ptgt
    ink = "#3F6FB0"
    if lt >= I_PRESS:
        b = clamp((lt - I_BLOB[0]) / (I_BLOB[1] - I_BLOB[0]))
        r = 60 + 360 * ease(b)
        ov += (f'<defs><clipPath id="cc2"><rect x="4" y="4" width="652" height="412" rx="30"/></clipPath></defs><g clip-path="url(#cc2)">'
               f'<circle cx="330" cy="270" r="{r:.0f}" fill="{ink}" opacity="0.92"/>')
        for i, dx in enumerate((-220, -90, 70, 200, 290)):
            ln = 120 * ease(clamp((lt - I_PRESS - 0.8 - i * 0.25) / 1.6))
            ov += f'<rect x="{330 + dx - 14}" y="300" width="28" height="{ln + 130 * b:.0f}" rx="14" fill="{ink}"/>'
        w = clamp((lt - I_WIPE[0]) / (I_WIPE[1] - I_WIPE[0]))
        for i in range(4):
            u = clamp(w * 4 - i)
            ov += f'<line x1="40" y1="{110 + i * 90}" x2="{40 + 580 * u:.0f}" y2="{110 + i * 90 + 30 * u:.0f}" stroke="#2D4A7C" stroke-width="60" stroke-linecap="round" opacity="0.85"/>'
        ov += '</g>' + paw_print(330, 270, 2.2, "#2D4A7C", op=0.8 * (1 - w))
        if I_PRESS <= lt < I_PRESS + 0.7:
            tip = ptgt
        if I_PRESS + 0.7 <= lt < I_WIPE[0]:
            k = ease((lt - I_PRESS - 0.7) / 0.5)
            tip = (lerp(ptgt[0], to_c(80, 200)[0], k), lerp(ptgt[1], to_c(80, 200)[1], k))
        if I_WIPE[0] <= lt < I_WIPE[1] + 0.4:
            q = (lt - I_WIPE[0]) * 4.5
            tip = (to_c(330 + 260 * math.sin(q), 0)[0], to_c(0, 230 + 90 * math.sin(q * 1.7))[1])
        if lt >= I_WIPE[1] + 0.4:
            k = ease(clamp((lt - I_WIPE[1] - 0.4) / 0.7))
            tip = (lerp(to_c(330, 0)[0], rest[0], k), lerp(to_c(0, 300)[1], rest[1], k))
    expr = "normal"
    if lt >= I_PRESS + 0.9:
        expr = "shock"
    if lt >= I_SAD:
        expr = "sad"
    out += M(lt, mx, FLOOR, S, expr, mouth=meow(28 + lt))
    if lt >= I_WIPE[1]:
        op = ease((lt - I_WIPE[1]) / 0.6)
        for (u, v) in ((95, 210), (290, 215)):
            x, y = mp(mx, FLOOR, S, u, v)
            out += paw_print(x, y, 0.55, ink, op=0.85 * op)
    card_svg, alive = fly(lt, I_BALL, inner + ov, 1)
    out += card_svg
    if not alive:
        out += ball(*PILE[1], 1.0, 40)
    if lt >= 11.0 and lt < I_BALL + 0.6:
        pr = ease(clamp((lt - 11.0) / 3.0))
        out += f'<ellipse cx="{CC[0] - 60}" cy="{FLOOR + 6}" rx="{150 * pr:.0f}" ry="{22 * pr:.0f}" fill="{ink}" opacity="0.8"/>'
    elif lt >= I_BALL + 0.6:
        out += f'<ellipse cx="{CC[0] - 60}" cy="{FLOOR + 6}" rx="150" ry="22" fill="{ink}" opacity="0.8"/>'
    if lt >= I_DIP[0]:
        out += arm(sh[0], sh[1], tip[0], tip[1])
        out += f'<circle cx="{tip[0]:.0f}" cy="{tip[1]:.0f}" r="24" fill="{ink if blue else FUR}" stroke="#8B4A1E" stroke-width="6"/>'
    out += burst(fade(lt, I_PRESS + 0.5, I_PRESS + 1.6, 0.1, 0.4), 700, 330, "SPLAT!", 78, r=120, rot=-8)
    out += caption(fade(lt, 2.7, 5.6), "Uma pegada de pata serve.")
    out += caption(fade(lt, I_SAD + 0.2, 15.7), "Ficou tudo azul.")
    out += title_card(lt, 2, "Tinta", "#3F6FB0", "#24406E", icon_ink())
    return out


def s_e3(lt):
    mx = 520
    out = base(2) + board()
    inner_fn = lambda kinds: id_card(photo=slot_photos(kinds, lt, "k3"), uid="i3")
    taken = [kd for i, kd in enumerate(("ear", "nose", "thumb")) if lt >= SH[i] + 1.0]
    idx = sum(1 for s_ in SH if lt >= s_)
    cur = ("ear", "nose", "thumb")[min(idx, 2)]
    flash = 0.0
    for s_ in SH:
        if s_ <= lt < s_ + 0.4:
            flash = 0.95 * (1 - (lt - s_) / 0.4)
    ph = (900, 470)
    wob = 4 * math.sin(lt * 2.3)
    shc = mp(mx, FLOOR, S, 285, 285)
    vf = shot(cur, lt, -134, -226, 268, 452, "vf")
    expr = "happy" if lt < E3_SAD and lt >= 3.0 else "normal"
    if SH[0] + 0.9 <= lt:
        expr = "normal"
    if lt >= E3_SAD:
        expr = "sad"
    out += M(lt, mx, FLOOR, S, expr, mouth=meow(47 + lt))
    if lt >= 2.4:
        k = ease(clamp((lt - 2.4) / 0.7))
        py = lerp(FLOOR + 400, ph[1], k)
        out += arm(shc[0], shc[1], ph[0] - 120, py + 150 + wob)
        out += phone_body(ph[0], py, 8 + wob * 0.3, vf, flash=flash)
        out += f'<circle cx="{ph[0] - 120}" cy="{py + 150 + wob:.0f}" r="24" fill="{FUR}" stroke="#8B4A1E" stroke-width="6"/>'
    card_svg, alive = fly(lt, E3_BALL, inner_fn(taken), 2, 1.1)
    out += card_svg
    if not alive:
        out += ball(*PILE[2], 1.0, 80)
    out += caption(fade(lt, 2.7, 5.5), "Uma selfie. É fácil.")
    out += caption(fade(lt, SH[0] + 1.2, SH[0] + 3.8), "Só a orelha.")
    out += caption(fade(lt, SH[1] + 1.2, SH[1] + 3.6), "Só o focinho.")
    out += caption(fade(lt, SH[2] + 1.2, SH[2] + 3.4), "E agora a pata na lente.")
    out += title_card(lt, 3, "Selfie", "#4EA66A", "#2B6B44", icon_phone())
    return out


# ---------- ecrã do site ----------
def tool_card(x, y, label, kind, hot=False):
    out = (f'<g transform="translate({x},{y})"><rect width="440" height="330" rx="26" fill="{"#FFE3D0" if hot else "#FFFFFF"}" stroke="{INK if hot else "#CFC8BC"}" stroke-width="{8 if hot else 5}"/>')
    if kind == 0:
        out += '<rect x="160" y="40" width="120" height="150" fill="#fff" stroke="#2B2B2B" stroke-width="5"/><rect x="160" y="40" width="120" height="30" fill="#D8343A"/><circle cx="220" cy="120" r="30" fill="#F2A14A"/>'
    elif kind == 1:
        out += '<rect x="160" y="40" width="120" height="150" rx="10" fill="#fff" stroke="#2B2B2B" stroke-width="5"/><rect x="180" y="70" width="80" height="10" rx="5" fill="#4EA66A"/><rect x="180" y="100" width="80" height="10" rx="5" fill="#4EA66A"/><rect x="180" y="130" width="50" height="10" rx="5" fill="#4EA66A"/>'
    else:
        out += ('<rect x="135" y="55" width="170" height="120" rx="14" fill="#fff" stroke="#2B2B2B" stroke-width="5"/><rect x="135" y="55" width="170" height="26" rx="12" fill="#3F6FB0"/>'
                '<circle cx="178" cy="125" r="24" fill="#F2A14A"/><rect x="215" y="108" width="68" height="10" rx="5" fill="#999"/><rect x="215" y="132" width="50" height="10" rx="5" fill="#999"/>')
    out += f'<text x="220" y="260" font-family="{FONT}" font-weight="bold" font-size="30" fill="{INK}" text-anchor="middle">{label}</text></g>'
    return out


def chip(x, y, w, txt, col="#4EA66A"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="64" rx="32" fill="{col}"/>'
            f'<text x="{x + w / 2}" y="{y + 44}" font-family="{FONT}" font-weight="bold" font-size="32" fill="#FFFFFF" text-anchor="middle">{txt}</text>')


def globe(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle r="26" fill="#BFE3F5" stroke="{INK}" stroke-width="4"/><ellipse rx="11" ry="26" fill="none" stroke="{INK}" stroke-width="3"/>'
            f'<line x1="-26" y1="0" x2="26" y2="0" stroke="{INK}" stroke-width="3"/></g>')


def screen_view(u, t):
    out = (f'<rect x="120" y="90" width="1680" height="880" rx="26" fill="#FFF8EF" stroke="{INK}" stroke-width="10"/>'
           f'<path d="M130 100 H1790 V170 H130 Z" fill="#E8EAF0"/>'
           f'<circle cx="180" cy="135" r="12" fill="#D8343A"/><circle cx="220" cy="135" r="12" fill="#F6C343"/><circle cx="260" cy="135" r="12" fill="#4EA66A"/>'
           f'<rect x="330" y="112" width="1000" height="46" rx="23" fill="#FFFFFF" stroke="#C9CCD6" stroke-width="3"/>')
    c1 = S_CLICK1
    if u < c1 + 0.5:
        out += paw_icon(270, 290, 1.5) + f'<text x="360" y="296" font-family="{FONT}" font-weight="bold" font-size="76" fill="#E8744A">Cartões para animais</text>'
        out += f'<text x="210" y="372" font-family="{FONT}" font-size="40" fill="#555">Grátis, no navegador, sem conta</text>'
        out += globe(1450, 262, 1.3) + f'<text x="1500" y="278" font-family="{FONT}" font-weight="bold" font-size="40" fill="{INK}">6 idiomas</text>'
        hot = u >= c1 - 0.1
        out += tool_card(200, 450, "Cartaz de animal perdido", 0) + tool_card(740, 450, "Ficha de cuidados", 1) + tool_card(1280, 450, "Cartão de identificação", 2, hot)
        k = ease(clamp((u - 0.2) / (c1 - 0.2)))
        out += cursor(lerp(900, 1480, k), lerp(900, 640, k), press=c1 - 0.1 <= u < c1 + 0.15)
    else:
        typed = clamp(int(max(0, (u - S_TYPE0) / 0.3)), 0, 5)
        name = "Mochi"[:typed]
        spec = "Gato" if u >= S_SPEC else ""
        color = "Laranja" if u >= S_COLOR else ""
        photo = u >= S_PHOTO
        done = u >= S_DONE
        out += paw_icon(210, 250, 0.7) + f'<text x="270" y="270" font-family="{FONT}" font-weight="bold" font-size="48" fill="#E8744A">Cartão de identificação</text>'
        el = clamp(u - (c1 + 0.5), 0, S_DONE - (c1 + 0.5))
        out += (f'<circle cx="1500" cy="250" r="30" fill="#FFFFFF" stroke="{INK}" stroke-width="5"/><line x1="1500" y1="250" x2="1500" y2="230" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
                f'<line x1="1500" y1="250" x2="1514" y2="258" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
                f'<text x="1550" y="264" font-family="{FONT}" font-weight="bold" font-size="46" fill="{"#2B7A4B" if done else INK}">0:{int(el):02d}</text>')
        def field(y, lab, val, cur=False):
            return (f'<text x="200" y="{y}" font-family="{FONT}" font-size="30" fill="#555">{lab}</text>'
                    f'<rect x="200" y="{y + 14}" width="600" height="66" rx="14" fill="#fff" stroke="#8A8FA3" stroke-width="4"/>'
                    f'<text x="224" y="{y + 60}" font-family="{FONT}" font-size="38" fill="{INK}">{val}{"|" if cur and int(u * 2) % 2 == 0 else ""}</text>')
        out += field(350, "Nome", name, typed < 5 and u >= S_TYPE0 - 0.4) + field(470, "Espécie", spec) + field(590, "Cor", color)
        out += (f'<text x="200" y="710" font-family="{FONT}" font-size="30" fill="#555">Foto</text>'
                f'<rect x="200" y="724" width="170" height="120" rx="14" fill="{"#CFE8F5" if photo else "#fff"}" stroke="#8A8FA3" stroke-width="4" stroke-dasharray="{"0" if photo else "12 8"}"/>')
        if photo:
            k = spring((u - S_PHOTO) / 0.5)
            out += ('<defs><clipPath id="thumb"><rect x="200" y="724" width="170" height="120" rx="14"/></clipPath></defs><g clip-path="url(#thumb)">'
                    + M(t, 285, 850, 0.44 * max(k, 0.01), "happy", shadow=False, blink=False, breathe=False) + '</g>')
        pr = u >= S_CREATE
        out += (f'<rect x="440" y="740" width="250" height="84" rx="42" fill="{"#B4532C" if pr else "#E8744A"}"/>'
                f'<text x="565" y="796" font-family="{FONT}" font-weight="bold" font-size="42" fill="#fff" text-anchor="middle">Criar</text>')
        out += chip(200, 872, 180, "Grátis") + chip(400, 872, 240, "Sem conta") + chip(660, 872, 290, "No navegador")
        # pré-visualização ao vivo
        ph = M(t, 146, 457, 1.15, "happy", shadow=False, blink=False, breathe=False) if photo else ""
        out += f'<g transform="translate(1010,330) scale(0.95)">' + id_card(name=name, species=spec, color=color, photo=ph, uid="pv") + '</g>'
        if done:
            k = spring((u - S_DONE) / 0.5)
            out += (f'<g transform="translate(1690,330) scale({max(k, 0.01):.2f})"><circle r="46" fill="#4EA66A" stroke="{INK}" stroke-width="6"/>'
                    f'<path d="M-22 2 L-6 20 L24 -16" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></g>')
            for sx_, sy_, ss in ((1060, 360, 1.0), (1640, 700, 0.8), (1020, 700, 0.7)):
                out += sparkle(sx_, sy_, ss, fade(u, S_DONE, S_DONE + 2.4, 0.2, 0.5))
        a0 = S_CREATE - 1.4
        if u >= a0:
            k = ease(clamp((u - a0) / 1.0))
            out += cursor(lerp(1000, 520, k), lerp(600, 770, k), press=pr and u < S_CREATE + 0.3)
    return out


def s_site(lt):
    out = base(3)
    out += (f'<rect x="880" y="740" width="720" height="34" rx="8" fill="#8E5B34" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="920" y="774" width="30" height="170" fill="#7A4B28"/><rect x="1530" y="774" width="30" height="170" fill="#7A4B28"/>')
    out += (f'<path d="M1010 600 H1300 L1320 730 H990 Z" fill="#2B2B2B" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M1020 612 H1290 L1306 716 H1006 Z" fill="#CFE8F5"/>'
            f'<path d="M960 730 H1350 L1370 742 H940 Z" fill="#8A8FA3" stroke="{INK}" stroke-width="5"/>')
    out += (f'<rect x="1400" y="620" width="190" height="120" rx="16" fill="#E4E6EE" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="1430" y="640" width="130" height="14" rx="7" fill="#8A8FA3"/>')
    mx = 640.0
    walking = False
    w0 = S_SCR[1] + 0.2
    if w0 <= lt < w0 + 2.4:
        mx = lerp(640, 1220, ease((lt - w0) / 2.4))
        walking = True
    elif lt >= w0 + 2.4:
        mx = 1220
    bob = walk_bob(lt, 3.4, 10)[0] if walking else 0
    expr = "normal"
    if S_SCR[0] + S_DONE <= lt:
        expr = "happy"
    if lt >= P_TAKE - 0.4:
        expr = "happy"
    out += M(lt, mx, FLOOR + bob, S, expr, mouth=meow(66 + lt))
    if P_OUT <= lt < P_TAKE:
        u = clamp((lt - P_OUT) / 2.4)
        shake = 3 * math.sin(lt * 40) if u < 1 else 0
        out += f'<g transform="translate({1432 + shake:.0f},{640 - 190 * ease(u):.0f}) scale(0.19)">' + done_card(lt, "pr") + '</g>'
        out += f'<rect x="1400" y="620" width="190" height="120" rx="16" fill="none" stroke="{INK}" stroke-width="6"/>'
    if lt >= P_TAKE:
        k = ease(clamp((lt - P_TAKE) / 0.8))
        hx, hy = lerp(1460, mx + 300, k), lerp(480, 610, k)
        sc = lerp(0.19, 0.5, k)
        sh = mp(mx, FLOOR, S, 285, 275)
        out += arm(sh[0], sh[1], hx - 40, hy + 120)
        out += f'<g transform="translate({hx:.0f},{hy:.0f}) rotate({lerp(0, -6, k):.0f}) scale({sc:.3f}) translate(-330,-210)">' + done_card(lt, "ph") + '</g>'
        out += f'<circle cx="{hx - 40:.0f}" cy="{hy + 120:.0f}" r="22" fill="{FUR}" stroke="#8B4A1E" stroke-width="6"/>'
        for sx_, sy_, ss in ((hx - 200, hy - 120, 1.0), (hx + 200, hy - 100, 0.8), (hx + 160, hy + 150, 0.7)):
            out += sparkle(sx_, sy_, ss, fade(lt, P_TAKE + 0.6, P_TAKE + 3.2, 0.2, 0.5))
    out += caption(fade(lt, 0.8, 3.2), "Espera... um site?")
    out += caption(fade(lt, P_TAKE + 0.6, 21.8), "Em segundos.")
    if S_SCR[0] <= lt < S_SCR[1] + 0.4:
        op = ease((lt - S_SCR[0]) / 0.5) * (1 - ease((lt - (S_SCR[1] - 0.2)) / 0.5))
        out += f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#E7E2D8"/>' + screen_view(lt - S_SCR[0], lt) + '</g>'
    return out


def card_a(t):
    lt = t - T["cartaoA"]
    op = ease(lt / 0.6)
    rows = ("Cartazes de animal perdido", "Fichas de cuidados", "Cartões de identificação")
    body = ""
    for i, r in enumerate(rows):
        body += paw_icon(150, 410 + i * 100, 0.55, "#F6C343") + f'<text x="210" y="{425 + i * 100}" font-family="{FONT}" font-weight="bold" font-size="54" fill="#FFF6EA">{r}</text>'
    return (f'<g opacity="{op:.2f}"><defs><linearGradient id="ca" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2E8C8C"/><stop offset="1" stop-color="#1F5F70"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#ca)"/>'
            f'<g transform="translate(1210,390) rotate(5) scale(0.88)">' + done_card(t, "ca") + '</g>'
            f'<text x="120" y="270" font-family="{FONT}" font-weight="bold" font-size="96" fill="#F6C343">Cartões para animais</text>'
            + body +
            f'<text x="120" y="780" font-family="{FONT}" font-weight="bold" font-size="56" fill="#FFFFFF">Grátis, no navegador, sem conta</text>'
            f'<text x="120" y="860" font-family="{FONT}" font-size="52" fill="#FFF6EA">Em 6 idiomas</text></g>')


def card_l(t):
    lt = t - T["cartaoL"]
    op = ease(lt / 0.4)
    return (f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#1E1B2E"/>'
            f'<text x="960" y="520" font-family="{FONT}" font-weight="bold" font-size="130" fill="#F6C343" text-anchor="middle">Link na descrição</text>'
            f'<path d="M920 640 H1000 V720 H1050 L960 810 L870 720 H920 Z" fill="#FFF6EA" opacity="{0.6 + 0.4 * math.sin(lt * 5):.2f}"/></g>')


def card_b(t):
    lt = t - T["cartaoB"]
    op = ease(lt / 0.6)
    return (f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#1E1B2E"/>'
            f'<text x="960" y="360" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Ajuda o Mochi</text>'
            f'<text x="960" y="470" font-family="{FONT}" font-weight="bold" font-size="80" fill="#F6C343" text-anchor="middle">a chegar ao Japão</text>'
            f'<rect x="560" y="550" width="800" height="112" rx="56" fill="#D8343A"/>'
            f'<text x="960" y="628" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">{VAQUINHA}</text></g>'
            + M(t, 1650, 1040, 1.1, "happy", op=op, mouth=meow(t)))


def frame_svg(t):
    if t < T["e1"]:
        body = s_casa(t)
    elif t < T["e2"]:
        body = s_e1(t - T["e1"])
    elif t < T["e3"]:
        body = s_e2(t - T["e2"])
    elif t < T["site"]:
        body = s_e3(t - T["e3"])
    elif t < T["cartaoA"]:
        body = s_site(t - T["site"])
    elif t < T["cartaoL"]:
        body = card_a(t)
    elif t < T["cartaoB"]:
        body = card_l(t)
    else:
        body = card_b(t)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="#FDE7D3"/>{body}{dip(t)}</svg>')


DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_cartaoid")


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(DIR, f"prev_cartaoid_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=48)
    out = os.path.join(DIR, "..", "videos", "mochi_cartaoid.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.join(DIR, "..", "musica", "musica_cartaoid.wav"), "-vf", MOCHI_VF, "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)
