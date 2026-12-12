"""Short 'Você tentando trabalhar, o seu gato' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

9.45-0.8  mãos a teclar; o Mochi cai do ar para cima do teclado | 'Você tentando trabalhar. / O seu gato:'
0.8-3.9   POF: esparramado no teclado, o ecrã enche-se de 'mmmm'; o peixe julga | 'O relatório agora:'
3.9-4.5   uma pata carrega em algo: 'Entrando...' na reunião
4.5-7.0   abre a videochamada: todos são gatos em teclados | 'Sem querer, entrou na reunião.' 'Até o chefe.'
7.0-7.85  zoom no peixe, barbatana na cara | 'O peixe viu tudo.'
7.85-9.4  'O seu gato também faz isso?' e sticker
9.4-10    o Mochi salta de novo para o ar; o relatório volta e as mãos também (liga ao início)
"""
import math

from mochi_cena import card, clamp, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_portatil import (FX, FYB, _sem_sombra, aquario, caneca, coracao, defs, ecra_chamando, ecra_documento, ecra_reuniao, feixes,
                                  fundo, janela_chamada, livros, maos, notebook_base, notebook_tras, pof, tracos, txt)
from mochi_saida import render
from mochi_segue import segue
from musica_portatil import (CALL, CHEF, FISH_END, FISH_IN, LAND, MEOWS, RING, TILE_MEOWS, TOTAL, TYPE_END)

LIE = (690, 1300, 1.72, -72)          # centro x, centro y, escala, rotação (esparramado)
APEX = (720, 815, 1.62, 10)
T_FALL, T_RISE = LAND, 0.52


def lerp(a, b, k):
    return a + (b - a) * k


def loop_u(t):
    return t - TOTAL if t > 9.0 else t


def pose(t):
    """(cx, cy, sx, sy, rot) do centro do desenho."""
    u = loop_u(t)
    if -T_RISE <= u < T_FALL:
        if u >= 0:                                     # cai e vira-se de lado no fim
            k = u / T_FALL
            y = lerp(APEX[1], LIE[1], k * k)
            x = lerp(APEX[0], LIE[0], ease(k))
            s = lerp(APEX[2], LIE[2], k)
            rot = lerp(APEX[3], LIE[3], ease(clamp((k - 0.4) / 0.6)))
        else:                                          # salta de volta para o ar
            k = -u / T_RISE
            y = lerp(APEX[1], LIE[1], k * k)
            x = lerp(APEX[0], LIE[0], ease(k))
            s = lerp(APEX[2], LIE[2], k)
            rot = lerp(APEX[3], LIE[3], ease(clamp((k - 0.35) / 0.65)))
        stretch = 0.07 * min(1.0, abs(u) * 3) * (1 if u >= 0 else 1.2)
        return x, y, s * (1 - stretch * 0.6), s * (1 + stretch), rot
    x, y, s, rot = LIE
    sx = sy = s
    br = math.sin(2 * math.pi * (t - LAND) * 0.85)
    sx *= 1 + 0.012 * br
    sy *= 1 + 0.022 * br
    if 0 <= t - LAND < 0.55:                           # ressalto da aterragem
        v = (t - LAND) / 0.55
        q = math.sin(3 * math.pi * v) * (1 - v)
        sx *= 1 + 0.16 * q
        sy *= 1 - 0.18 * q
        y += 30 * q
    if 1.7 <= t < 3.7:                                 # rebola para se ajeitar
        w = math.sin(2 * math.pi * (t - 1.7) * 1.25) * math.sin(math.pi * (t - 1.7) / 2.0)
        rot += 9 * w
        x += 22 * w
    if 3.75 <= t < 4.35:                               # espreguiça e carrega na tecla
        h = math.sin(math.pi * (t - 3.75) / 0.6)
        rot -= 14 * h
        x += 45 * h
        sx *= 1 + 0.06 * h
    if 9.25 <= t < TOTAL - T_RISE:                     # antecipação do salto
        q = math.sin(math.pi / 2 * (t - 9.25) / (TOTAL - T_RISE - 9.25))
        sx *= 1 + 0.1 * q
        sy *= 1 - 0.12 * q
        y += 30 * q
    return x, y, sx, sy, rot


