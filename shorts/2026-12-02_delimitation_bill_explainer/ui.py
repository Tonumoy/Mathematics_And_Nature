"""2D overlay helpers: fonts, text with one coloured keyword, pills, hemicycle seat chart, icons."""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FX = '/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf'
import os
if not os.path.exists(FX): FX = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
FM = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
if not os.path.exists(FM): FM = FB
Y = (255, 204, 51); WH = (255, 255, 255); CY = (90, 225, 255); GR = (160, 170, 185); AMB = (255, 184, 51)
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

def text_line(d, parts, cx, y, size, fnt=FX, shadow=True, alpha=255):
    F = font(fnt, size); tw = sum(d.textlength(t, font=F) for t, c in parts); x = cx - tw / 2
    for t, c in parts:
        if shadow: d.text((x + 3, y + 4), t, font=F, fill=(0, 0, 0, int(170 * alpha / 255)))
        d.text((x, y), t, font=F, fill=tuple(c[:3]) + (alpha,)); x += d.textlength(t, font=F)
    return tw

def pill(d, txt, cx, cy, size=34, fg=CY, bg=(8, 12, 20, 215), outline=None, alpha=255, fnt=FB):
    F = font(fnt, size); tw = d.textlength(txt, font=F); h = size * 1.55; pw = tw + size * 1.1
    cx = min(max(cx, pw / 2 + 16), 1080 - pw / 2 - 16)
    a = alpha / 255
    d.rounded_rectangle([cx - pw / 2, cy - h / 2, cx + pw / 2, cy + h / 2], int(h / 2), fill=bg[:3] + (int(bg[3] * a),),
                        outline=(outline[:3] + (int(255 * a),)) if outline else None, width=3)
    d.text((cx - tw / 2, cy - size * 0.72), txt, font=F, fill=fg[:3] + (alpha,))

def hemicycle_pos(n, cx, cy, r0, r1, rows=None):
    """Parliament-style seat positions, filled row by row from inner to outer."""
    rows = rows or max(4, int(round(math.sqrt(n / 12))))
    radii = np.linspace(r0, r1, rows); L = radii * math.pi; per = L / L.sum() * n
    counts = np.floor(per).astype(int); counts[-1] += n - counts.sum()
    pts = []
    for r, c in zip(radii, counts):
        for k in range(c):
            th = math.pi * (k + 0.5) / c
            pts.append((th, cx - r * math.cos(th), cy - r * math.sin(th)))
    pts.sort(key=lambda p: p[0])
    return [(x, y) for _, x, y in pts]

def draw_seats(d, pts, cols, rad):
    for (x, y), c in zip(pts, cols):
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=c)

# ---- icons (own line art)
def icon_people(d, cx, cy, s, col=WH, w=5):
    for dx, sc in ((-0.55, 0.8), (0.55, 0.8), (0, 1.0)):
        x = cx + dx * s; r = 0.22 * s * sc
        d.ellipse([x - r, cy - 0.55 * s * sc - r, x + r, cy - 0.55 * s * sc + r], outline=col, width=w)
        d.arc([x - 0.42 * s * sc, cy - 0.15 * s * sc, x + 0.42 * s * sc, cy + 0.7 * s * sc], 180, 360, fill=col, width=w)

def icon_parliament(d, cx, cy, s, col=WH, w=5):
    d.line([cx - s, cy + 0.6 * s, cx + s, cy + 0.6 * s], fill=col, width=w)
    d.rectangle([cx - 0.85 * s, cy + 0.1 * s, cx + 0.85 * s, cy + 0.6 * s], outline=col, width=w)
    for k in range(-3, 4):
        x = cx + k * 0.24 * s; d.line([x, cy + 0.15 * s, x, cy + 0.55 * s], fill=col, width=max(2, w - 2))
    d.arc([cx - 0.55 * s, cy - 0.5 * s, cx + 0.55 * s, cy + 0.6 * s], 180, 360, fill=col, width=w)
    d.line([cx, cy - 0.5 * s, cx, cy - 0.85 * s], fill=col, width=w)

def icon_doc(d, cx, cy, s, col=WH, w=5):
    d.rounded_rectangle([cx - 0.55 * s, cy - 0.75 * s, cx + 0.55 * s, cy + 0.75 * s], 8, outline=col, width=w)
    for k in range(4):
        y = cy - 0.4 * s + k * 0.25 * s; d.line([cx - 0.32 * s, y, cx + 0.32 * s, y], fill=col, width=max(2, w - 2))

def icon_check(d, cx, cy, s, col=(90, 230, 140), w=8):
    d.line([cx - 0.5 * s, cy, cx - 0.15 * s, cy + 0.35 * s, cx + 0.55 * s, cy - 0.4 * s], fill=col, width=w, joint='curve')

def icon_pending(d, cx, cy, s, col=GR, w=6):
    d.ellipse([cx - 0.5 * s, cy - 0.5 * s, cx + 0.5 * s, cy + 0.5 * s], outline=col, width=w)
    d.line([cx, cy, cx, cy - 0.32 * s], fill=col, width=w); d.line([cx, cy, cx + 0.25 * s, cy], fill=col, width=w)

def icon_woman(d, cx, cy, s, col=WH, w=5):
    r = 0.2 * s; d.ellipse([cx - r, cy - 0.6 * s - r, cx + r, cy - 0.6 * s + r], outline=col, width=w)
    d.polygon([(cx, cy - 0.35 * s), (cx - 0.38 * s, cy + 0.45 * s), (cx + 0.38 * s, cy + 0.45 * s)], outline=col, width=w)

def icon_hand(d, cx, cy, s, col=WH, w=5):
    # raised hand (speak up / object)
    d.rounded_rectangle([cx - 0.35 * s, cy - 0.1 * s, cx + 0.35 * s, cy + 0.65 * s], 18, outline=col, width=w)
    for k, hgt in zip(range(4), (0.55, 0.7, 0.65, 0.5)):
        x = cx - 0.27 * s + k * 0.18 * s
        d.rounded_rectangle([x - 0.07 * s, cy - hgt * s, x + 0.07 * s, cy - 0.05 * s], 10, outline=col, width=max(2, w - 2))

def icon_speech(d, cx, cy, s, col=WH, w=5):
    d.rounded_rectangle([cx - 0.7 * s, cy - 0.55 * s, cx + 0.7 * s, cy + 0.35 * s], 18, outline=col, width=w)
    d.line([cx - 0.3 * s, cy + 0.35 * s, cx - 0.45 * s, cy + 0.7 * s, cx, cy + 0.35 * s], fill=col, width=w)
    for k in (-0.3, 0, 0.3): d.ellipse([cx + k * s - 6, cy - 0.1 * s - 6, cx + k * s + 6, cy - 0.1 * s + 6], fill=col)
