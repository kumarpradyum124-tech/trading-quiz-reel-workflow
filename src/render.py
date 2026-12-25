#!/usr/bin/env python3
"""Trading-quiz candlestick reel — 1080x1920, 30 fps, 22.8 s.

Usage:
  QUIZ_CONFIG=quiz.json python3 render.py stills 5.5 13.5 ...   -> frames/t_XX.png
  QUIZ_CONFIG=quiz.json python3 render.py video out.mp4         -> silent mp4
Without QUIZ_CONFIG the built-in example (DEFAULTS below) is rendered.
"""
import math, os, sys, subprocess, random, json
import numpy as np, cv2
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
DUR = 22.8
NFRAMES = round(DUR * FPS)

def _font(names):
    for n in names:
        if os.path.exists(n):
            return n
    sys.exit('font not found: ' + names[0] + ' (set fonts in config)')

# ---------------------------------------------------------------- config
# Prices are on a 0..~120 scale: 0 sits near the bottom of the chart, ~100 near
# the top of the full view, the breakout may go to ~125. Candle i of the first
# `quiz_candles` builds before the question; the rest are the answer/breakout.
DEFAULTS = {
    "brand": "YOUR BRAND",
    "title_white": "TRADING ",
    "title_green": "QUIZ",
    "closes": [8, 14, 10, 22, 17, 30, 25, 38, 33, 46, 41, 52, 56, 98, 84, 88, 83, 87, 80, 76,
               81, 77, 74, 79, 85, 91, 88, 93, 85, 79, 82, 78, 83, 87, 84, 86, 80, 66, 50, 38,
               46, 42, 52, 58, 55, 64, 72, 76, 74, 78, 76, 79, 80,
               84, 82, 89, 95, 93, 101, 108, 106, 114, 121],
    "quiz_candles": 53,
    "first_open": 32,
    "seed": 7,
    "ohlc_overrides": {"0": [32, 34, 5, 8]},          # index -> [o, h, l, c]
    "high_overrides": {"13": 104, "15": 90, "17": 89, "26": 96, "27": 95, "33": 89, "34": 88.5},
    "low_overrides": {"39": 29.5, "41": 33},
    "clamp_range": [48, 52, 73.2, 81.6],                # candles i0..i1 kept within lo..hi
    "candle_spacing": 16.6,
    # step 1 — pattern circles: [candle index (may be fractional), price at circle centre]
    # optional third value: radius (default 44), e.g. a small one for a single candle in a tight view; with a
    # fourth value the two are the x and y radii of an ellipse, for a tall candle without its neighbours
    "circles": [[16, 86.5], [26.5, 92.5], [33.5, 85.5]],
    "circle_caption": ["Potential head and", "shoulders"],
    # step 2 — zone with a brace under it: [from candle, to candle, top price, bottom price]
    "zone1": [3.6, 41.5, 43.0, 29.0],
    "zone1_brace_tip": 0.68,
    "zone1_caption": ["Tested support zone", "and failed to break"],
    # step 3 — zone with an arrow + caption to its lower right
    "zone2": [47.4, 52.6, 82.4, 72.4],
    "zone2_caption": ["Climbed back", "to liquidity zone", "and held"],
    "zone2_caption_size": 21,       # world units; raise it when the 'liq' view is zoomed out (screen px = size x scale)
    "zone2_fill": True,             # False = no grey box, only the arrow + caption (when a coloured band already marks the zone)
    "zone2_side": "right",          # caption/arrow at the zone's lower "right" or lower "left"
    "lines": [],                    # [{"from": [i, p], "to": [i, p], "step": 1|2|3, "dash": false}]
    "fvg_bands": [],                # coloured gap bands drawn behind the candles (step 1), wiped in left to right:
                                    # [{"from": i0, "to": i1, "lo": p, "hi": p, "color": "green"|"red", "flip": false,
                                    #   "label": "TEXT", "label_at": [i, p], "label_size": 24}]  label: optional name tag of the zone
                                    # "flip": true = the band changes to the other colour at TL['fvg_flip'] (breaker block)
    "sessions": [],                 # day / week breaks (NDOG, NWOG): [{"at": 17.5, "lo": p, "hi": p, "left": "DAY 1", "right": "DAY 2"}]
                                    # a dotted vertical line from lo to hi with the two names on top; one start time each in TL['sessions']
    "volume_profile": None,         # {"from": i0, "to": i1, "lo": p, "hi": p, "bin": 1.5, "right": i, "width": candles,
                                    #   "poc_from": i, "low": {"label": "LOW VOLUME", "at": [i, p]}}
                                    # volume by price of candles i0..i1, computed from the candles themselves (each candle = 1 unit,
                                    # 70% over its body, 30% over its range), bars right-aligned at candle position `right`
    "timeframe": None,              # "15 MIN", "1 HOUR", ... shown under the title in every reel (compose.py stops without it)
    "quiz_profile": None,           # volume profile of the full-chart view before the countdown; None = automatic: the
                                    # question candles only, or the "volume_profile" range when the chart has one (same POC)
    "zone1_caption_at": None,       # [i, p] caption centre when zone1 is null (step 2 without a box)
    "clamp_ranges": [],             # extra [i0, i1, lo, hi] wick clamps
    "timer_backing": 0.0,           # 0..1 dark fill inside the countdown box (use if candles sit behind it)
    "header_y": [216, 334],         # brand line, title (cap centres). Instagram-safe: [262, 352]
    "caption_y": 452,               # first line of the step-1 caption under the title
    "fonts": {
        "title": ["/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"],
        "text": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf"],
    },
}
CFG = dict(DEFAULTS)
if os.environ.get('QUIZ_CONFIG'):
    with open(os.environ['QUIZ_CONFIG']) as fh:
        CFG.update(json.load(fh))
if os.environ.get('BRAND'):
    CFG['brand'] = os.environ['BRAND']

MONT = _font(CFG['fonts']['title'])
INTER = _font(CFG['fonts']['text'])
BRAND = CFG['brand']
TITLE_A, TITLE_B = CFG['title_white'], CFG['title_green']

GREEN = (0.20, 1.0, 0.22)
RED = (1.0, 0.15, 0.15)
GREEN8 = (58, 255, 60)

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x
def e_out(p):
    p = clamp(p); return 1 - (1 - p) ** 3
def e_io(p):
    p = clamp(p); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def seg(t, t0, t1):
    return clamp((t - t0) / (t1 - t0))

# ---------------------------------------------------------------- price data
CL = list(CFG['closes'])
NQ = int(CFG['quiz_candles'])   # candles built before the question
NC = len(CL)                    # all candles incl. breakout

rng = random.Random(CFG['seed'])
OHLC = []
prev = float(CFG['first_open'])
for i, c in enumerate(CL):
    o = float(CFG['first_open']) if i == 0 else prev + rng.uniform(-0.7, 0.7)
    if (c >= CL[i - 1] if i else False) and o > c - 0.6:
        o = c - 0.8
    hi = max(o, c) + rng.uniform(0.6, 2.8)
    lo = min(o, c) - rng.uniform(0.6, 2.8)
    OHLC.append([o, hi, lo, c])
    prev = c
