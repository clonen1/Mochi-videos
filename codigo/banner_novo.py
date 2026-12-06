"""Banner novo do YouTube (2560x1440), sem referências à vaquinha. Zona segura: x 507..2053, y 508..931."""
import os, sys
import cairosvg
from mochi_kit import mochi
from mochi_props_pombo import pombo
from mochi_props_aspirador import aspirador

DIR = os.path.dirname(os.path.abspath(__file__))
GUIA = len(sys.argv) > 2
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="2560" height="1440">'
       '<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE4B8"/><stop offset="1" stop-color="#FFC9A0"/></linearGradient></defs>'
       '<rect width="2560" height="1440" fill="url(#c)"/>'
       '<circle cx="2060" cy="420" r="170" fill="#FFF3D1" opacity="0.8"/>'
       '<circle cx="520" cy="300" r="90" fill="#FFF3D1" opacity="0.5"/>'
       '<rect x="0" y="905" width="2560" height="535" fill="#F0C79B"/>'
       '<rect x="0" y="905" width="2560" height="14" fill="#E2B283"/>')
for x, y, r in [(1250, 590, 22), (1180, 560, 16), (2330, 700, 20), (300, 800, 18), (1980, 1010, 14)]:
    svg += (f'<path d="M{x} {y-r} Q{x} {y} {x+r} {y} Q{x} {y} {x} {y+r} Q{x} {y} {x-r} {y} Q{x} {y} {x} {y-r}Z" fill="#FFFFFF" opacity="0.85"/>')
# texto
svg += ('<text x="540" y="745" font-family="DejaVu Sans" font-weight="bold" font-size="160" fill="#C8472B">Mochi</text>'
        '<text x="548" y="825" font-family="DejaVu Sans" font-weight="bold" font-size="42" fill="#5A3A22">Um gato, muitas aventuras</text>'
        '<text x="548" y="890" font-family="DejaVu Sans" font-size="32" fill="#8A6040">Vídeos novos toda a semana</text>')
# personagens (pés a y=915)
svg += f'<g transform="translate(1335,915) scale(0.5)">{aspirador(0.3, "normal", (0, 0))}</g>'
svg += f'<g transform="translate({1580 - 190*1.05:.0f},{880 - 330*1.05:.0f}) scale(1.05)">{mochi("happy")}</g>'
svg += f'<g transform="translate(1860,915) scale(0.95)">{pombo("convencido", 0.3, face=-1)}</g>'
if GUIA:
    svg += '<rect x="507" y="508" width="1546" height="423" fill="none" stroke="#00AAFF" stroke-width="4"/>'
svg += '</svg>'
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(DIR, "..", "imagens", "mochi_banner_youtube.png")
cairosvg.svg2png(bytestring=svg.encode(), write_to=out)
