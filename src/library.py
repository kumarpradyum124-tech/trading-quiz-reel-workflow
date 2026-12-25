#!/usr/bin/env python3
"""Hook and B-roll library: analyse new clips, keep a catalogue, pick the best hook for a reel.

The library lives in the project's shared folder (LIB, default /mnt/project-files/library):
  library/catalog.json                       every hook (with its takes) and every B-roll
  library/hooks/H###_<look>_<line>/          original.mp4, take1.mp4 ..., contact_sheet.png, notes.md
  library/broll/B###_<look>_<action>.mp4

  python3 library.py analyse <video>                  shots, speech per shot, loudness, motion, a score per take
  python3 library.py add-hook <video> <id> <look> "<line>" [--words words.json]
  python3 library.py add-broll <video> <id> <look> "<description>"
  python3 library.py pick [--answer BUY|SELL] [--pattern <name>]   best hook take + B-roll + project.json knobs
  python3 library.py used <hook_id> <take> <broll_id> <reel>       log a use (do this when a reel ships)

The words of a hook come from ElevenLabs Scribe (LESSONS L38): upload the audio with the ElevenLabs
connector, transcribe it, and save the "words" list as JSON. add-hook then sets V_AUR on the word
"chart" (or the second phrase) and V_Q on "buy"/"kya" for each take.

Score of a take (higher is better; see docs/04 "Choosing a hook"):
  + 1.0 x voice emphasis (dB spread while speaking: a flat read scores low)
  + 2.0 if the speech is 2.6 s or shorter (countdown starts by about 3 s)
  - 0.6 x body motion (busy gestures make a jumpy bubble crop)
  + 1.0 if the take ends in a calm pose that matches a B-roll of the same look
pick() then skips the take used in the last reel, prefers a different look (shirt or place) than
the last reel, and prefers hooks never used or used least.
"""
import os, sys, json, subprocess, shutil, datetime
import numpy as np

LIB = os.environ.get('LIB', '/mnt/project-files/library')
CAT = os.path.join(LIB, 'catalog.json')


def _load():
    if os.path.exists(CAT):
        return json.load(open(CAT))
    return {'hooks': [], 'broll': [], 'uses': []}


def _save(c):
    tmp = CAT + '.tmp'
    json.dump(c, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, CAT)


def _probe(v):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,width,height',
                          '-of', 'json', v], capture_output=True, text=True).stdout
    j = json.loads(out)
    vs = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    return dict(duration=float(j['format']['duration']), width=vs['width'], height=vs['height'],
                has_audio=any(s['codec_type'] == 'audio' for s in j['streams']))


def _gray(v, a=0.0, d=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + \
          ['-i', v, '-vf', 'scale=90:160,format=gray,fps=30', '-f', 'rawvideo', '-']
    b = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, 160, 90).astype(np.int16)


def _energy(v, a=0.0, d=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(a)] + (['-t', str(d)] if d else []) + \
          ['-i', v, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.int16).astype(float) / 32768
    w = 800                                     # 50 ms
    if len(x) < w:
        return np.array([-90.0])
    r = np.sqrt(np.array([(x[i:i + w] ** 2).mean() for i in range(0, len(x) - w + 1, w)])) + 1e-9
    return 20 * np.log10(r)


def cuts(v):
    """Jump cuts (s): frame-difference spikes, at least 0.5 s apart (LESSONS L26)."""
    g = _gray(v)
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    med = np.median(d)
    out = []
    for i in np.argsort(-d):
        if d[i] < max(8.0, 4 * med):
            break
        t = (i + 1) / 30
        if all(abs(t - c) > 0.5 for c in out):
            out.append(round(t, 3))
    return sorted(out)


def speech_segments(db, gate=-35.0, min_gap=0.25):
    sp = db > gate
    segs, start = [], None
    for i, s in enumerate(sp):
        t = i * 0.05
        if s and start is None:
            start = t
        if not s and start is not None:
            segs.append([start, t]); start = None
    if start is not None:
        segs.append([start, len(sp) * 0.05])
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [[round(a, 2), round(b, 2)] for a, b in merged if b - a > 0.15]


def analyse(v):
    info = _probe(v)
    cs = cuts(v)
    bounds = [0.0] + cs + [info['duration']]
    shots = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        db = _energy(v, a, b - a) if info['has_audio'] else np.array([-90.0])
        segs = speech_segments(db)
        g = _gray(v, a, b - a)
        motion = float(np.abs(np.diff(g, axis=0)).mean()) if len(g) > 1 else 0.0
        tail = g[-15:] if len(g) >= 15 else g
        end_motion = float(np.abs(np.diff(tail, axis=0)).mean()) if len(tail) > 1 else 0.0
        talk = db[db > -35]
        sh = dict(start=round(a, 3), end=round(b, 3),
                  speech=[[round(a + s, 2), round(a + e, 2)] for s, e in segs],
                  speech_len=round(sum(e - s for s, e in segs), 2),
                  emphasis_db=round(float(talk.std()) if len(talk) > 4 else 0.0, 2),
                  motion=round(motion, 2), end_motion=round(end_motion, 2))
        sh['score'] = score(sh)
        shots.append(sh)
    return dict(file=v, **info, cuts=cs, shots=shots)


