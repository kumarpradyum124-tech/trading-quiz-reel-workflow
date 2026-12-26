#!/usr/bin/env python3
"""Voice-driven trading-quiz reel (face-cam hook -> chart quiz -> voiceover explanation).

Run from a WORK folder that contains:
  in/hook.mp4                  creator's on-camera hook (vertical)
  voice/<piece>.wav + voice/segments.json   (made by prep_voice.py)
  face_track.json              (made by track_face.py)

  QUIZ_CONFIG=<chart.json> python3 <repo>/src/compose.py timeline        -> timeline.json
  SAFE_OVERLAY=1 QUIZ_CONFIG=... python3 <repo>/src/compose.py stills 0.6 3.1 5 ...
  QUIZ_CONFIG=... python3 <repo>/src/compose.py video silent.mp4

PER-PROJECT KNOBS (edit for every new reel; see docs/05-build-the-reel.md):
  HOOK_T0      where the usable hook starts in hook.mp4 (just before the first word)
  V_AUR        output time of the chart-reveal phrase ("aur tumhare saamne ...")
  V_Q          output time of the question ("tum kya karoge?")
  TL[...]      which voice segment each step's animation is anchored to
  T_PATTERN / T_ANSWER / T_COMMENT / T_FOLLOW   anchors for the end overlays
  SP_* sprites the on-screen texts (hook line, question, pattern name, answer, CTA)
Check the printed segments of every clip first: segment counts change when the
tempo or the pause settings change, and index-based anchors then point elsewhere.
"""
import os, sys, json, math, subprocess
import numpy as np, cv2
os.environ.setdefault('QUIZ_CONFIG', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'configs', 'ascending_triangle.json'))
import render as R
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = R.W, R.H, R.FPS
clamp, seg, e_out, e_io = R.clamp, R.seg, R.e_out, R.e_io
MONT, INTER = R.MONT, R.INTER
GREEN8 = R.GREEN8
HANDLE = R.CFG['brand']

SEG = json.load(open('voice/segments.json'))
# per-project knobs: project.json in the work folder (optional; defaults = the 2026-12-13 reel)
PJ = json.load(open('project.json')) if os.path.exists('project.json') else {}
FACE = np.array(json.load(open('face_track.json')))   # per frame from hook 0.45 s, 1080x1920 coords

# ---------------------------------------------------------------- timeline (seconds of output video)
HOOK_T0 = PJ.get('HOOK_T0', 0.45)   # hook video/audio trimmed from here
V_AUR = PJ.get('V_AUR', 1.15)       # "aur tumhare saamne ye chart ..."  -> bubble + chart
V_Q = PJ.get('V_Q', 2.78)           # "tum kya karoge?"
T_HOOKTXT = PJ.get('T_HOOKTXT', 0.38)                # "Tum ek TRADER ho..." pops
HOOK_CUTS = [int(round((c - HOOK_T0) * FPS)) for c in PJ.get('HOOK_CUTS', [])]   # jump cuts in hook.mp4 (source s)
POPOUT = PJ.get('POPOUT')           # "break the frame" during the countdown, needs person_masks.npy
H_END = SEG['hook']['segments'][-1][1] + 0.05        # the hook's last word
# full-chart opening (creator, 2026-12-25): the whole question chart, its timeframe and its volume profile build while
# the hook is spoken, so they are all on screen when the countdown starts, right after the last word (no wait). The
# camera zooms during the first second of the countdown.
# "OLD_OPENING": true = the layout before 2026-12-25, only for re-rendering an older reel.
FULL = not PJ.get('OLD_OPENING')
BUILD0, BUILD_SPAN = V_AUR + 0.2, PJ.get('BUILD_SPAN', 1.45)
CD0 = H_END                                          # countdown start
if FULL:
    if not R.CFG.get('timeframe'):
        sys.exit('set "timeframe" in the chart config, e.g. "15 MIN" ("OLD_OPENING": true in project.json only for reels before 2026-12-25)')
    BUILD_SPAN = max(0.5, min(BUILD_SPAN, H_END - 0.4 - BUILD0))   # finished before the last word, so the chart is seen whole
    T_BUILT = BUILD0 + BUILD_SPAN + 0.22
    CD0 = max(H_END, T_BUILT + 0.1)
    V_Q = CD0 + 0.4                                  # zoom and question text, inside the countdown
CD_END = CD0 + 3.0
GAP = 0.15
V2 = CD_END + PJ.get('LEAD_IN', 0.45)        # countdown end -> first explanation line
V3 = V2 + SEG['clip2']['dur'] + GAP
V4 = V3 + SEG['clip3']['dur'] + GAP
V5 = V4 + SEG['clip4']['dur'] + GAP
END = V5 + SEG['clip5']['dur'] + PJ.get('END_TAIL', 0.9)
NFRAMES = int(math.ceil(END * FPS))
s2, s3, s4, s5 = (SEG[k]['segments'] for k in ('clip2', 'clip3', 'clip4', 'clip5'))

BIG = 1e9
# Instagram Reels safe zone (from the size guide): keep text and key elements inside
SAFE = dict(top=220, bottom=1920 - 420, left=35, right=1080 - 35, icons=(950, 1150))  # icons: x>950 for y>1150
# closing view: frame the triangle + breakout (prices ~45..120) between the header and the answer stack
R.CAMS['end'] = (610.0, R.wy(82.5) + 97.0, 1.0)
if PJ.get('END_VIEW'):              # [candle index, price, screen x, screen y, scale]
    _ev = PJ['END_VIEW']
    R.CAMS['end'] = R._cam_putting((R.wx(_ev[0]), R.wy(_ev[1])), (_ev[2], _ev[3]), _ev[4])