for k, v in CFG['ohlc_overrides'].items():
    OHLC[int(k)] = [float(x) for x in v]
for k, v in CFG['high_overrides'].items():
    OHLC[int(k)][1] = float(v)
for k, v in CFG['low_overrides'].items():
    OHLC[int(k)][2] = float(v)
for _cr in ([CFG['clamp_range']] if CFG.get('clamp_range') else []) + list(CFG.get('clamp_ranges') or []):
    i0, i1, lo_, hi_ = _cr
    for i in range(int(i0), int(i1) + 1):
        OHLC[i][1] = min(OHLC[i][1], hi_)
        OHLC[i][2] = max(OHLC[i][2], lo_)

X0, DX = 12.0, float(CFG['candle_spacing'])
def wx(i): return X0 + i * DX
def wy(p): return 1512.0 - 8.09 * p

# ---------------------------------------------------------------- volume profile + session breaks
def profile_bins(v):
    """Volume by price of candles v['from']..v['to']: ([(price lo, price hi, share of the biggest bin)], POC price)."""
    n = int(round((v['hi'] - v['lo']) / v['bin']))
    vol = [0.0] * n
    for o, h, l, c in OHLC[int(v['from']):int(v['to']) + 1]:
        for a, b, w in ((min(o, c), max(o, c), 0.7), (l, h, 0.3)):
            b = max(b, a + 0.2)
            for k in range(n):
                b0 = v['lo'] + k * v['bin']
                vol[k] += w * max(0.0, min(b, b0 + v['bin']) - max(a, b0)) / (b - a)
    k = max(range(n), key=lambda j: vol[j])
    return ([(v['lo'] + j * v['bin'], v['lo'] + (j + 1) * v['bin'], u / vol[k]) for j, u in enumerate(vol)],
            v['lo'] + (k + 0.5) * v['bin'])

VP = CFG.get('volume_profile')
VP_BINS, VP_POC = profile_bins(VP) if VP else ([], None)
# profile of the full-chart view: never includes answer candles, so it can't give the breakout away
_q = OHLC[:NQ]
_qlo, _qhi = min(c[2] for c in _q), max(c[1] for c in _q)
FP = dict(CFG.get('quiz_profile') or VP or {'from': 0, 'to': NQ - 1, 'lo': _qlo, 'hi': _qhi, 'bin': (_qhi - _qlo) / 28})
FP['to'] = min(FP['to'], NQ - 1)
FP_BINS, FP_POC = profile_bins(FP)
VP_HEAD_Y = 530                                          # screen y where the bars have faded out, under the name pill
VP_BLUE, VP_GOLD = (0.38, 0.66, 1.0), (1.0, 0.78, 0.16)

# ---------------------------------------------------------------- camera
def _cam_putting(world, screen, s):
    """Camera (cx, cy, s) that shows world point `world` at screen point `screen`."""
    return (world[0] - (screen[0] - W / 2) / s, world[1] - (screen[1] - H / 2) / s, s)

# annotation layout in world units (base view == screen at scale 1)
CIRC_R = 44.0
CIRCLES = [(wx(c[0]), wy(c[1])) for c in CFG['circles']]
CIRC_RS = [(float(c[2]) if len(c) > 2 else CIRC_R, float(c[-1]) if len(c) > 2 else CIRC_R)
           for c in CFG['circles']]                         # optional radius, or two radii (ellipse), in world units
_z1, _z2 = CFG['zone1'], CFG['zone2']
SUP_BOX = (wx(_z1[0]), wy(_z1[2]), wx(_z1[1]), wy(_z1[3])) if _z1 else None   # x0, y0(top), x1, y1(bottom)
LINES = [dict(a=(wx(l['from'][0]), wy(l['from'][1])), b=(wx(l['to'][0]), wy(l['to'][1])),
              step=int(l.get('step', 1)), dash=bool(l.get('dash', False))) for l in CFG['lines']]
LIQ_BOX = (wx(_z2[0]), wy(_z2[2]), wx(_z2[1]), wy(_z2[3]))
FVG_BANDS = [dict(x0=wx(b['from']), x1=wx(b['to']), y0=wy(b['hi']), y1=wy(b['lo']), col=b.get('color', 'green'),
                  flip=bool(b.get('flip', False)), label=b.get('label'), label_size=b.get('label_size', 24),
                  label_at=(wx(b['label_at'][0]), wy(b['label_at'][1])) if b.get('label_at') else None)
             for b in (CFG.get('fvg_bands') or [])]

_last = (wx(NQ - 1), wy(OHLC[NQ - 1][3]))
_circ_mid = (sum(c[0] for c in CIRCLES) / len(CIRCLES), sum(c[1] for c in CIRCLES) / len(CIRCLES))
if SUP_BOX:
    _sup_mid = ((SUP_BOX[0] + SUP_BOX[2]) / 2, (SUP_BOX[1] + SUP_BOX[3]) / 2)
else:                                   # focus on the step-2 lines
    _pts = [p for L in LINES if L['step'] == 2 for p in (L['a'], L['b'])] or [(540.0, 960.0)]
    _sup_mid = (sum(p[0] for p in _pts) / len(_pts), sum(p[1] for p in _pts) / len(_pts))
_liq_mid = ((LIQ_BOX[0] + LIQ_BOX[2]) / 2, (LIQ_BOX[1] + LIQ_BOX[3]) / 2)
CAMS = {
    'base': (540.0, 960.0, 1.0),
    'quiz': _cam_putting(_last, (673, 738), 1.6),       # last candle, upper-middle right
    'hs':   _cam_putting(_circ_mid, (571, 729), 1.6),   # circles under the caption
    'sup':  _cam_putting(_sup_mid, (481, 1001) if SUP_BOX else (540, 900), 1.5),   # zone 1 / step-2 lines mid-frame
    'liq':  _cam_putting(_liq_mid, (601 if CFG['zone2_side'] == 'right' else W - 601, 836), 1.6),
}
# optional per-chart framing: "cams": {"hs"|"sup"|"liq": [screen_x, screen_y, scale]} for that step's focus point
_FOCUS = {'hs': _circ_mid, 'sup': _sup_mid, 'liq': _liq_mid}
for _k, _v in (CFG.get('cams') or {}).items():
    CAMS[_k] = _cam_putting(_FOCUS[_k], (_v[0], _v[1]), _v[2])