def score(sh, calm_end_bonus=True):
    if not sh['speech']:
        return 0.0
    s = 1.0 * sh['emphasis_db'] + (2.0 if sh['speech_len'] <= 2.6 else 0.0) - 0.6 * sh['motion']
    if calm_end_bonus and sh['end_motion'] < 1.5:
        s += 1.0
    return round(s, 2)


def _next_id(items, prefix):
    n = max([int(x['id'][1:4]) for x in items] + [0]) + 1
    return '%s%03d' % (prefix, n)


def add_hook(v, hid, look, line, words=None):
    c = _load()
    a = analyse(v)
    d = os.path.join(LIB, 'hooks', hid)
    os.makedirs(d, exist_ok=True)
    shutil.copy(v, os.path.join(d, 'original' + os.path.splitext(v)[1]))
    W = json.load(open(words)) if words else []
    takes = []
    for k, sh in enumerate([s for s in a['shots'] if s['speech']], 1):
        t0 = max(sh['start'], sh['speech'][0][0] - 0.2)
        t1 = min(sh['end'], sh['speech'][-1][1] + 0.1)
        tk = dict(take=k, src=[round(t0, 2), round(t1, 2)], speech=sh['speech'], score=sh['score'],
                  emphasis_db=sh['emphasis_db'], motion=sh['motion'], end_motion=sh['end_motion'])
        ww = [w for w in W if t0 <= w.get('start', -1) < t1]
        for w in ww:            # chart reveal on "chart"/"saamne", question on "buy"/"kya"
            txt = w['text'].lower()
            if 'V_AUR' not in tk and ('chart' in txt or 'saamne' in txt):
                tk['V_AUR'] = round(w['start'] - t0 - 0.1, 2)
            if 'V_Q' not in tk and (txt.startswith('buy') or txt.startswith('kya')):
                tk['V_Q'] = round(w['start'] - t0, 2)
        out = os.path.join(d, 'take%d.mp4' % k)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-i', v, '-t', str(t1 - t0 + 0.1),
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', out],
                       check=True)
        tk['file'] = os.path.relpath(out, LIB)
        tk['dur'] = round(t1 - t0 + 0.1, 2)
        takes.append(tk)
    c['hooks'] = [h for h in c['hooks'] if h['id'] != hid] + [dict(
        id=hid, look=look, line=line, added=str(datetime.date.today()), available=True,
        folder=os.path.relpath(d, LIB), duration=a['duration'], cuts=a['cuts'], takes=takes,
        words=bool(W))]
    _save(c)
    print(json.dumps(c['hooks'][-1], indent=1, ensure_ascii=False))


def add_broll(v, bid, look, desc):
    c = _load()
    info = _probe(v)
    out = os.path.join(LIB, 'broll', '%s.mp4' % bid)
    if os.path.abspath(v) != os.path.abspath(out):
        shutil.copy(v, out)
    g = _gray(v)
    motion = float(np.abs(np.diff(g, axis=0)).mean())
    c['broll'] = [b for b in c['broll'] if b['id'] != bid] + [dict(
        id=bid, look=look, description=desc, file=os.path.relpath(out, LIB), duration=round(info['duration'], 2),
        motion=round(motion, 2), added=str(datetime.date.today()), next_start=0.0)]
    _save(c)
    print(json.dumps(c['broll'][-1], indent=1))


BROLL_NEED = 6.9     # s of B-roll after the hook: 3.0 full-chart view + 0.45 zoom + 3.0 countdown + the bubble's exit


