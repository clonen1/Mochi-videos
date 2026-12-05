"""Short 'O Mochi contra a torradeira' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

9.45-2.2 vigia a torradeira, a tremer (falso alarme no loop) | 'Não pisques. Ela vai saltar.'
2.2-3.8  salta a torrada: o Mochi voa de susto | 'AAAAH!'
3.8-6.25 volta, muito digno; a alavanca desce outra vez | 'Juro: nunca mais me assusto.'
6.3-7.9  salta outra vez e ele nem se mexe; uma fatia sai pelo teto | 'Viste? Nem pestanejei.'
8.0-8.65 a fatia aterra-lhe na cabeça | 'Isto não contou.'
8.65-9.4 voa de susto, a fatia volta à ranhura e a alavanca desce (9.4): volta à vigia (loop)
"""
import math

from mochi_cena import burst, card, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_torradeira import SLOT_Y, SLOTS, TX, defs, fundo, gota, migalhas, torrada, torradeira, tracos
from mochi_saida import render
from mochi_segue import segue
from musica_torradeira import LAND, MEOWS, POP1, POP2, SCARE2, TOTAL

CX, FY, S = 305, 1462, 1.74
DOWN, PEEK = SLOT_Y + 52, SLOT_Y - 8      # centro da fatia: quase escondida / à espreita


def lerp(a, b, k):
    return a + (b - a) * k


def loop_u(t):
    """Tempo contínuo à volta do ponto de loop (negativo no fim do ciclo)."""
    return t - TOTAL if t > 9.0 else t


def pose(t):
    """(centro x, chão y, escala x, escala y, rotação)."""
    u = loop_u(t)
    cx, fy, sx, sy, rot = CX, FY, S, S, 0.0
    # vigia: inclinado para a torradeira, a aproximar-se e a tremer
    if -0.6 <= u < POP1:
        k = ease((u + 0.6) / 0.5)
        creep = ease((u - 0.5) / 1.6)
        rot = k * (8 + 6 * creep)
        cx += k * (8 + 22 * creep) + k * (2.5 + 3 * creep) * math.sin(2 * math.pi * 13 * u)
        sy *= 1 - k * (0.04 + 0.05 * creep)
        sx *= 1 + k * (0.02 + 0.03 * creep)
        if -0.22 <= u < 0.4:                      # falso alarme: pequeno sobressalto
            h = math.sin(math.pi * (u + 0.22) / 0.62)
            fy -= 75 * h
            sy *= 1 + 0.07 * h
            rot -= 12 * h
    # sustos: voo
    for t0, dur, alt in ((POP1, 1.35, 300), (SCARE2, 0.75, 270)):
        v = (t - t0) / dur
        if 0 <= v < 1:
            h = 1 - (1 - min(v / 0.35, 1)) ** 3 if v < 0.6 else 1 - ((v - 0.6) / 0.4) ** 2
            start_rot = 14 if t0 == POP1 else 0
            fy = FY - alt * h
            cx = CX + 45 * math.sin(math.pi * v) + 10 * math.sin(v * 55) * (1 - v)
            rot = lerp(start_rot, 0, ease(v / 0.1)) - 24 * math.sin(math.pi * v)
            sx, sy = S * (1 - 0.06 * h), S * (1 + 0.08 * h)
    # aterragens (achatado)
    for t0, f in ((POP1 + 1.35, 1.0), (LAND, 0.7), (9.4, 0.5)):
        if 0 <= t - t0 < 0.35:
            q = math.sin(math.pi * (t - t0) / 0.35) * f
            sy *= 1 - 0.16 * q
            sx *= 1 + 0.12 * q
    if 3.9 <= t < 4.5:                            # sacode-se e recompõe-se
        rot += 7 * math.sin((t - 3.9) * 2 * math.pi * 5) * (1 - (t - 3.9) / 0.6)
    if 4.5 <= t < POP2 + 1.2:                     # pose digna: peito para fora, queixo levantado
        k = ease((t - 4.5) / 0.3) * (1 - ease((t - 7.45) / 0.2))
        rot -= 7 * k
        sy *= 1 + 0.03 * k
    return cx, fy, sx, sy, rot