# full-chart view before the countdown: every question candle + the volume profile, fitted between the
# header (y 545) and the face bubble (y 1110), inside the side margins
FP_X0 = wx(NQ - 1) + 16                                  # bars grow from FP_X1 leftwards to FP_X0
FP_X1 = FP_X0 + 8.5 * DX
_near = [c for c in _q[-11:]]                            # candles under the "VOLUME PROFILE" title
FP_TITLE_Y = min(wy(max([c[1] for c in _near] + [FP['hi']])), wy(FP['hi'])) - 26
_fx0, _fx1 = wx(0) - 12, FP_X1 + 66
_fy0 = min([FP_TITLE_Y - 14, wy(_qhi)] + [wy(x['hi']) - 4 for x in CFG['sessions']])
_fy1 = wy(min(_qlo, FP['lo']))
_fs = min(1.15, 990 / (_fx1 - _fx0), 565 / (_fy1 - _fy0))
# zoomed countdown view that goes with it (creator, 2026-12-25: "when you zoom there should be all visible"): only the
# time axis zooms (QV_PITCH), the price axis is fitted so the whole volume profile stays on screen
QV_LAST_X, QV_Y0, QV_Y1, QV_PITCH = 560, 490, 985, 1.45
QV_BARS = (842, 976)                                     # screen x of the profile bars (longest bar .. price side)
_qv_n = int((QV_LAST_X - 35) / (DX * QV_PITCH)) + 1      # candles on screen
_qv = _q[-_qv_n:]
_qt = min([wy(max([c[1] for c in _qv] + [FP['hi']]))] + [wy(x['hi']) - 4 for x in CFG['sessions'] if x['at'] > NQ - _qv_n])
_qb = wy(min([c[2] for c in _qv] + [FP['lo']]))
_qs = min(1.25, (QV_Y1 - QV_Y0) / (_qb - _qt))
CAMS['quiz_all'] = (wx(NQ - 1) - (QV_LAST_X - W / 2) / QV_PITCH, (_qt + _qb) / 2 - ((QV_Y0 + QV_Y1) / 2 - H / 2) / _qs,
                    _qs, QV_PITCH / _qs)
CAMS['ui'] = (540.0, 960.0, 1.6)                         # fixed frame of the timer and BUY / SELL in that view
CAMS['full'] = _cam_putting(((_fx0 + _fx1) / 2, (_fy0 + _fy1) / 2), (540, 827), _fs)
CAM_SEGS = [(4.50, 5.00, 'base', 'quiz'), (11.00, 11.35, 'quiz', 'base'),
            (11.45, 11.80, 'base', 'hs'), (14.10, 14.60, 'hs', 'sup'),
            (17.20, 17.70, 'sup', 'liq'), (19.55, 20.15, 'liq', 'base')]

def _cam4(c):
    return c if len(c) == 4 else (*c, 1.0)

def camera(t):
    """(cx, cy, s, ax): ax stretches the time axis only, like zooming the time axis of a real chart."""
    cur = CAMS[CAM_SEGS[0][2]]
    for t0, t1, a, b in CAM_SEGS:
        if t < t0:
            break
        if t < t1:
            p = e_io(seg(t, t0, t1))
            A, B = _cam4(CAMS[a]), _cam4(CAMS[b])
            s = math.exp(math.log(A[2]) * (1 - p) + math.log(B[2]) * p)
            ax = math.exp(math.log(A[3]) * (1 - p) + math.log(B[3]) * p)
            return (A[0] + (B[0] - A[0]) * p, A[1] + (B[1] - A[1]) * p, s, ax)
        cur = CAMS[b]
    return _cam4(cur)

def apply_cam(ctx, cam):
    cx, cy, s, ax = _cam4(cam)
    ctx.translate(W / 2, H / 2)
    ctx.scale(s * ax, s)
    ctx.translate(-cx, -cy)

# ---------------------------------------------------------------- text sprites
def _to_cairo(img):
    arr = np.asarray(img).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    bgra = np.concatenate([arr[..., 2:3] * a, arr[..., 1:2] * a, arr[..., 0:1] * a, arr[..., 3:4]], axis=2)
    bgra = np.ascontiguousarray(np.clip(bgra + 0.5, 0, 255).astype(np.uint8))
    h, w = bgra.shape[:2]
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra).cast("B"), cairo.FORMAT_ARGB32, w, h, w * 4)
    return surf, bgra

class Txt:
    """Text rendered once with Pillow, drawn anywhere with cairo (world or screen units)."""
    def __init__(self, text, path, size, res=2.0, color=(255, 255, 255), weight=None, tracking=0.0):
        px = size * res
        f = ImageFont.truetype(path, max(1, round(px)))
        if weight:
            f.set_variation_by_axes([weight])
        widths = [f.getlength(ch) for ch in text]
        trk = tracking * px
        ink = (f.getlength(text) if not tracking else sum(widths) + trk * (len(text) - 1))
        asc, desc = f.getmetrics()
        pad = int(px * 0.35) + 2
        img = Image.new('RGBA', (int(math.ceil(ink)) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        if tracking:
            x = pad
            for ch, w_ in zip(text, widths):
                d.text((x, pad), ch, font=f, fill=tuple(color) + (255,))
                x += w_ + trk
        else:
            d.text((pad, pad), text, font=f, fill=tuple(color) + (255,))
        cb = f.getbbox('H')
        self.capc = (pad + (cb[1] + cb[3]) / 2) / res   # cap-height centre, from top
        self.surf, self._keep = _to_cairo(img)
        self.res, self.pad, self.ink = res, pad / res, ink / res
        self.soft = px * 1.4                              # soft wipe edge (image px)

    def draw(self, ctx, x, y, anchor='c', reveal=1.0, alpha=1.0):
        if alpha <= 0.002 or reveal <= 0.0:
            return
        left = x - {'c': self.ink / 2, 'r': self.ink}.get(anchor, 0) - self.pad
        top = y - self.capc
        ctx.save()
        ctx.translate(left, top)
        ctx.scale(1 / self.res, 1 / self.res)
        pat = cairo.SurfacePattern(self.surf)
        pat.set_filter(cairo.FILTER_GOOD)
        ctx.set_source(pat)
        if reveal >= 1.0:
            ctx.paint_with_alpha(alpha)
        else:
            e = self.pad * self.res + reveal * (self.ink * self.res + self.soft)
            g = cairo.LinearGradient(e - self.soft, 0, e, 0)
            g.add_color_stop_rgba(0, 0, 0, 0, alpha)
            g.add_color_stop_rgba(1, 0, 0, 0, 0)
            ctx.mask(g)
        ctx.restore()

def typed(lines, p):
    """Split one typing progress p (0..1) across lines by character count."""
    n = [len(l) for l in lines]
    tot = sum(n)
    out, acc = [], 0
    for k in n:
        out.append(clamp((p * tot - acc) / max(1, k)))   # an empty caption line is allowed
        acc += k
    return out

# world-space sprites
TIMER = {d: Txt('00:0%d' % d, INTER, 50, res=2.2) for d in range(1, 6)}
BUY = Txt('BUY', MONT, 27, res=2.4, weight=700)
SELL = Txt('SELL', MONT, 27, res=2.4, weight=700)
SUP_LINES = list(CFG['zone1_caption'])
SUP_T = [Txt(s, INTER, 21, res=3) for s in SUP_LINES]
LIQ_LINES = list(CFG['zone2_caption'])
LIQ_T = [Txt(s, INTER, CFG['zone2_caption_size'], res=3) for s in LIQ_LINES]
for _b in FVG_BANDS:                    # zone name tags; default place: just past the band's right end
    if _b['label']:
        _b['txt'] = Txt(_b['label'], MONT, _b['label_size'], res=3, weight=800)
        _b['label_at'] = _b['label_at'] or (_b['x1'] + 8, (_b['y0'] + _b['y1']) / 2)
SESS_T = [(Txt(x['left'], MONT, 20, res=3, weight=700), Txt(x['right'], MONT, 20, res=3, weight=700)) for x in CFG['sessions']]
VP_POC_T = Txt('POC', MONT, 26, res=3, weight=800, color=tuple(int(255 * u) for u in VP_GOLD))
VP_LOW_T = Txt(VP['low']['label'], MONT, 20, res=3, weight=800, color=tuple(int(255 * u) for u in VP_BLUE)) if VP and VP.get('low') else None
FP_TITLE_T = Txt('VOLUME PROFILE', MONT, 29, res=3, weight=800, color=tuple(int(255 * u) for u in VP_BLUE))
# screen-space sprite
HS_LINES = list(CFG['circle_caption'])
HS_T = [Txt(s, INTER, 45, res=1.0) for s in HS_LINES]

# ---------------------------------------------------------------- static layers
def make_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - 540) / 640) ** 2 + ((yy - 380) / 560) ** 2
    v = 30.0 * np.exp(-d * 2.0) + 2.0
    v = np.clip(v, 0, 255).astype(np.uint8)
    bgra = np.dstack([v, v, v, np.full_like(v, 255)])
    bgra = np.ascontiguousarray(bgra)
    return cairo.ImageSurface.create_for_data(memoryview(bgra).cast("B"), cairo.FORMAT_ARGB32, W, H, W * 4), bgra