if 'hs' not in (R.CFG.get('cams') or {}):
    R.CAMS['hs'] = R._cam_putting(R._circ_mid, (571, 690), 1.6)
ZQ = V_Q if FULL else PJ.get('ZOOM_Q', V_Q - 0.03)   # zoom to the question; the question text pops at V_Q + 0.17 (LESSONS L16)
A = PJ.get('anchors', {})            # offsets (s) inside each clip; None -> the default rule below
def anc(key, default):
    return A[key] if A.get(key) is not None else default
def at_(x):
    """Anchor time: a number is an offset inside clip 2, ["clip3", 1.2] an offset inside that clip."""
    return dict(clip2=V2, clip3=V3, clip4=V4, clip5=V5)[x[0]] + x[1] if isinstance(x, (list, tuple)) else V2 + x
_c0 = s2[2][0] if len(s2) > 2 else s2[0][0]   # default circle anchor; guarded, it is evaluated even when overridden (L35)
R.TL.update(
    build0=BUILD0, build_span=BUILD_SPAN, build_dur=0.22,
    brk0=V5 + anc('brk', 1.15), brk_span=0.9, brk_dur=0.22,
    rewind0=BIG,
    ui_win=(ZQ + 0.15, CD_END + 0.5),
    bs_in=(ZQ + 0.25, ZQ + 0.6), arr_in=(ZQ + 0.3, ZQ + 0.65),
    timer_in=(CD0 - 0.35, CD0 + 0.05), timer_txt_in=(CD0, CD0 + 0.12),
    digits=[(CD0, 3), (CD0 + 1, 2), (CD0 + 2, 1)],
    timer_out=(CD_END, CD_END + 0.25), timer_txt_out=(CD_END, CD_END + 0.15),
    bs_out=(CD_END, CD_END + 0.3), arr_out=(CD_END, CD_END + 0.3),
    ann_out=(BIG, BIG + 1),
    # step 1 (clip 2): resistance line, then the three rejections while you say "teen baar"
    lines={1: V2 + anc('line1', 0.35), 2: V3 + anc('line2', 0.55), 3: BIG}, line_dur=0.7,
    circles=[at_(c) for c in anc('circles', [_c0 + 0.25, _c0 + 0.85, _c0 + 1.45])[:len(R.CIRCLES)]], circ_dur=0.4,
    hs_win=(V2 + 0.4, V3), hs_cap=(V2 + anc('hs_cap', 0.5), V2 + anc('hs_cap', 0.5) + 1.0), hs_out=(V3 - 0.4, V3 - 0.15),
    # coloured FVG bands (chart "fvg_bands"), one start per band inside clip 2; default: with the circles
    fvg=[at_(c) for c in anc('fvg', [_c0 + 0.25, _c0 + 0.85])],
    # bands with "flip" change colour in clip 4 ("... ab support ban gaya"); offset inside clip 4
    fvg_flip=(V4 + anc('fvg_flip', 0.35), V4 + anc('fvg_flip', 0.35) + 0.5),
    # step 2 (clip 3): zone-1 box + brace (when the chart has one), step-2 lines, caption
    sup_box=(V3 + anc('sup_box', 0.35), V3 + anc('sup_box', 0.35) + 0.35),
    brace=(V3 + anc('sup_box', 0.35) + 0.15, V3 + anc('sup_box', 0.35) + 0.5),
    sup_cap=(V3 + anc('sup_cap', s3[min(1, len(s3) - 1)][0]), V3 + anc('sup_cap', s3[min(1, len(s3) - 1)][0]) + 0.9),
    # step 3 (clip 4): squeeze box, arrow, caption
    liq_box=(V4 + 0.35, V4 + 0.65), liq_arrow=(V4 + 0.5, V4 + 0.85), liq_cap=(V4 + 0.7, V4 + 1.8),
)
R.CAM_SEGS = [(ZQ, ZQ + 0.5, 'base', 'quiz'), (CD_END, CD_END + 0.3, 'quiz', 'base'),
              (CD_END + 0.4, CD_END + 0.75, 'base', 'hs'), (V3 - 0.3, V3 + 0.25, 'hs', 'sup'),
              (V4 - 0.3, V4 + 0.25, 'sup', 'liq'), (V5 - 0.1, V5 + 0.6, 'liq', 'end')]

if FULL:
    R.TL.update(full_in=T_BUILT - 0.65, full_poc=T_BUILT - 0.3, ui_win=(CD0 - 0.3, CD_END + 0.5), timer_in=(CD0 - 0.2, CD0 + 0.05),
                full_zoom=(ZQ, ZQ + 0.5), full_out=(CD_END, CD_END + 0.2),
                # the timer and BUY / SELL leave before the chart moves under them
                timer_out=(CD_END, CD_END + 0.12), timer_txt_out=(CD_END, CD_END + 0.08), bs_out=(CD_END, CD_END + 0.12), arr_out=(CD_END, CD_END + 0.12))
    R.use_quiz_all()
