"""Render Arms as SVG: a heater-shaped shield, the field and one ordinary.

All shapes are drawn in code. The shield is 200 units wide and 240 high; the
ordinaries use the usual proportions (about a third of the shield for the
fess, pale and chief, a little less for the diagonal ones and the cross) and
are clipped to the shield outline.
"""
from __future__ import annotations

from engine.blazon import Arms

TINCTURE_COLORS = {
    "or": "#F2C230",
    "argent": "#FFFFFF",
    "azure": "#1F5FAD",
    "gules": "#D11F2E",
    "vert": "#1E8A3E",
    "sable": "#111111",
    "purpure": "#7A3B8F",
}

W, H = 200, 240
SHIELD_PATH = f"M0,0 H{W} V110 C{W},175 160,215 100,{H} C40,215 0,175 0,110 Z"
FESS_POINT = (100, 105)  # visual centre of a heater shield, above the geometric centre


def _ordinary_shapes(kind: str, fill: str) -> list[str]:
    cx, cy = FESS_POINT
    band = W / 3  # fess, pale, chief
    diag = 52     # bend, saltire, chevron (stroke width)
    arm = 48      # cross
    stroke = f'fill="none" stroke="{fill}" stroke-linecap="butt"'
    if kind == "chief":
        return [f'<rect x="0" y="0" width="{W}" height="{band:.1f}" fill="{fill}"/>']
    if kind == "fess":
        return [f'<rect x="0" y="{cy - band / 2:.1f}" width="{W}" height="{band:.1f}" fill="{fill}"/>']
    if kind == "pale":
        return [f'<rect x="{cx - band / 2:.1f}" y="0" width="{band:.1f}" height="{H}" fill="{fill}"/>']
    if kind == "cross":
        return [f'<rect x="{cx - arm / 2}" y="0" width="{arm}" height="{H}" fill="{fill}"/>',
                f'<rect x="0" y="{cy - arm / 2}" width="{W}" height="{arm}" fill="{fill}"/>']
    if kind == "bend":  # from dexter chief (viewer's top left) to sinister base
        return [f'<line x1="-20" y1="-20" x2="{W + 20}" y2="{W + 20}" stroke-width="{diag}" {stroke}/>']
    if kind == "saltire":
        return [f'<line x1="-20" y1="-20" x2="{W + 20}" y2="{W + 20}" stroke-width="{diag}" {stroke}/>',
                f'<line x1="{W + 20}" y1="-20" x2="-20" y2="{W + 20}" stroke-width="{diag}" {stroke}/>']
    if kind == "chevron":
        return [f'<polyline points="-10,{H - 30} {cx},{cy - 25} {W + 10},{H - 30}" '
                f'stroke-width="{diag - 8}" stroke-linejoin="miter" {stroke}/>']
    raise ValueError(f"cannot draw ordinary {kind!r}")


def render_svg(arms: Arms, size: int = 300) -> str:
    """Return a standalone SVG document for the arms."""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -4 {W + 8} {H + 8}" '
        f'width="{size}" height="{size * (H + 8) / (W + 8):.0f}">',
        f'<defs><clipPath id="heraldry-shield-clip"><path d="{SHIELD_PATH}"/></clipPath></defs>',
        '<g clip-path="url(#heraldry-shield-clip)">',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{TINCTURE_COLORS[arms.field]}"/>',
    ]
    if arms.ordinary is not None:
        parts += _ordinary_shapes(arms.ordinary.kind, TINCTURE_COLORS[arms.ordinary.tincture])
    parts += [
        "</g>",
        f'<path d="{SHIELD_PATH}" fill="none" stroke="#222" stroke-width="3"/>',
        "</svg>",
    ]
    return "\n".join(parts)
