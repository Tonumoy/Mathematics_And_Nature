"""Thumbs-up hand, side view, as a backlit silhouette with a soft rim light (own drawing)."""
import numpy as np, cv2
from PIL import Image, ImageDraw
W, H = 1080, 1920
_MASK = {}
def hand_mask(s=2):
    if s in _MASK: return _MASK[s]
    im = Image.new('L', (W * s, H * s), 0); d = ImageDraw.Draw(im)
    def P(x, y): return (x * s, y * s)
    def rr(x0, y0, x1, y1, r): d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), r * s, fill=255)
    # forearm + sleeve from bottom right, angled
    d.polygon([P(390, 1920), P(700, 1920), P(640, 1500), P(420, 1500)], fill=255)
    # fist (knuckles face right)
    rr(360, 1120, 640, 1530, 90)
    # four curled fingers, stacked, bulging right
    for i in range(4):
        y0 = 1150 + i * 92
        rr(470, y0, 690 - i * 6, y0 + 96, 46)
    # thumb: base pad + upright digit, slight lean
    d.polygon([P(372, 1180), P(470, 1150), P(500, 980), P(395, 960)], fill=255)
    rr(392, 800, 505, 1060, 56)
    a = np.asarray(im, np.float32) / 255
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    # finger gaps (dark creases) drawn as separate mask
    g = Image.new('L', (W * s, H * s), 0); dg = ImageDraw.Draw(g)
    for i in range(1, 4):
        y = (1150 + i * 92) * s
        dg.line((560 * s, y, (690 - i * 6) * s, y), fill=255, width=5 * s)
    gaps = cv2.resize(np.asarray(g, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
    _MASK[s] = (a, gaps); return _MASK[s]

def draw_hand(a, dx=0.0):
    m, gaps = hand_mask()
    M = np.float32([[1, 0, dx], [0, 1, 0]])
    m = cv2.warpAffine(m, M, (W, H)); gaps = cv2.warpAffine(gaps, M, (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.8)
    # rim light: edge on the upper-right side (light from the sky)
    sh = cv2.warpAffine(m, np.float32([[1, 0, -7], [0, 1, 7]]), (W, H))
    rim = np.clip(m - sh, 0, 1)
    fade = np.clip((1700 - np.arange(H, dtype=np.float32)) / 250, 0, 1)[:, None]
    rim = rim * fade
    body = np.array([0.020, 0.024, 0.040], np.float32)
    a[:] = a * (1 - m[..., None]) + body * m[..., None]
    a += rim[..., None] * np.array([0.35, 0.48, 0.85], np.float32) * 1.3
    a += cv2.GaussianBlur(rim, (0, 0), 6)[..., None] * np.array([0.15, 0.22, 0.45], np.float32)
    a -= (gaps * m)[..., None] * 0.0
    # subtle rim on finger creases
    a += (cv2.GaussianBlur(gaps, (0, 0), 1.0) * m)[..., None] * np.array([0.10, 0.14, 0.26], np.float32)
    return a