T_PATTERN = V4 + anc('pattern', s4[2][0] if len(s4) > 2 else s4[-1][1] - 1.45)   # "Isko kehte hain <pattern>"
T_ANSWER = V5 + anc('answer', s5[2][0] if len(s5) > 2 else s5[-1][0])            # "Sahi jawab tha BUY/SELL"
T_COMMENT = V5 + anc('comment', s5[3][0] if len(s5) > 3 else T_ANSWER - V5 + 1.3)   # "Tumne kya choose kiya? ..."
T_FOLLOW = V5 + anc('follow', s5[4][0] if len(s5) > 4 else s5[-1][0])            # "follow karo @handle"
T_WHY = T_RULE = BIG

# ---- short structure (25-30 s, docs/03 from 2026-12-16): "STRUCTURE": "short" in project.json
#   clip2 = the key signal (step 1: line + circles, 'hs' view)
#   clip3 = what it means (step 3: zone-2 box + arrow + caption, 'liq' view), ends on the pattern name
#   clip4 = answer + why (breakout, SAHI JAWAB, why card)
#   clip5 = rule card, comment prompt, follow
# Step 2 (zone 1 / step-2 lines) is skipped. Anchors are offsets inside the clip; the defaults go by
# meaning, with fallbacks when a clip has fewer segments than expected (LESSONS L15).
SHORT = PJ.get('STRUCTURE') == 'short'
if SHORT:
    _lb = anc('liq_box', 0.35)
    R.TL.update(
        brk0=V4 + anc('brk', -0.25), brk_span=0.9,
        lines={1: V2 + anc('line1', 0.25), 2: BIG, 3: BIG},
        sup_box=(BIG, BIG + 1), brace=(BIG, BIG + 1), sup_cap=(BIG, BIG + 1),
        liq_box=(V3 + _lb, V3 + _lb + 0.3), liq_arrow=(V3 + _lb + 0.15, V3 + _lb + 0.5),
        liq_cap=(V3 + _lb + 0.35, V3 + _lb + 1.45),
        liq_cap_out=(V4 - 0.45, V4 - 0.1),          # the zone-2 caption would sit on the breakout in the end view
    )
    R.CAM_SEGS = [(ZQ, ZQ + 0.5, 'base', 'quiz'), (CD_END, CD_END + 0.3, 'quiz', 'base'),
                  (CD_END + 0.4, CD_END + 0.75, 'base', 'hs'), (V3 - 0.3, V3 + 0.25, 'hs', 'liq'),
                  (V4 - 0.45, V4 + 0.25, 'liq', 'end')]
    T_PATTERN = V3 + anc('pattern', s3[-1][0])                                   # "Isko kehte hain <pattern>"
    T_ANSWER = V4 + anc('answer', s4[0][0] + 0.1)                                # "Sahi jawab hai SELL, ..."
    T_WHY = V4 + anc('why', s4[1][0] if len(s4) > 1 else s4[0][1] - 1.0)          # the reason
    T_RULE = V5 + anc('rule', s5[0][0])                                          # "Rule yaad rakho: ..."
    if PJ.get('ANSWER_CLIP') == 'clip5':
        # "explain first, answer last" (creator, 2026-12-16): clip 4 explains why (and the rule) on the
        # zoomed chart with voiceover captions; clip 5 plays the breakout, SAHI JAWAB, then the rule card
        # as a summary, comment and follow. No why card.
        R.TL.update(brk0=V5 + anc('brk', -0.25), liq_cap_out=(V5 - 0.45, V5 - 0.1))
        R.CAM_SEGS[-1] = (V5 - 0.45, V5 + 0.25, 'liq', 'end')
        T_ANSWER = V5 + anc('answer', s5[0][0] + 0.1)                            # "Isliye sahi jawab hai SELL"
        T_WHY = BIG
        T_RULE = T_ANSWER + anc('rule', 0.6)                                     # rule card under the answer
    T_COMMENT = V5 + anc('comment', s5[-2][0] if len(s5) > 2 else s5[-1][0] - 1.0)   # "Tumne kya socha tha? ..."
    T_FOLLOW = V5 + anc('follow', s5[-1][0])                                     # "... follow kar lo"
# "views": one framing per explanation clip, for reels that teach several zones on one chart (order block
# variations, 2026-12-23): {"clip2": [candle, price, screen x, screen y, scale], "clip3": [...], "clip4": [...]}.
# The camera pans clip by clip, and the zone-2 box/arrow/caption is not used (name the zones with fvg_bands "label").
if SHORT and PJ.get('views'):
    for _k, _v in PJ['views'].items():
        R.CAMS[_k] = R._cam_putting((R.wx(_v[0]), R.wy(_v[1])), (_v[2], _v[3]), _v[4])
    R.TL.update(liq_box=(BIG, BIG + 1), liq_arrow=(BIG, BIG + 1), liq_cap=(BIG, BIG + 1))
    if A.get('line2') is not None:                         # step-2 lines (off in the short structure) come back in clip 3
        R.TL['lines'][2] = V3 + A['line2']
    R.CAM_SEGS = R.CAM_SEGS[:2] + [(CD_END + 0.4, CD_END + 0.75, 'base', 'clip2'),
                                   (V3 - 0.3, V3 + 0.25, 'clip2', 'clip3'), (V4 - 0.3, V4 + 0.25, 'clip3', 'clip4'),
                                   (V5 - 0.45, V5 + 0.25, 'clip4', 'end')]
# "pattern_labels": [{"text": ..., "at": ["clip2", 4.1]}, ...]: several name pills, each replacing the one before;
# an optional "off": ["clip3", 4.4] takes a pill away earlier, when the voice moves on to the next concept inside the clip
PLABELS = [(at_(x['at']), x['text']) for x in PJ.get('pattern_labels', [])]
if PLABELS:
    T_PATTERN = PLABELS[0][0]