def make_title():
    """Brand line + TRADING QUIZ with soft glow, premultiplied, full width x 560."""
    TH = 560
    img = Image.new('RGBA', (W, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # title
    f = ImageFont.truetype(MONT, 74); f.set_variation_by_axes([800])
    wa, wb = f.getlength(TITLE_A), f.getlength(TITLE_B)
    x = (W - (wa + wb)) / 2
    cb = f.getbbox('H'); capc = (cb[1] + cb[3]) / 2
    y = CFG['header_y'][1] - capc
    d.text((x, y), TITLE_A, font=f, fill=(255, 255, 255, 255))
    d.text((x + wa, y), TITLE_B, font=f, fill=GREEN8 + (255,))
    # brand line (placeholder wordmark: small candle icon + tracked caps)
    fb = ImageFont.truetype(MONT, 33); fb.set_variation_by_axes([400])
    trk = 0.28 * 33
    ws = [fb.getlength(ch) for ch in BRAND]
    bw = sum(ws) + trk * (len(BRAND) - 1)
    icon_w = 30
    bx = (W - (bw + icon_w)) / 2 + icon_w
    cbb = fb.getbbox('H'); bcap = (cbb[1] + cbb[3]) / 2
    BY = CFG['header_y'][0]
    by = BY - bcap
    for ch, w_ in zip(BRAND, ws):
        d.text((bx, by), ch, font=fb, fill=(235, 235, 235, 255))
        bx += w_ + trk
    ix = (W - (bw + icon_w)) / 2 + 6
    d.rectangle([ix + 3, BY - 16, ix + 5, BY + 16], fill=GREEN8 + (255,))
    d.rectangle([ix, BY - 10, ix + 8, BY + 10], fill=GREEN8 + (255,))

    a = np.asarray(img).astype(np.float32) / 255.0
    pm = a[..., :3] * a[..., 3:4]
    al = a[..., 3:4]
    g1 = cv2.GaussianBlur(np.dstack([pm, al]), (0, 0), 6)
    g2 = cv2.GaussianBlur(np.dstack([pm, al]), (0, 0), 22)
    glow = g1 * 0.55 + g2 * 0.75
    glow = np.clip(glow, 0, 1)
    out_rgb = pm + glow[..., :3] * (1 - al)
    out_a = al + glow[..., 3:4] * (1 - al)
    out = np.dstack([out_rgb[..., 2], out_rgb[..., 1], out_rgb[..., 0], out_a[..., 0]])
    out = np.ascontiguousarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8))
    return cairo.ImageSurface.create_for_data(memoryview(out).cast("B"), cairo.FORMAT_ARGB32, W, TH, W * 4), out

BG_SURF, _bg_keep = make_bg()
TITLE_SURF, _title_keep = make_title()

# ---------------------------------------------------------------- geometry helpers
def polyline_trim(pts, p):
    if p <= 0:
        return pts[:1]
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    target = sum(L) * clamp(p)
    out = [pts[0]]
    for i, l in enumerate(L):
        if target >= l:
            out.append(pts[i + 1]); target -= l
        else:
            f = target / l if l else 0
            a, b = pts[i], pts[i + 1]
            out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            break
    return out

def stroke_poly(ctx, pts):
    if len(pts) < 2:
        return
    ctx.move_to(*pts[0])
    for q in pts[1:]:
        ctx.line_to(*q)
    ctx.stroke()

def arrow_head(ctx, tip, ang, ln, wd):
    ctx.move_to(*tip)
    ctx.line_to(tip[0] - ln * math.cos(ang) + wd / 2 * math.sin(ang),
                tip[1] - ln * math.sin(ang) - wd / 2 * math.cos(ang))
    ctx.line_to(tip[0] - ln * math.cos(ang) - wd / 2 * math.sin(ang),
                tip[1] - ln * math.sin(ang) + wd / 2 * math.cos(ang))
    ctx.close_path()
    ctx.fill()

# ---------------------------------------------------------------- annotation layout (world units)
if SUP_BOX:
    BR_TOP = SUP_BOX[3] + 12
    BR_D = 20
    BR_TIP_X = SUP_BOX[0] + CFG['zone1_brace_tip'] * (SUP_BOX[2] - SUP_BOX[0])
    SUP_CAP = (BR_TIP_X, BR_TOP + BR_D + 30)
else:
    _ca = CFG['zone1_caption_at'] or [NQ * 0.6, 20]
    SUP_CAP = (wx(_ca[0]), wy(_ca[1]))
_sg = 1 if CFG['zone2_side'] == 'right' else -1
_bx, _by = (LIQ_BOX[2] if _sg > 0 else LIQ_BOX[0]), LIQ_BOX[3]   # zone-2 bottom corner on that side
LIQ_ARROW = [(_bx + _sg * 41.8, _by + 73.7), (_bx + _sg * 32.8, _by + 25.7), (_bx - _sg * 11.2, _by + 7.7)]  # quad bezier S, C, E
LIQ_TXT_X, LIQ_TXT_Y0, LIQ_LH = _bx + _sg * 39.8, _by + 93.7, 27.0 * CFG['zone2_caption_size'] / 21
LIQ_ANCHOR = 'l' if _sg > 0 else 'r'

