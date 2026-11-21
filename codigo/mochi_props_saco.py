"""Adereços do Short 'saco': saco de papel amachucado (no chão e à frente do Mochi) e vaso com planta."""
INK = "#2B2B2B"


def _top(w, y0, jag):
    """Linha de cima amachucada (zigue-zague)."""
    n = 8
    pts = []
    for i in range(n + 1):
        x = -w / 2 + w * i / n
        pts.append(f"{x:.0f},{y0 + (jag if i % 2 else -jag * 0.4):.0f}")
    return pts


def saco_frente(w=240, h=170):
    """Saco de papel visto de frente, centrado em (0,0), com topo amachucado."""
    top = -h / 2
    pts = _top(w, top, 14)
    body = "M" + " L".join(pts) + f" L{w / 2 + 8:.0f},{h / 2:.0f} L{-w / 2 - 8:.0f},{h / 2:.0f} Z"
    out = (f'<path d="{body}" fill="#C99A62" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M{-w / 2 + 10:.0f},{top + 30:.0f} L{w / 2 - 10:.0f},{top + 34:.0f}" stroke="#E2B678" stroke-width="12" stroke-linecap="round"/>'
           f'<path d="M{-w * 0.25:.0f},{top + 55:.0f} L{-w * 0.1:.0f},{h * 0.2:.0f} L{-w * 0.3:.0f},{h * 0.4:.0f}" fill="none" stroke="#A97C46" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<path d="M{w * 0.2:.0f},{top + 55:.0f} L{w * 0.32:.0f},{h * 0.15:.0f} L{w * 0.18:.0f},{h * 0.42:.0f}" fill="none" stroke="#A97C46" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return out


def saco_chao(shake=0.0):
    """Saco de papel de pé, cerca de 240x330, centrado em (0,0)."""
    out = (f'<path d="M-110 165 L-95 -120 L-70 -150 L-30 -125 L10 -155 L45 -128 L80 -150 L100 -118 L112 165 Z" '
           f'fill="#C99A62" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M-95 -120 L-70 -150 L-30 -125 L10 -155 L45 -128 L80 -150 L100 -118 L70 -88 L0 -76 L-65 -90 Z" '
           f'fill="#E2B678" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
           '<path d="M-60 -20 L-20 20 L-70 60 L-30 100" fill="none" stroke="#A97C46" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M40 -10 L75 40 L35 80 L70 130" fill="none" stroke="#A97C46" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
    return out


def planta():
    """Vaso com planta, cerca de 200x330, centrado em (0,0) = base do vaso."""
    leaves = ""
    for x, y, rot in [(-40, -170, -35), (0, -210, 0), (42, -165, 35), (-70, -110, -60), (72, -105, 60)]:
        leaves += (f'<ellipse cx="{x}" cy="{y}" rx="26" ry="70" fill="#5DAA5B" stroke="{INK}" stroke-width="5" '
                   f'transform="rotate({rot} {x} {y})"/>')
    return (leaves +
            f'<path d="M-75 -110 L75 -110 L58 0 L-58 0 Z" fill="#D2764A" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="-85" y="-125" width="170" height="30" rx="10" fill="#E08A5E" stroke="{INK}" stroke-width="6"/>')