T_DISC = T_ANSWER
# "fvg_out" / "circ_out" in anchors: {"0": ["clip4", 0]} fades band / circle 0 there, so finished concepts leave the chart
for _k in ('fvg_out', 'circ_out'):
    R.TL[_k] = {int(i): at_(x) for i, x in anc(_k, {}).items()}
# session breaks and the volume profile (chart "sessions" / "volume_profile", 2026-12-24): anchors "sessions" (one per
# break), "vp" (bars grow), "vp_low" (low-volume tag), "vp_poc" (POC bar + level line); the bars fade as the answer plays
if R.CFG['sessions']:
    R.TL['sessions'] = [at_(x) for x in anc('sessions', [["clip3", 0.3]])]
if R.VP:
    for _k, _d in (('vp', 0.3), ('vp_low', 1.5), ('vp_poc', 3.0)):
        R.TL[_k] = at_(anc(_k, ["clip4", _d]))
    R.TL['vp_out'] = (R.TL['brk0'] - 0.35, R.TL['brk0'])

if FULL:
    R.CAM_SEGS[0] = (ZQ, ZQ + 0.5, 'full', 'quiz_all')
    R.CAM_SEGS[1] = (CD_END + 0.1, CD_END + 0.4, 'quiz_all', 'base')

TIMELINE = dict(full_in=R.TL['full_in'], full_poc=R.TL['full_poc'], hook_need=CD_END + 0.35, V_AUR=V_AUR, build0=R.TL['build0'], build_span=R.TL['build_span'], CD0=CD0, CD_END=CD_END, V2=V2, V3=V3, V4=V4, V5=V5, END=END, T_PATTERN=T_PATTERN,
                T_ANSWER=T_ANSWER, T_COMMENT=T_COMMENT, T_FOLLOW=T_FOLLOW, T_WHY=T_WHY, T_RULE=T_RULE,
                circles=R.TL['circles'], vp=R.TL['vp'], vp_poc=R.TL['vp_poc'], fvg=R.TL['fvg'][:len(R.FVG_BANDS)], pattern_labels=[t for t, _ in PLABELS], fvg_flip=R.TL['fvg_flip'][0] if any(b['flip'] for b in R.FVG_BANDS) else BIG, brk0=R.TL['brk0'], liq_box=R.TL['liq_box'][0], cams=R.CAM_SEGS)

# ---------------------------------------------------------------- sprites
def _cairo(img):
    return R._to_cairo(img)