def point(p, q):
    cx, fy, sx, sy, rot = p
    a = math.radians(rot)
    x, y = (q[0] - 190) * sx, (q[1] - 378) * sy
    return cx + x * math.cos(a) - y * math.sin(a), fy + x * math.sin(a) + y * math.cos(a)


def face_of(t):
    if t > 9.75 or t < 0.38:
        return "shock", False
    if t < POP1:
        return ("angry", True) if 1.62 <= t < 1.7 else ("angry", False)
    if t < 3.75:
        return "shock", False
    if t < 4.5:
        return "angry", False
    if t < 5.5:
        return "angry", True                      # jura de olhos fechados
    if t < 6.1:
        return "angry", False
    if t < 7.45:
        return "happy", False                     # vaidoso
    if t < LAND:
        return "normal", False
    if t < 9.4:
        return "shock", False
    return "angry", False


def lever_of(t):
    if t < POP1:
        return 1.0
    if t < 5.55:
        return 1 - ease((t - POP1) / 0.08)
    if t < POP2:
        return ease((t - 5.55) / 0.25)
    if t < 9.34:
        return 1 - ease((t - POP2) / 0.08)
    return ease((t - 9.34) / 0.1)


def slice_rest(t):
    """Altura da fatia quando está na ranhura."""
    if t < POP1:
        return DOWN
    if t < 5.55:
        return PEEK
    if t < POP2:
        return lerp(PEEK, DOWN, ease((t - 5.55) / 0.25))
    if t < 9.34:
        return PEEK
    return lerp(PEEK, DOWN, ease((t - 9.34) / 0.1))


def slices(t):
    """Devolve (fatias dentro/por cima da torradeira, fatia solta desenhada à frente do gato)."""
    back = ""
    # fatia esquerda
    y, rot = slice_rest(t), -4
    for t0, alt, dur in ((POP1, 300, 0.85), (POP2, 190, 0.65)):
        v = (t - t0) / dur
        if 0 <= v < 1:
            y = PEEK - alt * 4 * v * (1 - v)
            rot = -4 - 22 * math.sin(math.pi * v)
    back += torrada(SLOTS[0], y, rot, 0.98, clip=True)
    # fatia direita: no segundo salto sai pelo topo e cai na cabeça
    x, y, rot = SLOTS[1], slice_rest(t), 4
    v = (t - POP1) / 0.95
    if 0 <= v < 1:
        y = PEEK - 390 * 4 * v * (1 - v)
        rot = 4 + 360 * ease(v)
    head = point(pose(t), (190, 62))
    if POP2 <= t < 7.05:                          # sobe
        v = (t - POP2) / (7.05 - POP2)
        y = lerp(PEEK, -220, 1 - (1 - v) ** 2)
        rot = 4 + 400 * v
    elif 7.05 <= t < 7.45:
        return back, ""
    elif 7.45 <= t < LAND:                        # cai
        v = (t - 7.45) / (LAND - 7.45)
        hx, hy = point(pose(LAND - 0.001), (190, 62))
        return back, torrada(lerp(hx + 90, hx, v), lerp(-180, hy, v ** 1.15), lerp(-330, 8, v), 1.08)
    elif LAND <= t < SCARE2 + 0.06:               # pousada na cabeça
        wob = 14 * math.exp(-(t - LAND) * 7) * math.sin((t - LAND) * 30)
        return back, torrada(head[0], head[1], pose(t)[4] + 8 + wob, 1.08)
    elif SCARE2 + 0.06 <= t < 9.3:                # volta a voar para a ranhura
        t0 = SCARE2 + 0.06
        v = (t - t0) / (9.3 - t0)
        hx, hy = point(pose(t0), (190, 62))
        px = lerp(hx, SLOTS[1], v)
        py = lerp(hy, PEEK, v) - 330 * 4 * v * (1 - v)
        return back, torrada(px, py, lerp(8, 364, v), lerp(1.08, 0.98, v))
    back += torrada(x, y, rot, 0.98, clip=(y > SLOT_Y - 90 and abs(rot % 360 - 4) < 30))
    return back, ""


