"""Shorts engine: per-frame animated scenes + TTS + music + SFX + karaoke subtitles.
Usage: see make_short_example.py. Scenes are functions scene(fr, u, d, T) that draw on Frame `fr`
(u = seconds into scene, d = scene duration, T = global seconds)."""
import numpy as np, cv2, math, subprocess, wave, os, random
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import lfilter, butter
import soundfile as sf

W, H, FPS, OW, OH = 720, 1280, 24, 1080, 1920
S = OW / W
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
SR = 24000
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_vig = np.clip(1.12 - np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) * 0.5, 0.2, 1)[..., None]
_rng = np.random.default_rng(7)
_fonts = {}


def font(sz):
    sz = int(sz)
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]


class Frame:
    def __init__(self, top=(8, 10, 20), bot=(2, 2, 6)):
        t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        self.img = (np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t) * np.ones((1, W, 1), np.float32)
        self.texts = []
        self.flash = 0.0      # additive white 0..1
        self.shake = 0.0      # px
        self.punch = 0.0      # extra zoom
        self.tilt = 0.0       # degrees
        self.aberr = 0.0      # chromatic aberration px
        self.grain = 3.5
        self.dark = 1.0       # global brightness multiplier
        self.nocut = False    # True: no punch-zoom/flash at scene starts (continuous scenes)

    # --- drawing helpers (coordinates in 720x1280 space; colors RGB 0-255) ---
    def glow(self, cx, cy, r, col, k=1.0):
        x0, x1 = int(max(0, cx - r * 3)), int(min(W, cx + r * 3))
        y0, y1 = int(max(0, cy - r * 3)), int(min(H, cy + r * 3))
        if x1 <= x0 or y1 <= y0: return
        d = np.sqrt((_xx[y0:y1, x0:x1] - cx) ** 2 + (_yy[y0:y1, x0:x1] - cy) ** 2) / max(r, 1e-3)
        m = k / (1 + 4 * d * d) * np.clip(1 - d / 3, 0, 1)
        self.img[y0:y1, x0:x1] += m[..., None] * np.array(col, np.float32)

    def ring(self, cx, cy, r, thick, col, k=1.0):
        x0, x1 = int(max(0, cx - r - thick * 2)), int(min(W, cx + r + thick * 2))
        y0, y1 = int(max(0, cy - r - thick * 2)), int(min(H, cy + r + thick * 2))
        if x1 <= x0 or y1 <= y0: return
        d = np.abs(np.sqrt((_xx[y0:y1, x0:x1] - cx) ** 2 + (_yy[y0:y1, x0:x1] - cy) ** 2) - r)
        m = np.clip(1 - d / thick, 0, 1) * k
        self.img[y0:y1, x0:x1] += m[..., None] * np.array(col, np.float32)

    def poly(self, pts, col):
        cv2.fillPoly(self.img, [np.array(pts, np.int32)], tuple(float(c) for c in col), lineType=cv2.LINE_AA)

    def rect(self, x0, y0, x1, y1, col):
        cv2.rectangle(self.img, (int(x0), int(y0)), (int(x1), int(y1)), tuple(float(c) for c in col), -1, cv2.LINE_AA)

    def circle(self, cx, cy, r, col, thick=-1):
        cv2.circle(self.img, (int(cx), int(cy)), int(max(r, 0)), tuple(float(c) for c in col), thick, cv2.LINE_AA)

    def line(self, p0, p1, col, thick=3):
        cv2.line(self.img, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), tuple(float(c) for c in col), int(thick), cv2.LINE_AA)

    def stars(self, n=120, seed=1, speed=0.0, T=0.0, col=(255, 255, 255)):
        r = np.random.default_rng(seed)
        xs, ys, bs = r.random(n) * W, r.random(n) * H, r.random(n)
        for x, y, b in zip(xs, ys, bs):
            yy = (y + speed * T * (0.3 + b)) % H
            self.img[int(yy), int(x)] += np.array(col, np.float32) * (0.3 + 0.7 * b)
            if b > 0.8: self.glow(x, yy, 3, col, 0.5)

    def text(self, s, x, y, size=70, col=(255, 255, 255), scale=1.0, alpha=1.0, rot=0, stroke=True, glowcol=None):
        self.texts.append((s, x, y, size * scale, col, alpha, rot, stroke, glowcol))