def _quiz_w(x, y):
    cx, cy, s = CAMS['quiz']
    return ((x - W / 2) / s + cx, (y - H / 2) / s + cy)
TIMER_C = _quiz_w(242, 496)
TIMER_W, TIMER_H = 274 / 1.6, 134 / 1.6
BUY_P = _quiz_w(870, 596)
SELL_P = _quiz_w(866, 884)
BUY_AR = (_quiz_w(712, 722), _quiz_w(836, 612))
SELL_AR = (_quiz_w(712, 744), _quiz_w(836, 858))

def cam_xy(cam, x, y):
    cx, cy, s, ax = _cam4(cam)
    return (x - cx) * s * ax + W / 2, (y - cy) * s + H / 2

QUIZ_ALL = False
def use_quiz_all():
    """Switch the countdown to the view that keeps the whole volume profile (compose.py, full-chart opening)."""
    global QUIZ_ALL, TIMER_C, BUY_P, SELL_P, BUY_AR, SELL_AR
    QUIZ_ALL = True
    ui = lambda x, y: ((x - W / 2) / 1.6 + W / 2, (y - H / 2) / 1.6 + H / 2)
    cam = CAMS['quiz_all']
    # BUY / SELL sit between the last candle and the profile, around the last price
    y = clamp(cam_xy(cam, 0, wy(OHLC[NQ - 1][3]))[1], 590, 880)
    BUY_P, SELL_P = ui(712, y - 100), ui(712, y + 100)
    BUY_AR, SELL_AR = (ui(588, y - 10), ui(698, y - 92)), (ui(588, y + 10), ui(698, y + 92))
    # countdown box: the emptiest spot left of the last candle, top left when several are equal
    pts = [(*cam_xy(cam, wx(i), wy(c[1])), cam_xy(cam, 0, wy(c[2]))[1]) for i, c in enumerate(_q)]
    full = [(*cam_xy(CAMS['full'], wx(i), wy(c[1])), cam_xy(CAMS['full'], 0, wy(c[2]))[1]) for i, c in enumerate(_q)]
    ypoc = cam_xy(cam, 0, wy(FP_POC))[1]
    def cost(x, yy):
        hit = sum(w * max(0, min(b, yy + 80) - max(a, yy - 80)) for ps, w in ((pts, 1), (full, 0.25))   # zoomed / full view
                  for px, a, b in ps if abs(px - x) < 150)
        for z in CFG['sessions']:                        # and clear of the day / week names
            sx, sy = cam_xy(cam, wx(z['at']), wy(z['hi']))
            hit += 200 * (abs(sx - x) < 260 and abs(sy + 10 - yy) < 85)
        return hit + 25 * (abs(yy - ypoc) < 75) + 0.01 * (x - 180) + 0.005 * (yy - 510)
    TIMER_C = ui(*min(((x, yy) for x in range(180, 441, 20) for yy in range(510, 916, 15)), key=lambda q: cost(*q)))

# ---------------------------------------------------------------- timeline
# Every animation time lives here. The defaults are the 22.8 s template; a
# voice-driven reel replaces TL (and CAM_SEGS) with times taken from the voiceover.
TL = dict(
    build0=0.05, build_span=4.24, build_dur=0.25,      # question candles
    brk0=19.70, brk_span=0.55, brk_dur=0.20,           # answer / breakout candles
    rewind0=20.90, rewind_span=1.75,                   # loop rewind (set rewind0 huge to disable)
    ui_win=(4.7, 11.4),
    timer_in=(4.75, 5.15), timer_out=(10.95, 11.2),
    timer_txt_in=(5.0, 5.2), timer_txt_out=(10.95, 11.1),
    digits=[(5.0, 5), (6.6, 4), (7.7, 3), (8.8, 2), (9.9, 1)],
    bs_in=(4.8, 5.15), bs_out=(11.0, 11.3),
    arr_in=(4.85, 5.2), arr_out=(11.0, 11.3),
    ann_out=(20.90, 21.15),
    circles=[11.75, 12.05, 12.35], circ_dur=0.4,
    lines={1: 11.70, 2: 14.55, 3: 17.60}, line_dur=0.6,
    fvg_out={}, circ_out={},                           # {index: time}: that band / circle fades out there (a concept that is done)
    fvg=[11.75, 12.35], fvg_dur=0.5,                   # one start time per fvg_bands entry
    fvg_flip=(1e9, 1e9 + 0.5),                         # bands with "flip" change colour over this window
    sessions=[1e9], vp=1e9, vp_low=1e9, vp_poc=1e9, vp_out=(1e9, 1e9 + 1),   # session breaks, volume profile (compose.py times them)
    full_in=1e9, full_poc=1e9, full_zoom=(1e9, 1e9 + 1), full_out=(1e9, 1e9 + 1),   # full-chart view (compose.py times it)
    sup_box=(14.5, 14.85), brace=(14.65, 15.0), sup_cap=(14.75, 15.75),
    liq_box=(17.55, 17.85), liq_arrow=(17.65, 18.0), liq_cap=(17.8, 18.9),
    hs_win=(11.8, 14.25), hs_cap=(11.85, 12.9), hs_out=(14.0, 14.2),
)

def candle_growth(i, t):
    if i < NQ:
        s0 = TL['build0'] + i * (TL['build_span'] / NQ)
        g = e_out(seg(t, s0, s0 + TL['build_dur']))
    else:
        s0 = TL['brk0'] + (i - NQ) * (TL['brk_span'] / max(1, NC - NQ))
        g = e_out(seg(t, s0, s0 + TL['brk_dur']))
    td = TL['rewind0'] + (NC - 1 - i) / (NC / TL['rewind_span'])
    if t > td - 0.12:
        g *= 1 - e_io(seg(t, td - 0.12, td))
    return g

# ---------------------------------------------------------------- scene drawing
def draw_candles(ctx, t):
    for i, (o, h, l, c) in enumerate(OHLC):
        g = candle_growth(i, t)
        if g <= 0.001:
            continue
        x = wx(i)
        col = GREEN if c >= o else RED
        cc = o + (c - o) * g
        hh = o + (h - o) * g
        ll = o + (l - o) * g
        ctx.set_source_rgb(*col)
        ctx.rectangle(x - 1.0, wy(hh), 2.0, wy(ll) - wy(hh))
        ctx.fill()
        top, bot = wy(max(o, cc)), wy(min(o, cc))
        if bot - top < 1.6:
            m = (top + bot) / 2; top, bot = m - 0.8, m + 0.8
        ctx.rectangle(x - 5.2, top, 10.4, bot - top)
        ctx.fill()

def _left(table, k, t):
    """1 until item k's fade-out time in `table`, then 0 over 0.4 s."""
    return 1 - seg(t, table[k], table[k] + 0.4) if k in table else 1.0