def face(t):
    u = loop_u(t)
    if u < -T_RISE:
        if t < 7.85:
            return "sleep", False
        return ("happy", False)
    if u < 0.55:
        return "happy", False
    if u < 1.25:
        return "normal", False
    if t < 2.4:
        return "happy", False
    if t < 2.9:
        return "normal", 2.62 <= t < 2.74
    if t < 3.75:
        return "happy", False
    if t < 4.5:
        return "shock" if t > 4.05 else "happy", False
    if t < 7.0:
        return "sleep", False
    return "happy", False


def camera(t):
    """Zoom: (foco x, foco y, escala) com o ecrã centrado no foco."""
    k = ease((t - FISH_IN) / 0.22) * (1 - ease((t - (FISH_END - 0.22)) / 0.22))
    z = 1 + 0.85 * k
    fx, fy = lerp(540, 330, k), lerp(960, 1085, k)
    shake = 0.0
    if 0 <= t - LAND < 0.3:
        shake = 16 * math.sin((t - LAND) * 70) * (1 - (t - LAND) / 0.3)
    return fx, fy, z, shake


def fish_state(t):
    u = loop_u(t)
    st = dict(face="julga", dx=0.0, dy=0.0, turn=1, tilt=0.0, fin_face=0.0)
    if u < -T_RISE:
        if t >= 7.85:
            st.update(face="olha")                     # olha para a câmara no cartão final
    elif u < 0.45:
        st.update(face="olha")
    elif u < 1.55:                                     # susto com a aterragem
        k = (u - LAND) / 0.5
        st.update(face="choque", dy=-34 * math.sin(math.pi * clamp(k)), dx=-10 * math.sin(math.pi * clamp(k)))
    elif t < CALL:
        st.update(face="julga", dx=12 * ease((t - 1.55) / 0.4), tilt=-6 * ease((t - 1.55) / 0.4))
    if FISH_IN <= t < FISH_END:
        k = ease((t - FISH_IN - 0.25) / 0.2)
        st.update(face="suspiro" if k > 0.3 else "julga", fin_face=k, tilt=6 * k, dx=0.0)
    if 9.4 <= t:
        st.update(face="suspiro" if t < 9.7 else "olha")
    return st


def n_ms(t):
    if t < LAND or t >= 9.55:
        return 0
    if t < TYPE_END:
        return 1 + 118 * ((t - LAND) / (TYPE_END - LAND)) ** 1.25
    return 119 + 14 * (min(t, CALL) - TYPE_END)


def cat_group(t):
    x, y, sx, sy, rot = pose(t)
    expr, blink = face(t)
    svg = _sem_sombra(mochi(expr, blink, mouth_open=meow_open(t, MEOWS)))
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.2f}) scale({sx:.3f},{sy:.3f}) translate(-190,-230)">{svg}</g>')