def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_back(x): x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def _overlay_text(rgb, texts):
    if not texts: return rgb
    pil = Image.fromarray(rgb)
    for (s, x, y, size, col, alpha, rot, stroke, glowcol) in texts:
        if alpha <= 0.01 or size < 4: continue
        f = font(size * S)
        lay = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)) if (rot or alpha < 1 or glowcol) else None
        d = ImageDraw.Draw(lay if lay is not None else pil, 'RGBA')
        sw = max(2, int(size * S / 12)) if stroke else 0
        a = int(255 * min(alpha, 1))
        if glowcol:
            g = Image.new('RGBA', (OW, OH), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.text((x * S, y * S), s, font=f, fill=glowcol + (200,), anchor='mm')
            g = g.filter(ImageFilter_blur(size * S / 6)); pil.paste(g, (0, 0), g)
        d.text((x * S, y * S), s, font=f, fill=tuple(col) + (a,), anchor='mm', stroke_width=sw, stroke_fill=(0, 0, 0, a))
        if lay is not None:
            if rot: lay = lay.rotate(rot, center=(x * S, y * S), resample=Image.BICUBIC)
            pil.paste(lay, (0, 0), lay)
    return np.asarray(pil)


def ImageFilter_blur(r):
    from PIL import ImageFilter
    return ImageFilter.GaussianBlur(r)


def finish(fr, u):
    img = fr.img * fr.dark
    z = 1 + fr.punch + (0 if fr.nocut else 0.07 * math.exp(-u * 10))
    sx = (_rng.random() - .5) * 2 * fr.shake; sy = (_rng.random() - .5) * 2 * fr.shake
    M = cv2.getRotationMatrix2D((W / 2, H / 2), fr.tilt, z); M[0, 2] += sx; M[1, 2] += sy
    img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    if fr.aberr > 0.2:
        a = int(round(fr.aberr))
        img[..., 0] = np.roll(img[..., 0], a, 1); img[..., 2] = np.roll(img[..., 2], -a, 1)
    img = img * _vig
    img += _rng.normal(0, fr.grain, (H, W, 1)).astype(np.float32)
    img += fr.flash * 255 + (0 if fr.nocut else 255 * 0.22 * math.exp(-u * 18))
    out = np.clip(img, 0, 255).astype(np.uint8)
    out = cv2.resize(out, (OW, OH), interpolation=cv2.INTER_CUBIC)
    return _overlay_text(out, fr.texts)


# ---------------------------- audio ----------------------------
def _env(n, a, d): e = np.ones(n, np.float32); na = int(a * SR); e[:na] = np.linspace(0, 1, na); nd = int(d * SR); e[-nd:] *= np.linspace(1, 0, nd); return e
def _lp(x, fc, o=2): b, a = butter(o, fc / (SR / 2), 'low'); return lfilter(b, a, x)
def _hp(x, fc, o=2): b, a = butter(o, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def _t(d): return np.arange(int(d * SR)) / SR


def sfx(kind, d=1.0, f=0):
    r = np.random.default_rng(abs(hash(kind)) % 999)
    t = _t(d); n = len(t)
    if kind == 'whoosh':
        x = _lp(r.normal(0, 1, n), 2500) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
        return x * 0.35
    if kind == 'boom':
        fr_ = 110 * np.exp(-t * 3.2) + 28
        x = np.sin(2 * np.pi * np.cumsum(fr_) / SR) * np.exp(-t * 2.2) + _lp(r.normal(0, 1, n), 900) * np.exp(-t * 5) * 0.9
        return np.tanh(x * 1.6) * 0.9
    if kind == 'hit':
        x = np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 18) + 45) / SR) * np.exp(-t * 9) + r.normal(0, .3, n) * np.exp(-t * 60)
        return x * 0.9
    if kind == 'riser':
        fr_ = 150 + 1800 * (t / d) ** 2
        x = np.sin(2 * np.pi * np.cumsum(fr_) / SR) * 0.3 + _hp(r.normal(0, 1, n), 2000) * 0.25
        return x * (t / d) ** 2 * 0.7
    if kind == 'ring':   # tinnitus
        return np.sin(2 * np.pi * (f or 7800) * t) * 0.12 * np.exp(-t / (d * 0.6)) * np.minimum(t * 40, 1)
    if kind == 'tick':
        return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 90) * 0.5
    if kind == 'whisper':
        return _lp(_hp(r.normal(0, 1, n), 1500), 6000) * np.sin(np.pi * np.clip(t / d, 0, 1)) * 0.25
    if kind == 'boing':
        fr_ = 260 + 520 * np.clip(t / 0.18, 0, 1) ** 0.6
        return np.sin(2 * np.pi * np.cumsum(fr_) / SR) * np.exp(-t * 7) * 0.5
    if kind == 'pop':
        return np.sin(2 * np.pi * np.cumsum(220 * np.exp(-t * 30) + 90) / SR) * np.exp(-t * 22) * 0.7
    if kind == 'ding':
        return (np.sin(2 * np.pi * 1568 * t) + 0.4 * np.sin(2 * np.pi * 2349 * t)) * np.exp(-t * 3.5) * 0.4
    if kind == 'wobble':
        fr_ = 700 - 380 * np.clip(t / d, 0, 1) + 40 * np.sin(2 * np.pi * 14 * t)
        return np.sin(2 * np.pi * np.cumsum(fr_) / SR) * np.exp(-t * 2.5) * 0.35
    if kind == 'fanfare':
        x = np.zeros(n)
        for i, fq in enumerate([523.3, 659.3, 784, 1046.5]):
            o = int(i * 0.11 * SR); tt = t[:max(0, n - o)]
            x[o:] += (np.sign(np.sin(2 * np.pi * fq * tt)) * 0.18 + np.sin(2 * np.pi * fq * tt) * 0.2) * np.exp(-tt * 3)
        return x
    if kind == 'sting':  # horror violin-ish screech
        fr_ = 900 + 500 * np.sin(2 * np.pi * 6 * t) + 600 * (t / d)
        return np.sign(np.sin(2 * np.pi * np.cumsum(fr_) / SR)) * 0.12 * np.exp(-t * 2)
    return np.zeros(n)