def draw_fvg_bands(ctx, t, glow=False):
    """Coloured FVG bands behind the candles; where two overlap the colours mix (BPR)."""
    for k, b in enumerate(FVG_BANDS):
        A = (1 - seg(t, *TL['ann_out'])) * _left(TL['fvg_out'], k, t)
        t0 = TL['fvg'][min(k, len(TL['fvg']) - 1)]
        p = e_out(seg(t, t0, t0 + TL['fvg_dur']))
        if p <= 0 or A <= 0:
            continue
        c0, c1 = (GREEN, RED) if b['col'] == 'green' else (RED, GREEN)
        f = e_io(seg(t, *TL['fvg_flip'])) if b['flip'] else 0.0
        r, g, bl = (u + (w - u) * f for u, w in zip(c0, c1))
        x1 = b['x0'] + (b['x1'] - b['x0']) * p
        ctx.set_source_rgba(r, g, bl, (0.04 if glow else 0.24) * A)
        ctx.rectangle(b['x0'], b['y0'], x1 - b['x0'], b['y1'] - b['y0'])
        ctx.fill()
        ctx.set_source_rgba(r, g, bl, (0.10 if glow else 0.75) * A)
        ctx.set_line_width(1.6)
        for y in (b['y0'], b['y1']):
            ctx.move_to(b['x0'], y); ctx.line_to(x1, y)
        ctx.stroke()

def draw_band_labels(ctx, t, glow=False):
    for k, b in enumerate(FVG_BANDS):
        A = (1 - seg(t, *TL['ann_out'])) * _left(TL['fvg_out'], k, t)
        if b['label']:
            t0 = TL['fvg'][min(k, len(TL['fvg']) - 1)] + 0.25
            b['txt'].draw(ctx, b['label_at'][0], b['label_at'][1], 'l', reveal=e_out(seg(t, t0, t0 + 0.4)),
                          alpha=A * (0.45 if glow else 1.0))

def draw_sessions(ctx, t, glow=False):
    A = 1 - seg(t, *TL['ann_out'])
    for k, x in enumerate(CFG['sessions']):
        t0 = TL['sessions'][min(k, len(TL['sessions']) - 1)]
        p = e_out(seg(t, t0, t0 + 0.45))
        p = max(p, e_out(seg(t, TL['full_in'], TL['full_in'] + 0.45)) * (1 - seg(t, *TL['full_out'])))   # full-chart view
        if p <= 0 or A <= 0:
            continue
        X, y0, y1 = wx(x['at']), wy(x['hi']), wy(x['lo'])
        ctx.save()
        ctx.set_source_rgba(1, 1, 1, (0.2 if glow else 0.7) * A)
        ctx.set_line_width(1.8)
        ctx.set_dash([5, 6])
        ctx.move_to(X, y0); ctx.line_to(X, y0 + (y1 - y0) * p)
        ctx.stroke()
        ctx.restore()
        ctx.save()
        ctx.translate(X, y0 + 10)
        ctx.scale(1 / camera(t)[3], 1)
        for T, sg, an in ((SESS_T[k][0], -1, 'r'), (SESS_T[k][1], 1, 'l')):
            T.draw(ctx, sg * 10, 0, an, alpha=A * p * (0.3 if glow else 0.95))
        ctx.restore()

def draw_volume_profile(ctx, t, glow=False):
    """Volume-by-price bars behind the candles, right-aligned; the POC bar turns gold and sends out its level line."""
    A = (1 - seg(t, *TL['ann_out']))
    if not VP or A <= 0 or t <= TL['vp']:
        return
    xr, wd = wx(VP['right']), VP['width'] * DX
    bars = A * (1 - seg(t, *TL['vp_out']))           # the bars leave before the answer candles; the POC line stays
    q = e_out(seg(t, TL['vp_poc'], TL['vp_poc'] + 0.4))
    n = len(VP_BINS)
    cam = camera(t)
    for k, (lo, hi, v) in enumerate(VP_BINS):
        head = seg(cam_xy(cam, 0, wy(hi))[1], VP_HEAD_Y, VP_HEAD_Y + 60)   # a tight view must not push bars into the header
        p = e_out(seg(t, TL['vp'] + 0.35 * k / n, TL['vp'] + 0.35 * k / n + 0.45))
        is_poc = v >= 1.0
        col = [u + (g - u) * (q if is_poc else 0) for u, g in zip(VP_BLUE, VP_GOLD)]
        ctx.set_source_rgba(*col, (0.10 if glow else 0.55 + (0.4 * q if is_poc else 0)) * bars * head)
        L = wd * v * p
        ctx.rectangle(xr - L, wy(hi) + 0.8, L, wy(lo) - wy(hi) - 1.6)
        ctx.fill()
    if q > 0:
        x0 = wx(VP['poc_from'])
        ctx.set_source_rgba(*VP_GOLD, (0.25 if glow else 0.95) * A)
        ctx.set_line_width(2.4)
        ctx.move_to(xr, wy(VP_POC)); ctx.line_to(xr - (xr - x0) * q, wy(VP_POC))
        ctx.stroke()
        VP_POC_T.draw(ctx, xr + 7, wy(VP_POC), 'l', alpha=A * q * (0.4 if glow else 1.0))
    if VP_LOW_T:
        VP_LOW_T.draw(ctx, wx(VP['low']['at'][0]), wy(VP['low']['at'][1]), 'l', reveal=e_out(seg(t, TL['vp_low'], TL['vp_low'] + 0.4)),
                      alpha=bars * (0.4 if glow else 1.0))

def draw_full_profile(ctx, t, cam, glow=False):
    """Volume profile of the full-chart view and the countdown (screen space, behind the candles). The bars follow the
    camera's price axis and slide to their own column when the view zooms, so the whole profile stays visible."""
    if not TL['full_in'] < t < TL['full_out'][1]:
        return
    A = 1 - seg(t, *TL['full_out'])
    z = e_io(seg(t, *TL['full_zoom']))
    sy = lambda p: cam_xy(cam, 0, wy(p))[1]
    mix = lambda a, b: a + (b - a) * z
    f0, f1 = (cam_xy(CAMS['full'], x, 0)[0] for x in (FP_X0, FP_X1))
    x0, x1 = mix(f0, QV_BARS[0]), mix(f1, QV_BARS[1])
    k_t = mix(CAMS['full'][2], 0.94)                      # text scale
    def text(T, x, y, anchor, **kw):
        ctx.save(); ctx.translate(x, y); ctx.scale(k_t, k_t); T.draw(ctx, 0, 0, anchor, **kw); ctx.restore()
    q = e_out(seg(t, TL['full_poc'], TL['full_poc'] + 0.4))
    if q > 0:                                             # level line; dimmed where BUY / SELL sit
        y, xl = sy(FP_POC), max(0.0, cam_xy(cam, wx(FP['from']), 0)[0])
        xc = cam_xy(cam, wx(NQ - 1), 0)[0] + 16
        ctx.set_line_width(2.4)
        for a, b, al in ((xl, xc, 0.85), (xc, x0, 0.85 - 0.5 * z)):
            a = max(a, x1 - (x1 - xl) * q)
            if b > a:
                ctx.set_source_rgba(*VP_GOLD, (0.2 if glow else al) * A)
                ctx.move_to(a, y); ctx.line_to(b, y); ctx.stroke()
    n = len(FP_BINS)
    for k, (lo, hi, v) in enumerate(FP_BINS):
        t0 = TL['full_in'] + 0.3 * k / n
        L = (x1 - x0) * v * e_out(seg(t, t0, t0 + 0.4))
        g = q if v >= 1.0 else 0.0
        ctx.set_source_rgba(*[u + (w - u) * g for u, w in zip(VP_BLUE, VP_GOLD)], (0.10 if glow else 0.6 + 0.35 * g) * A)
        ctx.rectangle(x1 - L, sy(hi) + 0.8, L, sy(lo) - sy(hi) - 1.6)
        ctx.fill()
    ty = mix(cam_xy(CAMS['full'], 0, FP_TITLE_Y)[1], sy(FP['hi']) - 26)
    text(FP_TITLE_T, mix(cam_xy(CAMS['full'], FP_X1 + 60, 0)[0], 1040), ty, 'r', alpha=A * (0.4 if glow else 1.0),
         reveal=e_out(seg(t, TL['full_in'] + 0.1, TL['full_in'] + 0.5)))
    if q > 0:
        text(VP_POC_T, x1 + 6, sy(FP_POC), 'l', alpha=q * A * (0.4 if glow else 1.0))