def sprite(parts, size, weight=800, font=None, stroke=0, pill=None, glow=None, check=False):
    """parts: [(text, rgb)], returns dict(surf, keep, w, h). pill: dict(fill, outline, width, padx, pady)."""
    f = ImageFont.truetype(font or MONT, size)
    if (font or MONT) == MONT:
        f.set_variation_by_axes([weight])
    widths = [f.getlength(t) for t, _ in parts]
    tw = sum(widths)
    cb = f.getbbox('H')
    cap_h = cb[3] - cb[1]
    chk_w = int(cap_h * 1.15) if check else 0
    gap = int(size * 0.35) if check else 0
    padx = pill['padx'] if pill else 0
    pady = pill['pady'] if pill else 0
    m = int(size * 0.9) + stroke * 2
    bw = int(tw + chk_w + gap + 2 * padx)
    bh = int(cap_h + 2 * pady)
    Wc, Hc = bw + 2 * m, bh + 2 * m
    img = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if pill:
        box = [m, m, m + bw, m + bh]
        d.rounded_rectangle(box, radius=bh // 2, fill=pill.get('fill'),
                            outline=pill.get('outline'), width=pill.get('width', 0))
    x = m + padx
    ytop = m + pady - cb[1]
    if check:
        cx0, cy0 = x, m + pady
        col = parts[0][1]
        d.line([(cx0 + chk_w * 0.08, cy0 + cap_h * 0.55), (cx0 + chk_w * 0.40, cy0 + cap_h * 0.92),
                (cx0 + chk_w * 0.95, cy0 + cap_h * 0.08)], fill=col + (255,), width=max(4, size // 9), joint='curve')
        x += chk_w + gap
    for (t, col), w_ in zip(parts, widths):
        d.text((x, ytop), t, font=f, fill=col + (255,), stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        x += w_
    a = np.asarray(img).astype(np.float32) / 255.0
    pm = np.dstack([a[..., :3] * a[..., 3:4], a[..., 3:4]])
    if glow:
        gcol, sig, k = glow
        ga = cv2.GaussianBlur(a[..., 3], (0, 0), sig) * k
        gl = np.dstack([np.full_like(ga, gcol[0] / 255) * ga, np.full_like(ga, gcol[1] / 255) * ga,
                        np.full_like(ga, gcol[2] / 255) * ga, ga])
        pm = pm + gl * (1 - pm[..., 3:4])
    if stroke:   # soft drop shadow for text over video
        sa = cv2.GaussianBlur(a[..., 3], (0, 0), size * 0.12) * 0.55
        sa = np.roll(sa, int(size * 0.06), axis=0)
        sh = np.dstack([np.zeros_like(sa)] * 3 + [sa])
        pm = pm + sh * (1 - pm[..., 3:4])
    pm = np.clip(pm, 0, 1)
    out = Image.fromarray((np.dstack([pm[..., :3] / np.maximum(pm[..., 3:4], 1e-6), pm[..., 3:4]]) * 255).clip(0, 255).astype(np.uint8), 'RGBA')
    surf, keep = _cairo(out)
    return dict(surf=surf, keep=keep, w=Wc, h=Hc)

def put(ctx, sp, x, y, scale=1.0, alpha=1.0):
    if alpha <= 0.003 or scale <= 0.001:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale, scale)
    ctx.set_source_surface(sp['surf'], -sp['w'] / 2, -sp['h'] / 2)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

def pop(t, t0, dur=0.28):
    """scale/alpha for a pop-in with a little overshoot."""
    p = clamp((t - t0) / dur)
    if p <= 0:
        return 0.0, 0.0
    c1 = 1.9
    s = 1 + (c1 + 1) * (p - 1) ** 3 + c1 * (p - 1) ** 2
    return 0.82 + 0.18 * s, min(1.0, p * 2.2)

WHITE = (255, 255, 255)
RED8 = (255, 77, 77)
def _parts(chunk):
    out, col, buf = [], WHITE, ''
    for ch in chunk:
        if ch in '*~':
            if buf:
                out.append((buf, col))
            buf = ''
            tgt = GREEN8 if ch == '*' else RED8
            col = WHITE if col == tgt else tgt
        else:
            buf += ch
    if buf:
        out.append((buf, col))
    return out
# hook texts: project.json "hook_text" / "question_text" ('*green*', '~red~'), "chart_lines" (plain, typed in)
SP_HOOK = sprite(_parts(PJ.get('hook_text', 'Tum ek *TRADER* ho…')), 76, 800, stroke=8)
SP_QUESTION = sprite(_parts(PJ.get('question_text', 'Tum kya *karoge?*')), 70, 800, glow=((255, 255, 255), 14, 0.35))
def _pattern_pill(text):
    return sprite([(text, WHITE)], 44, 800,
                  pill=dict(fill=(0, 0, 0, 170), outline=(255, 255, 255, 235), width=4, padx=34, pady=22),
                  glow=((255, 255, 255), 12, 0.35))
SP_PATTERNS = [(t, _pattern_pill(s)) for t, s in
               (PLABELS or [(T_PATTERN, R.CFG.get('pattern_name', 'ASCENDING TRIANGLE'))])]
SP_ANSWER = sprite([('SAHI JAWAB: ' + R.CFG.get('answer', 'BUY'), (8, 20, 8))], 52, 800, check=True,
                   pill=dict(fill=GREEN8 + (255,), padx=44, pady=28), glow=(GREEN8, 22, 0.9))
SP_COMMENT = sprite([(PJ.get('comment_text', 'Tumne kya choose kiya? '), WHITE), ('Comment karo!', GREEN8)], 35, 600)
# answer stack positions (y); short structure adds a "why" card under SAHI JAWAB, replaced by the rule card on clip 5
STACK = dict(answer=1244, why=1336, comment=1336, follow=1410, disc=1474)
STACK.update(PJ.get('STACK', {}))
def _card(lines, size=40):
    return [sprite(_parts(l), size, 800, stroke=6) for l in lines]
SP_WHY = _card(PJ.get('why_text', []))
SP_RULE = _card(PJ.get('rule_text', []))
SP_FOLLOW = sprite([('FOLLOW  ', GREEN8), (HANDLE, WHITE)], 40, 700,
                   pill=dict(fill=(0, 0, 0, 160), outline=(255, 255, 255, 230), width=3, padx=36, pady=22))
SP_DISC = sprite([('Educational purpose only. Not financial advice.', (150, 150, 150))], 27, 400, font=INTER)
SP_TF = sprite([('TIMEFRAME: ', (205, 205, 205)), (str(R.CFG.get('timeframe') or ''), R.GREEN8)], 26, 700,
               pill=dict(fill=(0, 0, 0, 150), outline=(255, 255, 255, 150), width=2, padx=18, pady=9))
# optional second chart line for longer hooks: {"text": "Jaldi batao… *BUY* ya ~SELL?~", "at": 2.97} replaces chart_lines there
HOOK_LINE2 = PJ.get('hook_line2')
SP_LINE2 = sprite(_parts(HOOK_LINE2['text']), 50, 800, glow=((255, 255, 255), 10, 0.25)) if HOOK_LINE2 else None
HOOK_Y = PJ.get('HOOK_Y', 1140)     # hook text over the full-screen face; 345 for the HeyGen avatar look (it is framed closer)
CHART_LINES = PJ.get('chart_lines', ['Aur tumhare saamne', 'ye chart hai…'])
CHART_T = [R.Txt(s, INTER, 45, res=1.0) for s in CHART_LINES]

# ---------------------------------------------------------------- face video
BUB_C, BUB_R = tuple(PJ.get('BUBBLE', [540.0, 1290.0]))[:2], float(PJ.get('BUBBLE', [0, 0, 160.0])[2])
Q_XY = PJ.get('QUESTION_X', W / 2), PJ.get('QUESTION_Y', 1062)
if FULL:                             # smaller bubble and lower question: the chart gets the room down to y 985
    BUB_C, BUB_R, Q_XY = (540.0, 1340.0), 138.0, (W / 2, PJ.get('FULL_QUESTION_Y', 1046))
_w = FACE[:, 2]
_k = 45
def _smooth_shots(a, k):              # smooth each shot separately so the crop snaps at a jump cut
    b = [0] + [c for c in HOOK_CUTS if 0 < c < len(a)] + [len(a)]
    return np.concatenate([np.convolve(np.pad(a[x:y], k // 2, mode='edge'), np.ones(k) / k, 'valid')
                           for x, y in zip(b, b[1:]) if y > x])
BUB_CORNER = float(PJ.get('BUBBLE_CORNER', 1.0))
FACE_S = np.minimum(_smooth_shots(_w, _k) * 2.15, W - 8)   # crop side; never wider than the video (close-up avatar look)
MASKS = np.load(POPOUT.get('masks', 'popout_masks.npy'), mmap_mode='r') if POPOUT else None
MASK_LUT = (np.clip((np.arange(256) - 90) / (200 - 90), 0, 1) * 255).astype(np.uint8)

class HookVideo:
    def __init__(self):
        self.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', str(HOOK_T0), '-i', 'in/hook.mp4',
                                   '-t', str(CD_END + 0.6), '-vf', f'scale={W}:{H}:flags=lanczos', '-pix_fmt', 'bgra',
                                   '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
        self.idx = -1
        self.frame = None
    def get(self, i):
        while self.idx < i:
            b = self.p.stdout.read(W * H * 4)
            if len(b) < W * H * 4:
                break
            self.frame = np.frombuffer(b, np.uint8).reshape(H, W, 4).copy()
            self.idx += 1
        return self.frame

def rounded_rect(ctx, cx, cy, hw, hh, r):
    r = min(r, hw, hh)
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    ctx.new_path()
    ctx.arc(x1 - r, y0 + r, r, -math.pi / 2, 0)
    ctx.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    ctx.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi)
    ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def draw_face(ctx, frame, fi, v):
    """Full-screen hook video that shrinks into a circular bubble at V_AUR, gone after the countdown."""
    p = e_io(seg(v, V_AUR, V_AUR + 0.6))
    q = 1 - e_io(seg(v, CD_END, CD_END + 0.3))          # exit
    if q <= 0.001:
        return
    i = min(fi, len(FACE) - 1)
    po = 0.0
    if POPOUT:                       # 0..1: how far we are into the break-the-frame look
        # from the moment the bubble forms, while the hook is still spoken (creator, 2026-12-26); before that the head
        # only came out at the countdown and the circle cut it in half: "from": "countdown" re-renders those reels
        if POPOUT.get('from') == 'countdown':
            po = e_io(seg(v, CD0 - POPOUT.get('lead', 0.35), CD0))
        else:
            po = e_io(seg(v, V_AUR + 0.15, V_AUR + 0.6))
    fcx, fcy = FACE[i, 0], FACE[i, 1] + (0.10 + (POPOUT.get('face_up', 0.30) - 0.10) * po if POPOUT else 0.10) * FACE_S[i]
    S = FACE_S[i]
    if p > 0:                        # keep the crop inside the video, or a close-up face leaves empty edges in the bubble
        fcx += (min(max(fcx, S / 2), W - S / 2) - fcx) * p
        fcy += (min(max(fcy, S / 2), H - S / 2) - fcy) * p
    k1 = 2 * BUB_R / S
    k = math.exp(math.log(k1) * p) * q
    cx = fcx + (BUB_C[0] - fcx) * p
    cy = fcy + (BUB_C[1] - fcy) * p
    hw0, hh0 = max(fcx, W - fcx) + 4, max(fcy, H - fcy) + 4
    rad = BUB_R * q
    hw = hw0 + (rad - hw0) * p
    hh = hh0 + (rad - hh0) * p
    vx, vy = cx, cy                    # where the tracked face point lands; the window below may be off-centre
    if 0 < p < 1:                    # while shrinking, the window never opens wider than the scaled video
        wx0, wx1 = max(cx - hw, vx - k * fcx), min(cx + hw, vx + k * (W - fcx))
        wy0, wy1 = max(cy - hh, vy - k * fcy), min(cy + hh, vy + k * (H - fcy))
        cx, cy, hw, hh = (wx0 + wx1) / 2, (wy0 + wy1) / 2, (wx1 - wx0) / 2, (wy1 - wy0) / 2
    rr = rad * p * BUB_CORNER          # 1 = circle, ~0.15 = square with rounded corners
    surf = cairo.ImageSurface.create_for_data(memoryview(frame).cast('B'), cairo.FORMAT_ARGB32, W, H, W * 4)
    if p > 0.02:     # soft shadow/glow behind the bubble
        for wdt, al in ((26, 0.10), (14, 0.16)):
            rounded_rect(ctx, cx, cy, hw, hh, rr)
            ctx.set_source_rgba(1, 1, 1, al * p * q)
            ctx.set_line_width(wdt)
            ctx.stroke()
    ctx.save()
    rounded_rect(ctx, cx, cy, hw, hh, rr)
    ctx.clip()
    ctx.translate(vx, vy)
    ctx.scale(k, k)
    ctx.translate(-fcx, -fcy)
    ctx.set_source_surface(surf, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(min(1.0, q * 1.5))
    ctx.restore()
    if p > 0.02:
        rounded_rect(ctx, cx, cy, hw, hh, rr)
        ctx.set_source_rgba(1, 1, 1, 0.95 * p * min(1, q * 1.5))
        ctx.set_line_width(5)
        ctx.stroke()
    if po > 0.001 and MASKS is not None and (p > 0.98 or POPOUT.get('from') != 'countdown'):
        # break the frame: head, arms and hands (popout mask = hair + skin, no clothes) are drawn
        # again on top of the ring, so they come out of the circle while the shirt and shoulders stay
        # inside. Nothing pops out below the cut line (cy + cut * R), so hands at the waist don't float.
        mk = cv2.resize(np.asarray(MASKS[min(fi, len(MASKS) - 1)]), (W, H), interpolation=cv2.INTER_LINEAR)
        mk = MASK_LUT[mk]                   # drop the faint background haze, keep a soft edge
        # full opacity almost at once: the head then rises out from behind the ring as the face slides
        # up, instead of a half-transparent ghost fading in over it
        mk = (mk.astype(np.uint16) * int(255 * clamp(po * 5)) // 255).astype(np.uint16)
        person = (frame.astype(np.uint16) * mk[..., None] // 255).astype(np.uint8)
        person[..., 3] = mk.astype(np.uint8)
        ps = cairo.ImageSurface.create_for_data(memoryview(person).cast('B'), cairo.FORMAT_ARGB32, W, H, W * 4)
        cut = cy + POPOUT.get('cut', 0.0) * (rad if p >= 1 else hh)
        fe = POPOUT.get('feather', 30.0)
        ctx.save()
        ctx.translate(vx, vy)
        ctx.scale(k, k)
        ctx.translate(-fcx, -fcy)
        ctx.set_source_surface(ps, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_GOOD)
        y0 = fcy + (cut - fe - vy) / k
        y1 = fcy + (cut + fe - vy) / k
        g = cairo.LinearGradient(0, y0, 0, y1)
        a_ = min(1.0, q * 1.5)
        g.add_color_stop_rgba(0, 0, 0, 0, a_)
        g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.mask(g)
        ctx.restore()

# ---------------------------------------------------------------- voiceover captions
# project.json "captions": {"texts": {"clip2": ["text of segment 0", ...], ...}, "y": 1300, "size": 54,
#   "max_chars": 20, "until": "T_ANSWER"}. One text per speech segment of the clip (print the segments
#   first, LESSONS L15). *word* = green, ~word~ = red. Each segment is cut into chunks of <= max_chars,
#   timed in proportion to their length. No speech recognition: the words come from the script.
CAPS = []                                   # (t0, t1, sprite)
_CP = PJ.get('captions')
if _CP:
    _starts = dict(clip2=V2, clip3=V3, clip4=V4, clip5=V5)
    _until = {'T_ANSWER': T_ANSWER, 'END': END}.get(_CP.get('until', 'T_ANSWER'), T_ANSWER)
    _mc = _CP.get('max_chars', 20)
    for clip, texts in _CP['texts'].items():
        segs = SEG[clip]['segments']
        if len(texts) != len(segs):
            print('WARNING captions: %s has %d texts for %d segments' % (clip, len(texts), len(segs)))
        for (a, b), txt in zip(segs, texts):
            words = txt.split()
            plain_len = lambda ws: len(' '.join(ws).replace('*', '').replace('~', ''))
            n = max(1, math.ceil(plain_len(words) / _mc))     # balanced chunks: no one-word leftovers
            while True:
                target, chunks, cur = plain_len(words) / n, [], []
                for w_ in words:
                    if cur and plain_len(cur + [w_]) > target + 3:
                        chunks.append(' '.join(cur)); cur = [w_]
                    else:
                        cur.append(w_)
                if cur:
                    chunks.append(' '.join(cur))
                if all(plain_len(c.split()) <= _mc + 3 for c in chunks) or n > 8:
                    break
                n += 1
            if '|' in txt:                            # hand-placed breaks win: "Isko *Volume Imbalance*|kehte hain."
                chunks = [c.strip() for c in txt.split('|') if c.strip()]
            # keep colour markers balanced inside each chunk
            fixed, open_ = [], ''
            for c in chunks:
                c = open_ + c
                open_ = ''
                for m in '*~':
                    if c.count(m) % 2:
                        c += m; open_ = m
                fixed.append(c)
            lens = [max(4, len(c.replace('*', '').replace('~', ''))) for c in fixed]
            t = _starts[clip] + a
            for c, L in zip(fixed, lens):
                d = (b - a) * L / sum(lens)
                t0, t1 = t, min(t + d + 0.12, _until)
                if t0 < _until:
                    CAPS.append((t0, t1, sprite(_parts(c), _CP.get('size', 54), 800, stroke=7,
                                                 pill=dict(fill=(0, 0, 0, 150), padx=26, pady=18))))
                t += d
    for i in range(len(CAPS) - 1):                # hold each chunk until the next one starts
        if CAPS[i + 1][0] - CAPS[i][1] < 0.45:
            CAPS[i] = (CAPS[i][0], CAPS[i + 1][0], CAPS[i][2])
CAP_Y = _CP.get('y', 1300) if _CP else 1300

# ---------------------------------------------------------------- frame
def frame_at(f, hook=None):
    v = f / FPS
    if v < V_AUR:                                   # full-screen face only
        out = np.zeros((H, W, 4), np.uint8)
    else:
        out = R.render_frame(v)
    surf = cairo.ImageSurface.create_for_data(memoryview(out).cast('B'), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)

    if FULL and v >= V_AUR:                         # timeframe tag under the title, for the whole reel
        put(ctx, SP_TF, W / 2, 407, 1.0, seg(v, V_AUR + 0.2, V_AUR + 0.5))
    # chart-scene captions (screen space)
    t_ln = CD0 if FULL else V_Q                     # the chart lines leave when the countdown / the question starts
    if V_AUR + 0.15 < v < t_ln + 0.1:
        rv = R.typed(CHART_LINES, seg(v, V_AUR + 0.2, max(V_AUR + 0.5, min(V_AUR + 1.1, t_ln - 0.35))))   # fully typed before the zoom
        t_off = HOOK_LINE2['at'] if HOOK_LINE2 else t_ln
        a = 1 - seg(v, t_off - 0.15, t_off)
        for k, T in enumerate(CHART_T):
            T.draw(ctx, W / 2, 474 + k * 53, 'c', reveal=rv[k], alpha=a)
        if HOOK_LINE2 and v > HOOK_LINE2['at']:
            s, a = pop(v, HOOK_LINE2['at'])
            put(ctx, SP_LINE2, W / 2, 492, s, a * (1 - seg(v, t_ln - 0.35, t_ln - 0.2)))   # gone before the timer box draws
    if V_Q < v < CD_END + 0.3:
        s, a = pop(v, ZQ + 0.3 if FULL else PJ.get('T_QTEXT', V_Q + 0.17))
        q_args = (SP_QUESTION, *Q_XY, s, a * (1 - seg(v, CD_END, CD_END + 0.12)))
        if not POPOUT:
            put(ctx, *q_args)
    if v > T_PATTERN:
        t_, sp_ = [x for x in SP_PATTERNS if x[0] < v][-1]
        s, a = pop(v, t_)
        # with several name pills, a pill leaves when the next clip starts talking about the next zone
        off = min([x for x in (V3, V4) if x > t_] + [BIG]) if len(SP_PATTERNS) > 1 else BIG
        off = min([off] + [at_(x['off']) for x in PJ.get('pattern_labels', []) if x.get('off') and abs(at_(x['at']) - t_) < 1e-6])
        put(ctx, sp_, W / 2, 492, s, a * (1 - seg(v, off, off + 0.25)))
    if v > T_ANSWER:
        s, a = pop(v, T_ANSWER, 0.32)
        put(ctx, SP_ANSWER, W / 2, STACK['answer'], s, a)
    for cards, t0, t1 in ((SP_WHY, T_WHY, T_RULE), (SP_RULE, T_RULE, BIG)):
        if cards and t0 < v < t1 + 0.2:
            s, a = pop(v, t0)
            a *= 1 - seg(v, t1, t1 + 0.2)
            for k, sp in enumerate(cards):
                put(ctx, sp, W / 2, STACK['why'] + (k - (len(cards) - 1) / 2) * 52, s, a)
    if v > T_COMMENT:
        s, a = pop(v, T_COMMENT)
        put(ctx, SP_COMMENT, W / 2, STACK['comment'], s, a)
    if v > T_FOLLOW:
        s, a = pop(v, T_FOLLOW)
        put(ctx, SP_FOLLOW, W / 2, STACK['follow'], s, a)
    for t0, t1, sp in CAPS:
        if t0 <= v < t1:
            s, a = pop(v, t0, 0.18)
            put(ctx, sp, W / 2, CAP_Y, s, a)
    if v > T_DISC:
        put(ctx, SP_DISC, W / 2, STACK['disc'], 1.0, 0.9 * seg(v, T_DISC, T_DISC + 0.4))

    # face video + hook text
    if v < CD_END + 0.3 and hook is not None:
        fr = hook.get(f)
        if fr is not None:
            draw_face(ctx, fr, f, v)
    if POPOUT and V_Q < v < CD_END + 0.3:           # question stays readable over the pop-out
        put(ctx, *q_args)
    if v < V_AUR + 0.2:
        s, a = pop(v, T_HOOKTXT)
        put(ctx, SP_HOOK, W / 2, HOOK_Y, s, a * (1 - seg(v, V_AUR, V_AUR + 0.18)))
    surf.flush()
    out[..., 3] = 255
    return out

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'timeline':
        print(json.dumps(TIMELINE, indent=1, default=lambda x: round(x, 3)))
        json.dump(TIMELINE, open('timeline.json', 'w'), indent=1)
    elif mode == 'stills':
        os.makedirs('frames', exist_ok=True)
        want = sorted(int(round(float(s) * FPS)) for s in sys.argv[2:])
        hook = HookVideo()
        for f in want:
            fr = frame_at(f, hook)
            if os.environ.get('SAFE_OVERLAY'):
                fr = fr.copy()
                cv2.rectangle(fr, (SAFE['left'], SAFE['top']), (SAFE['right'], SAFE['bottom']), (0, 255, 255, 255), 3)
                cv2.rectangle(fr, (SAFE['icons'][0], SAFE['icons'][1]), (SAFE['right'], SAFE['bottom']), (0, 0, 255, 255), 3)
            cv2.imwrite('frames/c_%05.2f.png' % (f / FPS), cv2.cvtColor(fr, cv2.COLOR_BGRA2BGR))
            print('wrote', f / FPS)
        hook.p.kill()
    elif mode == 'video':
        out = sys.argv[2]
        tmp = out[:-4] + '.part.mp4'
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
               '-movflags', '+faststart', tmp]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        hook = HookVideo()
        for f in range(NFRAMES):
            p.stdin.write(frame_at(f, hook).tobytes())
            if f % 150 == 0:
                print('frame', f, '/', NFRAMES, flush=True)
        p.stdin.close()
        hook.p.kill()
        if p.wait() == 0:
            os.replace(tmp, out)
            print('done', out)
        else:
            sys.exit('ffmpeg failed')