def pick(answer=None, pattern=None):
    c = _load()
    last = c['uses'][-1] if c['uses'] else {}
    last_look = next((h['look'] for h in c['hooks'] if h['id'] == last.get('hook')), None)
    last_type = next((h.get('type') for h in c['hooks'] if h['id'] == last.get('hook')), None)
    n_used, hook_used = {}, {}
    for u in c['uses']:
        hook_used[u['hook']] = hook_used.get(u['hook'], 0) + 1
        n_used[(u['hook'], u['take'])] = n_used.get((u['hook'], u['take']), 0) + 1
    best = None
    for h in c['hooks']:
        if not h.get('available', True):
            continue
        for t in h['takes']:
            if (h['id'], t['take']) == (last.get('hook'), last.get('take')):
                continue                                  # never the same take twice in a row
            s = t['score']
            if last_look and h['look'] != last_look:
                s += 1.5                                  # a different shirt/place than the last reel
            s -= 1.0 * n_used.get((h['id'], t['take']), 0)
            s -= 2.0 * hook_used.get(h['id'], 0)          # rotate through all hooks before repeating one
            if last_type and h.get('type') == last_type:
                s -= 1.5                                  # vary the hook style (loss, urgency, curiosity, ...)
            fits = [f.lower() for f in h.get('fits', [])]
            if pattern and any(f in pattern.lower() or pattern.lower() in f for f in fits):
                s += 4.0                                  # the hook's promise matches the chart (retention: payoff)
            elif pattern and fits and 'any' not in fits:
                s -= 2.0                                  # e.g. "ek candle ne game palat diya" on a chart with no key candle
            if best is None or s > best[0]:
                best = (s, h, t)
    if best is None:
        sys.exit('no available hook in the library')
    _, h, t = best
    # B-roll: same look (shirt/place) first, then a mood that suits the hook style, then least used
    b_used = {}
    for u in c['uses']:
        b_used[u.get('broll')] = b_used.get(u.get('broll'), 0) + 1
    def b_score(b):
        return ((3.0 if b['look'] == h['look'] else 0.0) + (1.0 if h.get('type') in b.get('suits', []) else 0.0)
                - 0.8 * b_used.get(b['id'], 0) - (2.0 if b['id'] == last.get('broll') else 0.0))
    br = sorted([b for b in c['broll'] if b['duration'] >= BROLL_NEED], key=b_score, reverse=True)
    b = br[0] if br else None
    dur = t.get('dur', t['src'][1] - t['src'][0] + 0.1)        # the take file is src + 0.1 s
    knobs = dict(HOOK_T0=0.0, T_HOOKTXT=0.2, V_AUR=t.get('V_AUR', 0.85), V_Q=max(t.get('V_Q', dur - 1.0), t.get('V_AUR', 0.85) + 0.3),
                 HOOK_CUTS=[round(dur, 2)] if b else [])
    # the zoom to the question ends as the hook ends (countdown starts right after); the build may
    # overlap the zoom by ~0.2 s (2026-12-17 reel: build 1.05-2.05, zoom 1.85, countdown 2.39)
    for k in ('hook_text', 'chart_lines', 'question_text'):
        if k in h:
            knobs[k] = h[k]
    knobs['ZOOM_Q'] = round(max(knobs['V_Q'], dur - 0.55), 2)
    knobs['V_Q'] = knobs['ZOOM_Q']                    # chart_lines stay up until the zoom to the question
    # short hooks (L42): give chart_lines at least ~0.3 s of typing and the build ~0.4 s in the wide view
    knobs['V_Q'] = round(max(knobs['V_Q'], knobs['V_AUR'] + 0.75), 2)
    knobs['ZOOM_Q'] = round(max(knobs['ZOOM_Q'], knobs['V_AUR'] + 0.6), 2)
    knobs['T_QTEXT'] = round(max(knobs['ZOOM_Q'] + 0.3, knobs['V_Q'] + 0.1), 2)
    knobs['BUILD_SPAN'] = round(max(0.9, min(1.45, knobs['ZOOM_Q'] + 0.2 - (knobs['V_AUR'] + 0.2))), 2)
    res = dict(hook=h['id'], take=t['take'], file=os.path.join(LIB, t['file']), line=h['line'], look=h['look'],
               broll=b['id'] if b else None, broll_file=os.path.join(LIB, b['file']) if b else None,
               broll_start=round(max(0.0, min(b.get('next_start', 0.0), b['duration'] - BROLL_NEED)), 2) if b else None, project_json=knobs)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def used(hid, take, bid, reel):
    c = _load()
    c['uses'].append(dict(hook=hid, take=int(take), broll=bid, reel=reel, date=reel[:10] if reel[:4].isdigit() else str(datetime.date.today())))
    for b in c['broll']:
        if b['id'] == bid:                                # next reel starts the B-roll later (fresh frames)
            # alternate between the start and the end of the clip, the only two windows most clips have room for
            late = round(max(0.0, b['duration'] - BROLL_NEED), 2)
            b['next_start'] = 0.0 if b.get('next_start', 0.0) > 0 else late
    _save(c)
    print('logged', c['uses'][-1])


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'analyse':
        print(json.dumps(analyse(a[1]), indent=1))
    elif a[0] == 'add-hook':
        w = a[a.index('--words') + 1] if '--words' in a else None
        add_hook(a[1], a[2], a[3], a[4], w)
    elif a[0] == 'add-broll':
        add_broll(a[1], a[2], a[3], a[4])
    elif a[0] == 'pick':
        pick(a[a.index('--answer') + 1] if '--answer' in a else None,
             a[a.index('--pattern') + 1] if '--pattern' in a else None)
    elif a[0] == 'used':
        used(*a[1:5])
    else:
        sys.exit(__doc__)