def draw_quiz_ui(ctx, t, glow=False):
    ta = 0.55 if glow else 1.0
    # --- quiz UI: timer box + countdown, BUY / SELL arrows
    if TL['ui_win'][0] < t < TL['ui_win'][1]:
        frac = e_out(seg(t, *TL['timer_in'])) if t < TL['timer_out'][0] else 1 - e_io(seg(t, *TL['timer_out']))
        if frac > 0:
            cx, cy = TIMER_C
            x0, y0, x1, y1 = cx - TIMER_W / 2, cy - TIMER_H / 2, cx + TIMER_W / 2, cy + TIMER_H / 2
            if CFG['timer_backing'] > 0 and not glow:
                ctx.set_source_rgba(0, 0, 0, CFG['timer_backing'] * frac)
                ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
                ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.95)
            ctx.set_line_width(3.0)
            ctx.set_line_join(cairo.LINE_JOIN_MITER)
            ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
            stroke_poly(ctx, polyline_trim([(x0, y0), (x1, y0), (x1, y1)], frac))
            stroke_poly(ctx, polyline_trim([(x0, y0), (x0, y1), (x1, y1)], frac))
        ta_t = seg(t, *TL['timer_txt_in']) * (1 - seg(t, *TL['timer_txt_out']))
        if ta_t > 0:
            chg, d = TL['digits'][0]
            for k_, (tc, dg) in enumerate(TL['digits']):
                if t >= tc:
                    chg, d = tc, dg
            pop = 0.35 + 0.65 * e_out(seg(t, chg, chg + 0.12)) if chg != TL['digits'][0][0] else 1.0
            TIMER[d].draw(ctx, TIMER_C[0], TIMER_C[1], 'c', alpha=ta_t * pop * ta)
        # BUY / SELL
        rv = e_out(seg(t, *TL['bs_in'])) if t < TL['bs_out'][0] else 1 - e_io(seg(t, *TL['bs_out']))
        BUY.draw(ctx, BUY_P[0], BUY_P[1], 'l', reveal=rv, alpha=ta)
        SELL.draw(ctx, SELL_P[0], SELL_P[1], 'l', reveal=rv, alpha=ta)
        ap = e_out(seg(t, *TL['arr_in'])) if t < TL['arr_out'][0] else 1 - e_io(seg(t, *TL['arr_out']))
        if ap > 0.01:
            for (S, E), col in ((BUY_AR, GREEN), (SELL_AR, RED)):
                ex, ey = S[0] + (E[0] - S[0]) * ap, S[1] + (E[1] - S[1]) * ap
                ang = math.atan2(E[1] - S[1], E[0] - S[0])
                ctx.set_source_rgb(*col)
                ctx.set_line_width(2.8)
                ctx.set_line_cap(cairo.LINE_CAP_BUTT)
                hl = 13 * min(1, ap * 1.5)
                ctx.move_to(*S)
                ctx.line_to(ex - hl * 0.6 * math.cos(ang), ey - hl * 0.6 * math.sin(ang))
                ctx.stroke()
                arrow_head(ctx, (ex, ey), ang, hl, 12 * min(1, ap * 1.5))

