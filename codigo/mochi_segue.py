"""Sticker pequeno 'Segue o Mochi' para os últimos 2 segundos dos Shorts (1080x1920).

Uso: parts.append(segue(t, TOTAL))            # desenhar por último, por cima de tudo
     parts.append(segue(t, TOTAL, x=540, y=1500))  # (x, y) = centro do sticker
Entra com um ressalto em TOTAL-2 e desaparece no último décimo (para o loop ficar limpo).
"""
from mochi_cena import FONT, clamp, ease, spring


def segue(t, total=10.0, x=540, y=1500):
    t0 = total - 2.0
    if t < t0:
        return ""
    op = clamp((t - t0) / 0.15) * (1 - ease((t - (total - 0.12)) / 0.12))
    if op <= 0.01:
        return ""
    sc = max(0.05, spring(t - t0))
    paw = ('<g transform="translate(-38,0)" fill="#FFFFFF"><ellipse cx="-168" cy="10" rx="19" ry="16"/><circle cx="-192" cy="-12" r="8"/>'
           '<circle cx="-176" cy="-23" r="8.5"/><circle cx="-158" cy="-22" r="8.5"/><circle cx="-143" cy="-9" r="8"/></g>')
    return (f'<g opacity="{op:.2f}" transform="translate({x},{y}) rotate(-4) scale({sc:.3f})">'
            f'<rect x="-270" y="-50" width="540" height="100" rx="50" fill="#D8343A" stroke="#FFFFFF" stroke-width="8"/>{paw}'
            f'<text x="40" y="16" font-family="{FONT}" font-weight="bold" font-size="42" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text></g>')