def frame_svg(t):
    u = loop_u(t)
    x, y, sx, sy, rot = pose(t)
    lying = not (-T_RISE <= u < T_FALL)

    scene = [fundo(t), livros(), aquario(t, **fish_state(t)), notebook_tras()]
    meows = [meow_open(t, [m]) for m in TILE_MEOWS]
    if RING <= t < CALL:
        scene.append(ecra_chamando(t))
    elif CALL <= t < 9.55:                             # o rabo do Mochi fecha a reunião ao saltar
        scene.append(ecra_reuniao(t, CALL, meows))
    else:
        scene.append(ecra_documento(t, n_ms(t)))
    if lying and LAND <= t < TYPE_END + 0.3:
        step = int(t * 14)
        pressed = {(step * 7 + i * 13) % 55 for i in range(6)}
    elif u < 0.45:
        pressed = {(int(t * 12 + 100) * 17 + i * 23) % 55 for i in range(2)}
    else:
        pressed = set()
    scene.append(notebook_base(pressed))
    scene.append(caneca(t, x=165, y=1530))

    # sombra do Mochi sobre o teclado (cresce com a aproximação)
    near = clamp((y - APEX[1]) / (LIE[1] - APEX[1]))
    for rx, op in ((270, .08), (225, .1), (175, .12)):
        scene.append(f'<ellipse cx="{x - 5:.0f}" cy="1448" rx="{rx * (0.5 + 0.5 * near):.0f}" ry="{rx * 0.16 * (0.5 + 0.5 * near):.0f}" '
                     f'fill="#2A1A10" opacity="{op * near:.3f}"/>')

    # mãos: fogem quando o gato chega e voltam no fim
    if -T_RISE <= u < 0.25:
        away = 0.0 if u >= -0.12 else clamp((-u - 0.12) / 0.38)
    elif 0.25 <= u < 1.2:
        away = clamp((u - 0.45) / 0.4)
    else:
        away = 1.0
    hands = maos(t, away)
    scene += [hands, cat_group(t), feixes()]

    scene.append(pof((t - LAND) / 0.55, LIE[0], LIE[1] + 40))
    scene.append(tracos(x - 60, y - 190, fade(t, LAND, LAND + 0.5, 0.03, 0.2), r=120))
    scene.append(tracos(FX, FYB - 130, fade(t, LAND + 0.05, LAND + 0.6, 0.04, 0.2), r=60))
    for i, t0 in enumerate((2.35, 2.8, 3.25)):          # ronrom: corações
        v = (t - t0) / 0.9
        if 0 <= v < 1:
            scene.append(coracao(460 - 40 * i + 30 * math.sin(v * 7), 1150 - 190 * v, 1.0 + 0.6 * v, math.sin(math.pi * v)))

    # janela da reunião: nasce do ecrã do notebook e volta para lá
    k = ease((t - CALL) / 0.28) * (1 - ease((t - (FISH_IN - 0.18)) / 0.2))
    call = ""
    if k > 0.01:
        cx, cy = lerp(695, 540, k), lerp(866, 1020, k)
        sc = lerp(0.62, 1.0, k)
        dim = f'<rect width="1080" height="1920" fill="#10131F" opacity="{0.55 * k:.2f}"/>'
        call = (dim + f'<g opacity="{clamp(k * 2.5):.2f}" transform="translate({cx:.1f},{cy:.1f}) scale({sc:.3f}) translate(-540,-1020)">'
                f'{janela_chamada(t, CALL, meows)}</g>')

    fx, fy, z, shake = camera(t)
    parts = [defs(), f'<g transform="translate({540 + shake:.1f},{960 + shake * 0.5:.1f}) scale({z:.3f}) translate({-fx:.1f},{-fy:.1f})">']
    parts += scene
    parts += ["</g>", call]

    # aspas de "reunião": notificação sonora
    if RING <= t < CALL:
        parts.append(f'<g transform="translate(880,600) rotate({9 * math.sin((t - RING) * 45):.1f})"><circle r="56" fill="#5BB563" stroke="#FFFFFF" stroke-width="8"/>'
                     + txt(0, 22, "!", 68, "#FFFFFF") + "</g>")

    parts += [
        card(fade(u, -0.6, 2.05, 0.15, 0.15), "Você tentando trabalhar.", "O seu gato:", y=220, s1=57, s2=88, c1="#2B2B2B")
        .replace('fill="#2B2B2B" text-anchor="middle">O seu gato:', 'fill="#D8343A" text-anchor="middle">O seu gato:'),
        card(fade(t, 2.15, 3.95, 0.15, 0.12), "O relatório agora:", "mmmmmmmm", y=220, s1=64, s2=84),
        card(fade(t, 4.05, 5.75, 0.12, 0.1), "Sem querer,", "entrou na reunião.", y=220, s1=72, s2=70),
        card(fade(t, CHEF, 7.0, 0.12, 0.12), "Até o chefe.", y=250, s1=96),
        card(fade(t, FISH_IN + 0.15, FISH_END, 0.12, 0.1), "O peixe viu tudo.", y=250, s1=74),
        card(fade(t, FISH_END, 9.45, 0.15, 0.15), "O seu gato também", "faz isso?", y=220, s1=68, s2=92),
        segue(t, TOTAL, x=540, y=1600),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("portatil", frame_svg, TOTAL)