def draw_world(ctx, t, glow=False):
    draw_fvg_bands(ctx, t, glow)
    draw_sessions(ctx, t, glow)
    draw_volume_profile(ctx, t, glow)
    draw_candles(ctx, t)
    draw_band_labels(ctx, t, glow)
    A = 1 - seg(t, *TL['ann_out'])          # global annotation fade at the end
    ta = 0.55 if glow else 1.0              # text strength in glow pass

    if not QUIZ_ALL:
        draw_quiz_ui(ctx, t, glow)
    if A <= 0:
        return

    # --- head & shoulders circles (dashed, drawn on)
    for k, (cx, cy) in enumerate(CIRCLES):
        tc = TL['circles'][min(k, len(TL['circles']) - 1)]
        p = e_out(seg(t, tc, tc + TL['circ_dur']))
        if p <= 0:
            continue
        ctx.save()
        ctx.set_source_rgba(1, 1, 1, 0.95 * A * _left(TL['circ_out'], k, t))
        ctx.set_line_width(2.4)
        rx, ry = CIRC_RS[k]
        circ = math.pi * (3 * (rx + ry) - math.sqrt((3 * rx + ry) * (rx + 3 * ry)))   # perimeter
        ctx.set_dash([circ / 9 * 0.74, circ / 9 * 0.26])
        a0 = -math.pi * 0.75
        ctx.new_sub_path()
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(1, ry / rx)
        ctx.arc(0, 0, rx, a0, a0 + 2 * math.pi * p)
        ctx.restore()                                      # stroke with an even line width
        ctx.stroke()
        ctx.restore()

    # --- support zone box + brace + caption
    # --- trend / level lines, drawn on at the start of their step
    for L in LINES:
        p = e_out(seg(t, TL['lines'][L['step']], TL['lines'][L['step']] + TL['line_dur']))
        if p <= 0:
            continue
        (ax, ay), (bx, by) = L['a'], L['b']
        ctx.save()
        ctx.set_source_rgba(1, 1, 1, 0.92 * A)
        ctx.set_line_width(2.6)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if L['dash']:
            ctx.set_dash([14, 9])
        ctx.move_to(ax, ay)
        ctx.line_to(ax + (bx - ax) * p, ay + (by - ay) * p)
        ctx.stroke()
        ctx.restore()

    pb = e_out(seg(t, *TL['sup_box'])) if SUP_BOX else 0
    if pb > 0:
        x0, y0, x1, y1 = SUP_BOX
        ctx.save()
        ctx.rectangle(x0, y0 - 5, (x1 - x0) * pb, y1 - y0 + 10)
        ctx.clip()
        ctx.set_source_rgba(0.80, 0.80, 0.80, (0.07 if glow else 0.50) * A)
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
        ctx.fill()
        ctx.restore()
    pbr = e_out(seg(t, *TL['brace'])) if SUP_BOX else 0
    if pbr > 0:
        x0, x1 = SUP_BOX[0], SUP_BOX[2]
        xt, yt, d = BR_TIP_X, BR_TOP, BR_D
        ym, q = yt + d / 2, d * 0.9
        ctx.save()
        ctx.rectangle(xt - (xt - x0 + 4) * pbr, yt - 4, (xt - x0 + 4) * pbr + (x1 - xt + 4) * pbr, d + 8)
        ctx.clip()
        ctx.set_source_rgba(1, 1, 1, 0.9 * A)
        ctx.set_line_width(1.8)
        ctx.move_to(x0, yt)
        ctx.curve_to(x0, ym - 2, x0 + q * 0.2, ym, x0 + q, ym)
        ctx.line_to(xt - q, ym)
        ctx.curve_to(xt - q * 0.25, ym, xt, ym + 1, xt, yt + d)
        ctx.curve_to(xt, ym + 1, xt + q * 0.25, ym, xt + q, ym)
        ctx.line_to(x1 - q, ym)
        ctx.curve_to(x1 - q * 0.2, ym, x1, ym - 2, x1, yt)
        ctx.stroke()
        ctx.restore()
    if t > TL['sup_cap'][0]:
        rv = typed(SUP_LINES, seg(t, *TL['sup_cap']))
        for k, T in enumerate(SUP_T):
            T.draw(ctx, SUP_CAP[0], SUP_CAP[1] + k * 27, 'c', reveal=rv[k], alpha=A * ta)

    # --- liquidity zone box + arrow + caption
    pl = e_out(seg(t, *TL['liq_box']))
    if pl > 0 and CFG['zone2_fill']:
        x0, y0, x1, y1 = LIQ_BOX
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sw, sh = (x1 - x0) * (0.6 + 0.4 * pl), (y1 - y0) * (0.6 + 0.4 * pl)
        ctx.set_source_rgba(0.80, 0.80, 0.80, (0.07 if glow else 0.50) * A * pl)
        ctx.rectangle(cx - sw / 2, cy - sh / 2, sw, sh)
        ctx.fill()
    pa = e_out(seg(t, *TL['liq_arrow']))
    if pa > 0:
        S, C, E = LIQ_ARROW
        pts = []
        for k in range(41):
            u = k / 40
            pts.append(((1 - u) ** 2 * S[0] + 2 * (1 - u) * u * C[0] + u * u * E[0],
                        (1 - u) ** 2 * S[1] + 2 * (1 - u) * u * C[1] + u * u * E[1]))
        tp = polyline_trim(pts, pa)
        # without the grey box the arrow leaves together with its caption
        aa = 1.0 if CFG['zone2_fill'] else 1 - seg(t, *TL.get('liq_cap_out', (1e9, 1e9 + 1)))
        ctx.set_source_rgba(1, 1, 1, 0.95 * A * aa)
        ctx.set_line_width(2.4)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if len(tp) >= 2:
            a, b = tp[-2], tp[-1]
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            back = [(b[0] - 7 * math.cos(ang), b[1] - 7 * math.sin(ang))]
            stroke_poly(ctx, tp[:-1] + back)
            arrow_head(ctx, b, ang, 12, 11)
    if t > TL['liq_cap'][0]:
        rv = typed(LIQ_LINES, seg(t, *TL['liq_cap']))
        ca = A * ta * (1 - seg(t, *TL.get('liq_cap_out', (1e9, 1e9 + 1))))   # optional fade (short structure)
        for k, T in enumerate(LIQ_T):
            T.draw(ctx, LIQ_TXT_X, LIQ_TXT_Y0 + k * LIQ_LH, LIQ_ANCHOR, reveal=rv[k], alpha=ca)

def draw_screen(ctx, t, glow=False):
    if TL['hs_win'][0] < t < TL['hs_win'][1]:
        rv = typed(HS_LINES, seg(t, *TL['hs_cap']))
        a = 1 - seg(t, *TL['hs_out'])
        for k, T in enumerate(HS_T):
            T.draw(ctx, W / 2, CFG['caption_y'] + k * 53, 'c', reveal=rv[k], alpha=a * (0.5 if glow else 1.0))

# ---------------------------------------------------------------- frame
GQ = 4  # glow buffer downscale
def render_frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_surface(BG_SURF, 0, 0)
    ctx.paint()
    cam = camera(t)
    draw_full_profile(ctx, t, cam)
    ctx.save(); apply_cam(ctx, cam); draw_world(ctx, t); ctx.restore()
    if QUIZ_ALL:
        ctx.save(); apply_cam(ctx, CAMS['ui']); draw_quiz_ui(ctx, t); ctx.restore()
    draw_screen(ctx, t)
    ctx.set_source_surface(TITLE_SURF, 0, 0)
    ctx.paint()

    gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // GQ, H // GQ)
    g = cairo.Context(gs)
    g.scale(1 / GQ, 1 / GQ)
    draw_full_profile(g, t, cam, glow=True)
    g.save(); apply_cam(g, cam); draw_world(g, t, glow=True); g.restore()
    if QUIZ_ALL:
        g.save(); apply_cam(g, CAMS['ui']); draw_quiz_ui(g, t, glow=True); g.restore()
    draw_screen(g, t, glow=True)

    surf.flush(); gs.flush()
    main = np.ndarray((H, W, 4), np.uint8, buffer=surf.get_data())
    ga = np.ndarray((H // GQ, W // GQ, 4), np.uint8, buffer=gs.get_data())
    b1 = cv2.GaussianBlur(ga, (0, 0), 1.6)
    b2 = cv2.GaussianBlur(ga, (0, 0), 6.0)
    gl = cv2.addWeighted(b1, 0.7, b2, 1.0, 0)
    gl = cv2.resize(gl, (W, H), interpolation=cv2.INTER_LINEAR)
    out = cv2.add(main, gl)
    out[..., 3] = 255
    return out

# ---------------------------------------------------------------- main
if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs('frames', exist_ok=True)
        for s in sys.argv[2:]:
            t = float(s)
            fr = render_frame(t)
            cv2.imwrite('frames/t_%05.2f.png' % t, cv2.cvtColor(fr, cv2.COLOR_BGRA2BGR))
            print('wrote', t)
    elif mode == 'video':
        out = sys.argv[2]
        tmp = out[:-4] + '.part.mp4'
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(NFRAMES):
            fr = render_frame(f / FPS)
            p.stdin.write(fr.tobytes())
            if f % 60 == 0:
                print('frame', f, flush=True)
        p.stdin.close()
        if p.wait() == 0:
            os.replace(tmp, out)
            print('done', out)
        else:
            sys.exit('ffmpeg failed')