def frame_svg(t):
    u = loop_u(t)
    p = pose(t)
    cx, fy, sx, sy, rot = p
    expr, blink = face_of(t)
    mouth = meow_open(t, MEOWS)
    cat = (f'<g transform="translate({cx:.1f},{fy:.1f}) rotate({rot:.2f}) scale({sx:.3f},{sy:.3f}) translate(-190,-378)">'
           f'{mochi(expr, blink, mouth_open=mouth)}</g>')

    # torradeira: treme enquanto aquece e dá um coice quando salta
    heating = lever_of(t)
    vib = 2.2 * math.sin(2 * math.pi * 15 * u) * heating if (-0.6 <= u < POP1 or 5.8 <= t < POP2) else 0.0
    squash = 0.0
    for t0 in (POP1, POP2, 9.3):
        if 0 <= t - t0 < 0.3:
            squash = math.sin(math.pi * (t - t0) / 0.3) * (0.6 if t0 == 9.3 else 1)
    glow = heating * (0.75 + 0.25 * math.sin(2 * math.pi * 3 * t))
    back, front = slices(t)

    parts = [defs(), fundo(t), torradeira(heating, glow, dx=vib, dy=-18 * squash if squash else 0)]
    parts += [back, cat, front]

    # gota de suor na vigia
    if -0.5 <= u < POP1:
        k = ((u + 0.5) / 1.35) % 1
        gx, gy = point(p, (95, 100))
        parts.append(gota(gx - 12, gy + 55 * k, math.sin(math.pi * k)))
    hx, hy = point(p, (190, 105))
    parts.append(tracos(hx, hy - 25, fade(u, -0.22, 0.45, 0.05, 0.15), r=150))
    parts.append(tracos(hx, hy - 25, fade(t, POP1 + 0.05, POP1 + 0.8, 0.05, 0.2), r=160))
    parts.append(tracos(hx, hy - 60, fade(t, LAND, LAND + 0.55, 0.02, 0.2), r=145))
    parts.append(migalhas((t - POP1) / 0.55, TX, SLOT_Y))
    parts.append(migalhas((t - POP2) / 0.55, TX, SLOT_Y))
    parts.append(migalhas((t - LAND) / 0.55, hx, hy - 60))

    parts += [
        burst(fade(t, POP1, POP1 + 0.8, 0.05, 0.2), 890, 650, "TAC!", 66, r=105),
        burst(fade(t, POP2, POP2 + 0.75, 0.05, 0.2), 890, 650, "TAC!", 66, r=105),
        burst(fade(t, LAND, LAND + 0.6, 0.04, 0.18), 800, 760, "PAF!", 70, r=120),
        burst(fade(t, 9.36, 9.78, 0.04, 0.15), 890, 990, "CLAC", 46, color="#2F5E9E", r=84),
        card(fade(u, -0.6, POP1, 0.12, 0.07), "Não pisques.", "Ela vai saltar.", y=220, s1=82, s2=74),
        card(fade(t, POP1 + 0.04, 3.8, 0.07, 0.15), "AAAAAH!", y=220, s1=108),
        card(fade(t, 3.9, 6.27, 0.15, 0.1), "Juro: nunca mais", "me assusto.", y=220, s1=70, s2=80),
        card(fade(t, 6.38, LAND, 0.1, 0.08), "Viste?", "Nem pestanejei.", y=220, s1=90, s2=74),
        card(fade(t, LAND + 0.12, 9.42, 0.1, 0.1), "Essa não", "contou.", y=220, s1=82, s2=94),
        segue(t, TOTAL, x=470, y=1700),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("torradeira", frame_svg, TOTAL)