def music(dur, mood='dark', seed=0):
    r = np.random.default_rng(seed); t = _t(dur); n = len(t)
    out = np.zeros(n)
    def pad(freqs, amp):
        o = np.zeros(n)
        for fq in freqs:
            for det in (-0.6, 0, 0.7):
                ph = r.random() * 6.28
                o += np.sin(2 * np.pi * (fq + det) * t + ph + 0.4 * np.sin(2 * np.pi * 0.2 * t)) * amp
                o += np.sin(2 * np.pi * (fq * 2 + det) * t + ph) * amp * 0.25
        return o
    if mood == 'dark':
        out += pad([55, 82.4, 110, 130.8], 0.06) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.08 * t))
        for b in np.arange(0.5, dur, 1.0):     # heartbeat
            for off, g in ((0, 1), (0.22, 0.6)):
                i = int((b + off) * SR); th = _t(0.35)[:max(0, min(int(0.35 * SR), n - i))]
                out[i:i + len(th)] += np.sin(2 * np.pi * 52 * th) * np.exp(-th * 14) * g * 0.55
        gl = 1500 + 400 * np.sin(2 * np.pi * 0.11 * t)
        out += np.sin(2 * np.pi * np.cumsum(gl) / SR) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t))
        out += _lp(r.normal(0, 1, n), 400) * 0.03
    elif mood == 'wonder':
        out += pad([65.4, 98, 164.8], 0.05)
        notes = [261.6, 329.6, 392, 440, 392, 329.6, 293.7, 392]
        for k, b in enumerate(np.arange(0, dur, 0.5)):
            i = int(b * SR); th = _t(0.9)[:max(0, min(int(0.9 * SR), n - i))]
            fq = notes[k % len(notes)]
            out[i:i + len(th)] += (np.sin(2 * np.pi * fq * th) + 0.3 * np.sin(2 * np.pi * 2 * fq * th)) * np.exp(-th * 4) * 0.07
    elif mood == 'fun':
        beat = 0.5; notes = [261.6, 329.6, 392, 523.3, 392, 329.6, 440, 349.2]
        for k, b in enumerate(np.arange(0, dur, beat / 2)):
            i = int(b * SR); th = _t(0.4)[:max(0, min(int(0.4 * SR), n - i))]
            fq = notes[k % len(notes)]
            out[i:i + len(th)] += (np.sin(2 * np.pi * fq * th) + 0.35 * np.sin(2 * np.pi * 2 * fq * th)) * np.exp(-th * 9) * 0.09
        for k, b in enumerate(np.arange(0, dur, beat)):
            i = int(b * SR); th = _t(0.25)[:max(0, min(int(0.25 * SR), n - i))]
            out[i:i + len(th)] += np.sin(2 * np.pi * (65.4 if k % 4 < 2 else 87.3) * th) * np.exp(-th * 7) * 0.35
    else:  # hype
        bpm = 112; beat = 60 / bpm
        for k, b in enumerate(np.arange(0, dur, beat)):
            i = int(b * SR); th = _t(0.3)[:max(0, min(int(0.3 * SR), n - i))]
            out[i:i + len(th)] += np.sin(2 * np.pi * np.cumsum(120 * np.exp(-th * 22) + 45) / SR) * np.exp(-th * 8) * 0.5
            if k % 2 == 1:
                hh = _hp(r.normal(0, 1, len(th)), 6000) * np.exp(-th * 40) * 0.12; out[i:i + len(th)] += hh
        bass = [55, 55, 65.4, 49]
        for k, b in enumerate(np.arange(0, dur, beat * 2)):
            i = int(b * SR); th = _t(beat * 2)[:max(0, min(int(beat * 2 * SR), n - i))]
            out[i:i + len(th)] += np.sign(np.sin(2 * np.pi * bass[k % 4] * th)) * 0.07 * np.exp(-th * 2)
        out += pad([220, 277.2, 329.6], 0.012)
    # echo
    d = int(0.32 * SR); e = out.copy(); e[d:] += out[:-d] * 0.35; out = e
    return _lp(out, 7000)


# ------------------------- TTS + subtitles -------------------------
_kok = None
def tts(sentences, voice='am_michael', speed=0.98, pause=0.22):
    global _kok
    from kokoro_onnx import Kokoro
    if _kok is None: _kok = Kokoro('kokoro.onnx', 'voices.bin')
    segs = []
    for s in sentences:
        a, _ = _kok.create(s, voice=voice, speed=speed, lang='en-us')
        segs.append(np.concatenate([a, np.zeros(int(pause * SR))]).astype(np.float32))
    return segs


def ass_file(path, sentences, starts, durs, pause=0.22):
    def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {OW}", f"PlayResY: {OH}", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
         "Style: Default,DejaVu Sans,84,&H00FFFFFF,&H0040D0FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,8,3,2,60,60,400,1",
         "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    for s, t0, d in zip(sentences, starts, durs):
        ws = s.split(); tot = sum(len(w) + 1 for w in ws); sp = d - pause
        txt = ''.join(f"{{\\k{max(1, int(100 * sp * (len(w) + 1) / tot))}}}{w} " for w in ws).strip()
        pop = "{\\fscx135\\fscy135\\t(0,140,\\fscx100\\fscy100)}"
        L.append(f"Dialogue: 0,{ts(t0)},{ts(t0 + d)},Default,,0,0,0,,{pop}{txt}")
    open(path, 'w').write('\n'.join(L))


def build(lines, out_path, mood='dark', voice='am_michael', speed=0.98, lead=0.5, tail=1.2, fx=None, music_gain=0.30, segs=None, whoosh=True, fps=None):
    """lines: list of dict(text=..., scene=fn, sfx=[(kind, offset_s, dur_s)] optional).
    fx: optional global events list [(kind, time_s, dur_s)]. Writes mp4 to out_path. Returns duration."""
    sents = [l['text'] for l in lines]
    segs = segs or tts(sents, voice, speed)
    fps = fps or FPS
    durs = [len(s) / SR for s in segs]
    starts = []; t = lead
    for d in durs: starts.append(t); t += d
    total = t + tail
    n = int(total * SR)
    voice_t = np.zeros(n, np.float32)
    for s0, sg in zip(starts, segs):
        i = int(s0 * SR); voice_t[i:i + len(sg)] += sg
    mus = music(total, mood)
    env = np.convolve(np.abs(voice_t), np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same')
    duck = 1 - 0.7 * np.clip(env / 0.12, 0, 1)
    sf_ = np.zeros(n)
    def add(x, at):
        i = int(at * SR)
        if i < n: sf_[i:i + len(x)] += x[:max(0, n - i)][:len(x)]
    for s0, ln in zip(starts, lines):
        if whoosh: add(sfx('whoosh', 0.45), max(0, s0 - 0.12))
        for k, off, d in ln.get('sfx', []): add(sfx(k, d), s0 + off)
    for k, at, d in (fx or []): add(sfx(k, d), at)
    mix = voice_t * 1.0 + mus * music_gain * duck + sf_ * 0.8
    mix = np.tanh(mix * 0.9) / np.tanh(0.9)
    wavp = out_path + '.wav'; sf.write(wavp, mix.astype(np.float32), SR)
    assp = out_path + '.ass'; ass_file(assp, sents, starts, durs)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(fps), '-i', '-',
           '-i', wavp, '-vf', f'ass={assp}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '27', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5', '-t', f'{total:.2f}', out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    bounds = [0.0] + starts[1:] + [total + 1]
    nf = int(total * fps)
    for f in range(nf):
        T = f / fps
        idx = max(i for i in range(len(lines)) if bounds[i] <= T)
        u = T - bounds[idx]; d = bounds[idx + 1] - bounds[idx]
        fr = Frame()
        lines[idx]['scene'](fr, u, d, T)
        p.stdin.write(finish(fr, u).tobytes())
    p.stdin.close(); p.wait()
    return total
