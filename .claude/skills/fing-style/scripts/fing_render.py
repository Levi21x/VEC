#!/usr/bin/env python3
"""fing_render.py: render a host-led horror documentary in the FING style from an edit plan (edit.json).

    $MEDIA_PY $FING/scripts/fing_render.py <edit.json> [--out OUT.mp4] [--only spine|picture|text|audio] [--keep]
    $MEDIA_PY $FING/scripts/fing_render.py <edit.json> --still 12.5          # one graded frame of the finished look (fast check)

Everything is placed by TIME. Times are OUTPUT seconds (`at`), HOST seconds (`at_src`: seconds of the host plate, i.e.
the word timestamps of the cut), or a PHRASE (`at_word`: "the phrase" [+ "after_src": s] -> start of its first word).
See references/edit-json.md for the full schema and templates/edit.example.json for a working plan.

Pipeline (work dir = <edit dir>/build/fing/):
  1 spine     every spine item -> one normalized clip (WxH, fps, 48 kHz stereo) -> spine.mov (picture + narration)
              host (framed wide/tight, graded, optional room relight with a person matte, B&W ranges), black holds,
              title cards (narration paused), real-footage clips with their own audio, end tag
  2 picture   full-frame picture overlays cut over the spine (narration continues underneath): broll (still/video/
              vertical/card/pillar + look fx + credit), split screen, sting, counter, typewriter -> picture.mov
  3 text      graphic overlays in passes of <= 40: date stamps, red keywords, quotes, slams, name tags, subtitles,
              tags, flashes (each a full-frame RGBA PNG with its own dim / tint)
  4 audio     narration (compressed) + dark music bed (constant, light duck) + SFX -> loudnorm -14 LUFS / -1 dBTP
  5 mux       H.264 CRF 17 + AAC 320k -> OUT.mp4, plus OUT.timeline.json (every item's output time, for the log/QA)
"""
import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS = os.path.join(SKILL, "assets", "fonts")
GE = os.environ.get("GHOST_EDITOR", os.path.join(SKILL, "..", "ghost-editor"))
SFX_LIB = os.path.join(GE, "library", "sfx")

# ---------------------------------------------------------------- house style (references/style-bible.md)
RED = (222, 0, 0)          # title red #de0000
RED_ECHO = (139, 0, 0)     # #8b0000
KEY_RED = (216, 0, 0)      # keyword red #d80000
SUB_RED = (190, 1, 12)     # ominous subtitle #be010c
TAG_RED = (165, 0, 18)     # "real footage" box #a50012
GREEN = (96, 248, 0)       # money / numbers #60f800
WHITE = (248, 248, 248)
F_TITLE = "Oswald-Bold.ttf"          # squashed to ultra-condensed
F_STAMP = "Inter-Light.ttf"
F_BOLD = "Inter-ExtraBold.ttf"
F_MONO = "JetBrainsMono-Bold.ttf"
DEFAULT_SFX = {"sting": ("cinematic-deep-boom.wav", 0), "title": ("cinematic-cine-hit.wav", -3),
               "slam": ("impact-1.wav", -6), "flash": ("tech-camera-flash.wav", -12),
               "jumpscare": ("cc0-dark-sting.wav", 0), "riser": ("cinematic-rumble-riser.wav", -6)}


def sh(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write("\nFAILED: " + " ".join(str(c) for c in cmd)[:3000] + "\n" + r.stderr[-3000:] + "\n")
        raise SystemExit(1)
    return r


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", path])
    d = json.loads(r.stdout)
    v = [s for s in d["streams"] if s["codec_type"] == "video"]
    a = [s for s in d["streams"] if s["codec_type"] == "audio"]
    return {"dur": float(d["format"].get("duration", 0) or 0), "w": v[0]["width"] if v else None,
            "h": v[0]["height"] if v else None, "audio": bool(a)}


def is_image(p):
    return p.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp"))


class Ctx:
    pass


C = Ctx()


def font(name, px):
    return ImageFont.truetype(os.path.join(FONTS, name), max(6, int(px)))


def nframes(d):
    return max(1, int(round(d * C.fps)))


ENC_V = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-video_track_timescale", "12288"]
ENC_A = ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]


# ---------------------------------------------------------------- text drawing (PIL, full-frame RGBA layers)
def text_layer(lines, fname, px, color, center=(0.5, 0.5), squash=1.0, glow=0.0, shadow=False, outline=0,
               fringe=False, echo=False, track=0, align="center"):
    """One full-frame RGBA layer with centred text. lines: str or list of (str, color|None)."""
    W, H = C.W, C.H
    if isinstance(lines, str):
        lines = [(lines, None)]
    f = font(fname, px)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.08)
    widths = []
    for s, _ in lines:
        w = sum(f.getlength(ch) + track for ch in s) - track if track else f.getlength(s)
        widths.append(w)
    bw = int(max(widths) + px)
    bh = int(lh * len(lines) + px * 0.5)
    tl = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(tl)
    for i, (s, col) in enumerate(lines):
        col = col or color
        x0 = (bw - widths[i]) / 2 if align == "center" else px * 0.25
        y0 = px * 0.25 + i * lh
        if track:
            x = x0
            for ch in s:
                d.text((x, y0), ch, font=f, fill=col + (255,), stroke_width=outline, stroke_fill=(0, 0, 0, 255))
                x += f.getlength(ch) + track
        else:
            d.text((x0, y0), s, font=f, fill=col + (255,), stroke_width=outline, stroke_fill=(0, 0, 0, 255))
    if squash != 1.0:
        tl = tl.resize((max(1, int(bw * squash)), bh), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = int(center[0] * W - tl.width / 2), int(center[1] * H - tl.height / 2)
    if echo:  # the FING title smear: darker copies above and below
        a = tl.split()[3]
        dy = int(px * 0.16)
        for k, op in ((-2, 0.28), (-1, 0.55), (1, 0.55), (2, 0.28)):
            ek = Image.merge("RGBA", tuple(Image.new("L", tl.size, c) for c in RED_ECHO) + (a.point(lambda v, op=op: int(v * op)),))
            out.alpha_composite(ek, (cx, cy + k * dy))
    if glow:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        g.alpha_composite(tl, (cx, cy))
        g = g.filter(ImageFilter.GaussianBlur(px * glow))
        out.alpha_composite(g)
        out.alpha_composite(g)
    if shadow:
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        r, gch, b, a = tl.split()
        sl = Image.merge("RGBA", (Image.new("L", tl.size, 0),) * 3 + (a.point(lambda v: int(v * 0.8)),))
        s.alpha_composite(sl, (cx + int(px * 0.05), cy + int(px * 0.07)))
        out.alpha_composite(s.filter(ImageFilter.GaussianBlur(px * 0.06)))
    if fringe:
        r, g2, b, a = tl.split()
        for col, dx in (((255, 30, 30), -max(1, int(px // 28))), ((30, 120, 255), max(1, int(px // 28)))):
            fl = Image.merge("RGBA", tuple(Image.new("L", tl.size, c) for c in col) + (a.point(lambda v: int(v * 0.45)),))
            out.alpha_composite(fl, (cx + dx, cy))
    out.alpha_composite(tl, (cx, cy))
    return out


def save_layer(img, tag, bg=None):
    """bg: (r,g,b,a) full-frame wash under the text (dim / tint)."""
    if bg is not None:
        base = Image.new("RGBA", (C.W, C.H), bg)
        base.alpha_composite(img)
        img = base
    p = os.path.join(C.gfx, f"{tag}.png")
    img.save(p)
    return p


# ---------------------------------------------------------------- time resolution
def norm_word(s):
    return re.sub(r"[^\w']+", "", s.lower())


def load_words(path):
    d = json.load(open(path))
    if isinstance(d, dict):
        ws = d.get("words") or [w for s in d.get("segments", []) for w in s.get("words", [])]
    else:
        ws = d
    return [(norm_word(w.get("word", w.get("text", ""))), float(w["start"]), float(w["end"])) for w in ws]


def find_phrase(phrase, after=0.0):
    toks = [norm_word(t) for t in phrase.split() if norm_word(t)]
    W = C.words
    for i in range(len(W)):
        if W[i][1] < after - 1e-6:
            continue
        if all(i + k < len(W) and W[i + k][0] == toks[k] for k in range(len(toks))):
            return W[i][1], W[i + len(toks) - 1][2]
    raise SystemExit(f"at_word: phrase not found in words: {phrase!r} (after {after})")


def src_to_out(ts):
    for it in C.spine:
        if it["t"] == "host" and it["in"] - 1e-6 <= ts <= it["out"] + 1e-6:
            return it["_o0"] + (ts - it["in"])
    best = min((it for it in C.spine if it["t"] == "host"), key=lambda it: min(abs(ts - it["in"]), abs(ts - it["out"])))
    return best["_o0"] + (best["out"] - best["in"]) if ts > best["out"] else best["_o0"]


def resolve_at(o):
    if "at" in o:
        return float(o["at"])
    if "at_src" in o:
        return src_to_out(float(o["at_src"]))
    if "at_word" in o:
        s, _ = find_phrase(o["at_word"], float(o.get("after_src", 0)))
        return src_to_out(s + float(o.get("offset", 0)))
    raise SystemExit(f"overlay without at / at_src / at_word: {o}")


def resolve_dur(o, at):
    if "dur" in o:
        return float(o["dur"])
    if "until_word" in o:
        _, e = find_phrase(o["until_word"], float(o.get("after_src", 0)))
        return max(0.3, src_to_out(e) - at + float(o.get("tail", 0.15)))
    if "until_src" in o:
        return max(0.3, src_to_out(float(o["until_src"])) - at)
    return 3.0


# ---------------------------------------------------------------- host framing + look
def host_filter(size, bw_ranges, room):
    """Filter chain for the host from [hv] (and [hm] matte) to [out]. Frame = cover W x H, zoom at the face origin."""
    H0, W0 = C.host_h, C.host_w
    zoom = C.tight if size == "tight" else 1.0
    s = max(C.W / W0, C.H / H0) * zoom
    sw, sh_ = int(math.ceil(W0 * s / 2) * 2), int(math.ceil(H0 * s / 2) * 2)
    ox, oy = C.origin
    x = int(min(max(ox * sw - C.W / 2, 0), sw - C.W))
    y = int(min(max(oy * sh_ - C.H * C.eye, 0), sh_ - C.H))
    grade = ("eq=contrast=1.10:saturation=0.92:gamma=0.95,"
             "colorbalance=rs=0.03:bs=-0.03:rh=0.03:bh=-0.03,"
             "curves=master='0/0 0.10/0.035 0.55/0.50 1/0.96'")
    parts = []
    if room == "relight" and C.matte:
        g = C.glow_png
        parts.append("[hv]hue=s=0,colorchannelmixer=rr=0.42:gg=0.07:bb=0.10,eq=gamma=0.85,format=gbrp[bgd];"
                     "[bgd][gl]blend=all_mode=screen:shortest=1,format=yuv420p[bg];[hm]format=yuva420p[ma];"
                     "[bg][ma]overlay=format=auto:shortest=1[comp];[comp]")
    else:
        parts.append("[hv]")
    chain = f"scale={sw}:{sh_}:flags=lanczos,crop={C.W}:{C.H}:{x}:{y}"
    if C.grade:   # colour work only when the user asked for it (CLAUDE.md: no grading by default)
        chain += "," + grade
        chain += ",vignette=angle=PI/3.3" if room == "darken" or (room == "relight" and not C.matte) else ",vignette=angle=PI/5"
    for a, b in bw_ranges:
        chain += (f",hue=s=0:enable='between(t,{a:.3f},{b:.3f})'"
                  f",eq=contrast=1.18:enable='between(t,{a:.3f},{b:.3f})'")
    parts.append(chain + ",setsar=1,format=yuv420p[out]")
    return "".join(parts)


COLOUR_FX = {"rgb", "rgb_heavy", "vignette", "vhs", "bw", "redtint", "magenta", "solarize", "dark", "teal", "amber"}


def look_chain(fx, push, n):
    """B-roll look: rgb split, vignette, grain, vhs, bw, redtint, pixelate, solarize, glow. push: zoom 1 -> 1+push."""
    c = []
    if push:   # one output frame per input frame (stills arrive as a looped stream)
        c.append(f"zoompan=z='1+{push}*in/{max(1, n - 1)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={C.W}x{C.H}:fps={C.fps}")
    for f in fx:
        if f == "none" or (not C.grade and f in COLOUR_FX):
            continue
        if f == "rgb":
            k = max(2, round(C.W / 400))
            c.append(f"rgbashift=rh=-{k}:bh={k}:gv={k // 2}")
        elif f == "rgb_heavy":
            k = max(4, round(C.W / 120))
            c.append(f"rgbashift=rh=-{k}:bh={k}:rv={k // 2}")
        elif f == "vignette":
            c.append("vignette=angle=PI/3.6")
        elif f == "grain":
            c.append("noise=alls=9:allf=t+u")
        elif f == "vhs":
            c.append("noise=alls=14:allf=t,eq=saturation=1.15:contrast=1.05")
        elif f == "bw":
            c.append("hue=s=0,eq=contrast=1.15")
        elif f == "redtint":
            c.append("hue=s=0,colorchannelmixer=rr=1.0:gg=0.18:bb=0.22,eq=contrast=1.2")
        elif f == "magenta":
            c.append("hue=s=0,colorchannelmixer=rr=0.95:gg=0.15:bb=0.75,eq=contrast=1.2")
        elif f == "pixelate":
            c.append(f"scale={C.W // 40}:{C.H // 40}:flags=area,scale={C.W}:{C.H}:flags=neighbor")
        elif f == "solarize":
            c.append("lutrgb=r='if(gt(val,128),255-val,val)*1.6':g='if(gt(val,128),255-val,val)*1.2':b='if(gt(val,128),255-val,val)*1.9'")
        elif f == "dark":
            c.append("eq=brightness=-0.08:gamma=0.85")
        elif f == "teal":
            c.append("colorbalance=rs=-0.06:bs=0.06:rh=0.05:bh=-0.04")
        elif f == "amber":
            c.append("colorbalance=rs=0.05:bs=-0.06:rm=0.04:bm=-0.04")
    return ",".join(c)


# ---------------------------------------------------------------- spine
def render_host(it, path):
    d = it["out"] - it["in"]
    n = nframes(d)
    bw = [(max(0, a - it["in"]), min(d, b - it["in"])) for a, b in C.bw_src if b > it["in"] and a < it["out"]]
    if it.get("bw"):
        bw = [(0, d)]
    inputs = ["-ss", f"{it['in']:.4f}", "-t", f"{d + 0.5:.4f}", "-i", C.host_video,
              "-ss", f"{it['in']:.4f}", "-t", f"{d + 0.5:.4f}", "-i", C.host_audio]
    fc = "[0:v]setpts=PTS-STARTPTS[hv];"
    if C.room == "relight" and C.matte:
        inputs += ["-ss", f"{it['in']:.4f}", "-t", f"{d + 0.5:.4f}", "-c:v", "libvpx-vp9", "-i", C.matte,
                   "-loop", "1", "-framerate", str(C.fps), "-i", C.glow_png]
        fc += f"[2:v]setpts=PTS-STARTPTS[hm];[3:v]scale={C.host_w}:{C.host_h},format=gbrp[gl];"
    fc += host_filter(it.get("size", "wide"), bw, C.room)
    fc += f";[1:a]asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,apad,atrim=0:{n / C.fps:.5f}[a]"
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-map", "[a]",
        "-frames:v", str(n), "-r", str(C.fps), *ENC_V, *ENC_A, "-t", f"{n / C.fps:.5f}", path])
    return n


def render_color(path, n, color="black", audio_src=None):
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={color}:s={C.W}x{C.H}:r={C.fps}",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-frames:v", str(n), *ENC_V, *ENC_A,
        "-t", f"{n / C.fps:.5f}", path])


def host_still(ts, size="wide", bw=False):
    """One graded host frame at host second ts, as a PNG (title backgrounds, split screens)."""
    p = os.path.join(C.gfx, f"hoststill_{ts:.2f}_{size}_{int(bw)}_{C.room}{int(bool(C.matte))}.png")
    if os.path.exists(p):
        return p
    fc = "[0:v]setpts=PTS-STARTPTS[hv];"
    inputs = ["-ss", f"{ts:.3f}", "-i", C.host_video]
    if C.room == "relight" and C.matte:
        inputs += ["-ss", f"{ts:.3f}", "-c:v", "libvpx-vp9", "-i", C.matte, "-loop", "1", "-framerate", str(C.fps), "-i", C.glow_png]
        fc += f"[1:v]setpts=PTS-STARTPTS[hm];[2:v]format=gbrp,scale={C.host_w}:{C.host_h}[gl];"
    fc += host_filter(size, [(0, 99)] if bw else [], C.room)
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-frames:v", "1", p])
    return p


def render_title(it, path):
    n = nframes(float(it.get("dur", 4.5)))
    if "image" in it.get("bg", {}):
        bg = it["bg"]["image"]
        bgp = os.path.join(C.gfx, f"titlebg_{hashlib.md5(bg.encode()).hexdigest()[:8]}.png")
        im = Image.open(bg).convert("RGB")
        r = max(C.W / im.width, C.H / im.height)
        im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
        im = im.crop(((im.width - C.W) // 2, (im.height - C.H) // 2, (im.width - C.W) // 2 + C.W, (im.height - C.H) // 2 + C.H))
        im.save(bgp)
    else:
        ts = float(it.get("bg", {}).get("host_at", C.spine_first_host_in))
        bgp = host_still(ts, "wide")
    px = C.H * float(it.get("size", 0.16))
    lay = text_layer(it["text"].upper(), F_TITLE, px, RED, squash=0.78, glow=0.10, echo=True)
    tp = save_layer(lay, f"title_{it['_i']}")
    dark = float(it.get("bg_dim", 0.62))
    fc = (f"[0:v]scale={C.W}:{C.H},setsar=1,format=yuv420p,zoompan=z='1+0.03*in/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={C.W}x{C.H}:fps={C.fps},"
          f"{'rgbashift=rh=-3:bh=3' if C.grade else 'null'}[b0];"
          f"color=black:s={C.W}x{C.H}:r={C.fps},format=yuva420p,colorchannelmixer=aa={dark},fade=t=in:st=0:d=0.6:alpha=1[dk];"
          f"[b0][dk]overlay=shortest=1[b1];"
          f"[1:v]format=rgba,fade=t=in:st=0.45:d=0.5:alpha=1[tt];[b1][tt]overlay=shortest=1,format=yuv420p[out]")
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(C.fps), "-i", bgp, "-loop", "1", "-framerate", str(C.fps),
        "-i", tp, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex", fc, "-map", "[out]", "-map", "2:a",
        "-frames:v", str(n), *ENC_V, *ENC_A, "-t", f"{n / C.fps:.5f}", path])
    return n


def fit_chain(fit, iw, ih):
    W, H = C.W, C.H
    if fit == "vertical" or (fit == "auto" and ih > iw):
        return (f"split[f0][b0];[b0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=28,"
                f"eq=brightness=-0.22:saturation=0.8[bb];[f0]scale=-2:{H}[ff];[bb][ff]overlay=(W-w)/2:0")
    if fit == "pillar":  # real footage: full height, ~78 % width, black bars
        return (f"scale={int(W * 0.78) // 2 * 2}:{H}:force_original_aspect_ratio=decrease,"
                f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black")
    if fit == "contain":
        return f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0a0a0a"
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"


def card_frame(src, tilt=-4.0, width=0.62):
    """A screenshot/document as a tilted floating card on black with a soft shadow (PIL), returns PNG path."""
    p = os.path.join(C.gfx, f"card_{hashlib.md5((src + str(tilt) + str(width)).encode()).hexdigest()[:10]}.png")
    if os.path.exists(p):
        return p
    im = Image.open(src).convert("RGBA")
    cw = int(C.W * width)
    ch = int(im.height * cw / im.width)
    if ch > C.H * 0.86:
        ch = int(C.H * 0.86)
        cw = int(im.width * ch / im.height)
    im = im.resize((cw, ch), Image.LANCZOS)
    pad = 60
    lay = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sd = Image.new("RGBA", lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sd).rectangle([pad + 14, pad + 20, pad + cw + 14, pad + ch + 20], fill=(0, 0, 0, 200))
    lay.alpha_composite(sd.filter(ImageFilter.GaussianBlur(18)))
    lay.alpha_composite(im, (pad, pad))
    lay = lay.rotate(tilt, resample=Image.BICUBIC, expand=True)
    bg = Image.new("RGBA", (C.W, C.H), (6, 6, 6, 255))
    bg.alpha_composite(lay, ((C.W - lay.width) // 2, (C.H - lay.height) // 2))
    bg.convert("RGB").save(p)
    return p


def credit_layer(text, key):
    f = font(F_STAMP, C.H * 0.019)
    img = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x, y = int(C.W * 0.018), int(C.H * 0.945)
    d.text((x + 2, y + 2), text, font=f, fill=(0, 0, 0, 200))
    d.text((x, y), text, font=f, fill=(230, 230, 230, 215))
    return save_layer(img, f"credit_{key}")


def tag_layer(text, key):
    f = font(F_BOLD, C.H * 0.026)
    img = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = f.getlength(text)
    x, y = int(C.W * 0.035), int(C.H * 0.06)
    pad = C.H * 0.012
    d.rectangle([x - pad, y - pad * 0.6, x + w + pad, y + C.H * 0.026 * 1.25 + pad * 0.2], fill=TAG_RED + (235,))
    d.text((x, y), text, font=f, fill=WHITE + (255,))
    return save_layer(img, f"tag_{key}")


def sub_layer(text, color, key):
    lay = text_layer(text.lower(), F_MONO, C.H * 0.036, SUB_RED if color == "red" else WHITE, center=(0.5, 0.92),
                     outline=max(2, int(C.H * 0.003)))
    return save_layer(lay, f"sub_{key}")


def rec_layer(key):
    img = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    m, L, t = int(C.H * 0.06), int(C.H * 0.07), max(3, int(C.H * 0.004))
    for (x, y, dx, dy) in [(m, m, 1, 1), (C.W - m, m, -1, 1), (m, C.H - m, 1, -1), (C.W - m, C.H - m, -1, -1)]:
        d.line([(x, y), (x + dx * L, y)], fill=(255, 255, 255, 230), width=t)
        d.line([(x, y), (x, y + dy * L)], fill=(255, 255, 255, 230), width=t)
    f = font(F_MONO, C.H * 0.034)
    r = C.H * 0.014
    cx, cy = m + L * 0.6, m + L * 0.9
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(230, 20, 20, 255))
    d.text((cx + r * 2, cy - C.H * 0.022), "REC", font=f, fill=(255, 255, 255, 240))
    # battery
    bx, by = C.W - m - L * 1.6, m + L * 0.6
    d.rectangle([bx, by, bx + L * 0.9, by + L * 0.4], outline=(255, 255, 255, 230), width=t)
    d.rectangle([bx + L * 0.9, by + L * 0.12, bx + L * 1.0, by + L * 0.28], fill=(255, 255, 255, 230))
    d.rectangle([bx + t * 2, by + t * 2, bx + L * 0.6, by + L * 0.4 - t * 2], fill=(255, 255, 255, 230))
    return save_layer(img, f"rec_{key}")


def media_piece(o, path, n, with_audio=False, key="x"):
    """Render a media item (image/video) at exact n frames with fit + look + credit/tag/subs/rec. Returns nothing."""
    src = o["src"]
    fx = o.get("fx", ["rgb", "vignette", "grain"] if C.grade else [])
    push = float(o.get("push", 0.06 if is_image(src) or o.get("kind") == "card" else 0.03))
    inputs, fc = [], ""
    if o.get("kind") == "card":
        src = card_frame(src, float(o.get("tilt", -4)), float(o.get("width", 0.62)))
    if is_image(src):
        inputs += ["-loop", "1", "-framerate", str(C.fps), "-t", f"{n / C.fps + 0.2:.4f}", "-i", src]
        im = Image.open(src)
        iw, ih = im.size
        fc += f"[0:v]format=yuv420p,{fit_chain(o.get('fit', 'auto'), iw, ih)},setsar=1"
        lk = look_chain(fx, push, n)
    else:
        info = probe(src)
        iw, ih = info["w"], info["h"]
        rate = float(o.get("speed", 1.0))
        inputs += ["-ss", f"{float(o.get('in', 0)):.3f}", "-t", f"{n / C.fps * rate + 0.5:.3f}", "-i", src]
        fc += f"[0:v]setpts=(PTS-STARTPTS)/{rate},fps={C.fps},format=yuv420p,{fit_chain(o.get('fit', 'auto'), iw, ih)},setsar=1"
        lk = look_chain(fx, push, n)
    if lk:
        fc += "," + lk
    fc += "[m0]"
    last, k = "m0", 1
    layers = []
    if o.get("rec"):
        layers.append(rec_layer(key))
    if o.get("tag"):
        layers.append(tag_layer(o["tag"], key))
    if o.get("credit"):
        layers.append(credit_layer(o["credit"], key))
    for p in layers:
        inputs += ["-loop", "1", "-framerate", str(C.fps), "-i", p]
        fc += f";[{k}:v]format=rgba[l{k}];[{last}][l{k}]overlay=shortest=0:eof_action=repeat[m{k}]"
        last, k = f"m{k}", k + 1
    if o.get("rec"):
        fc += (f";[{last}]drawtext=fontfile='{os.path.join(FONTS, F_MONO)}':text='%{{pts\\:hms}}':x=w-tw-{int(C.H * 0.09)}:"
               f"y=h-{int(C.H * 0.12)}:fontsize={int(C.H * 0.032)}:fontcolor=white@0.9[m{k}]")
        last, k = f"m{k}", k + 1
    for j, s in enumerate(o.get("subs", [])):
        p = sub_layer(s[2], s[3] if len(s) > 3 else "white", f"{key}_{j}")
        inputs += ["-loop", "1", "-framerate", str(C.fps), "-i", p]
        fc += (f";[{k}:v]format=rgba[l{k}];[{last}][l{k}]overlay=enable='between(t,{s[0]},{s[1]})':eof_action=repeat[m{k}]")
        last, k = f"m{k}", k + 1
    fc += f";[{last}]format=yuv420p[out]"
    maps = ["-map", "[out]"]
    if with_audio:
        if not is_image(o["src"]) and probe(o["src"])["audio"]:
            g = float(o.get("gain_db", 0))
            fc += (f";[0:a]asetpts=PTS-STARTPTS,atempo={float(o.get('speed', 1.0))},aformat=sample_rates=48000:channel_layouts=stereo,"
                   f"loudnorm=I={-17 + g}:TP=-2,aresample=48000,apad,atrim=0:{n / C.fps:.5f}[a]")
            maps += ["-map", "[a]"]
        else:
            inputs += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
            maps += ["-map", f"{k}:a"]
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, *maps, "-frames:v", str(n), "-r", str(C.fps),
        *ENC_V, *(ENC_A if with_audio else ["-an"]), *(["-t", f"{n / C.fps:.5f}"] if with_audio else []), path])


def render_end(it, path):
    n = nframes(float(it.get("dur", 6)))
    lay = text_layer(it.get("text", C.brand.get("end_tag", "a true story.")), F_BOLD, C.H * float(it.get("size", 0.035)), RED, glow=0.25)
    p = save_layer(lay, "endtag")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={C.W}x{C.H}:r={C.fps}", "-loop", "1",
        "-framerate", str(C.fps), "-i", p, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
        "[1:v]format=rgba,fade=t=in:st=0.6:d=0.8:alpha=1[t];[0:v][t]overlay=shortest=1,format=yuv420p[out]",
        "-map", "[out]", "-map", "2:a", "-frames:v", str(n), *ENC_V, *ENC_A, "-t", f"{n / C.fps:.5f}", path])
    return n


def build_spine():
    pieces = []
    for i, it in enumerate(C.spine):
        it["_i"] = i
        p = os.path.join(C.work, "spine", f"s{i:03d}_{it['t']}.mov")
        t = it["t"]
        if t == "host":
            n = render_host(it, p)
        elif t == "black":
            n = nframes(float(it.get("dur", 1.0)))
            render_color(p, n)
        elif t == "title":
            n = render_title(it, p)
        elif t == "clip":
            n = nframes(float(it["dur"]))
            o = dict(it)
            o.setdefault("fit", "pillar")
            o.setdefault("fx", ["rgb", "vignette"] if C.grade else [])
            o.setdefault("push", 0.0)
            media_piece(o, p, n, with_audio=(it.get("audio", "own") == "own"), key=f"s{i}")
        elif t == "end":
            n = render_end(it, p)
        else:
            raise SystemExit(f"unknown spine item type {t}")
        pieces.append(p)
        print(f"  spine {i:3d} {t:6s} {it['_o0']:8.2f}s  {n / C.fps:6.2f}s", flush=True)
    lst = os.path.join(C.work, "spine.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in pieces))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", C.spine_mov])


# ---------------------------------------------------------------- picture overlays
def render_sting(o, path, n):
    W, H = C.W, C.H
    words = C.brand.get("sting", ["MY", "CHANNEL"])
    logo = text_layer([(w, None) for w in words], F_TITLE, H * 0.15, WHITE, squash=0.62)
    lp = save_layer(logo, "sting_logo")
    rng = np.random.default_rng(7)
    burst = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(burst)
    for _ in range(260):  # red ink / particle burst
        a = rng.uniform(0, 2 * math.pi)
        r = abs(rng.normal(0, H * 0.28))
        x, y = W / 2 + math.cos(a) * r * 1.5, H / 2 + math.sin(a) * r * 0.8
        s = rng.uniform(1, H * 0.035) * (1.2 - min(1, r / (H * 0.6)))
        d.ellipse([x - s, y - s * 0.5, x + s, y + s * 0.5], fill=(rng.integers(150, 230), 0, 0, int(rng.uniform(80, 230))))
    burst = burst.filter(ImageFilter.GaussianBlur(H * 0.006))
    bp = save_layer(burst, "sting_burst")
    D = n / C.fps
    fc = (f"color=black:s={W}x{H}:r={C.fps}[bk];"
          f"[1:v]format=yuva420p,zoompan=z='0.85+0.35*in/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={C.fps},"
          f"fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={D - 0.7:.3f}:d=0.7:alpha=1[bu];[bk][bu]overlay=0:0:shortest=0[b1];"
          f"[0:v]format=rgba,fade=t=in:st=0.15:d=0.3:alpha=1,fade=t=out:st={D - 0.45:.3f}:d=0.45:alpha=1[lg];"
          f"[b1][lg]overlay=0:0,rgbashift=rh=14:bh=-14:enable='between(t,0.30,0.38)+between(t,{D * 0.6:.2f},{D * 0.6 + 0.05:.2f})',"
          f"format=yuv420p[out]")
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(C.fps), "-i", lp, "-loop", "1", "-framerate", str(C.fps),
        "-i", bp, "-filter_complex", fc, "-map", "[out]", "-frames:v", str(n), *ENC_V, "-an", path])


def render_split(o, path, n, at):
    """Host left (from the spine at this time), media right, 4 px white divider."""
    W, H = C.W, C.H
    hw = int(W * float(o.get("host_share", 0.5)) // 2 * 2)
    mw = W - hw
    mp = os.path.join(C.work, "picture", f"splitmedia_{o['_k']}.mov")
    keep = (C.W, C.H)
    C.W = mw // 2 * 2
    media_piece({**o, "credit": None, "tag": None}, mp, n, key=f"sp{o['_k']}")
    C.W = keep[0]
    fx = C.origin[0]
    hx = int(min(max(fx * W - hw / 2, 0), W - hw))
    inputs = ["-ss", f"{at:.4f}", "-i", C.spine_mov, "-i", mp]
    fc = (f"[0:v]setpts=PTS-STARTPTS,crop={hw}:{H}:{hx}:0[h];[1:v]setpts=PTS-STARTPTS,scale={mw}:{H}[m];"
          f"[h][m]hstack=inputs=2,drawbox=x={hw - 2}:y=0:w=4:h={H}:color=white@0.95:t=fill")
    if o.get("credit"):
        inputs += ["-loop", "1", "-framerate", str(C.fps), "-i", credit_layer(o["credit"], f"sp{o['_k']}")]
        fc += "[s0];[2:v]format=rgba[c];[s0][c]overlay=eof_action=repeat"
    fc += ",format=yuv420p[out]"
    sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", "-frames:v", str(n), *ENC_V, "-an", path])


def render_counter(o, path, n):
    W, H = C.W, C.H
    a, b = int(o["from"]), int(o["to"])
    f = font(F_BOLD, H * float(o.get("size", 0.16)))
    bg = Image.new("RGB", (W, H), (0, 0, 0))
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.sqrt(((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
    g = np.clip(70 * (1 - rr), 0, 70).astype(np.uint8)
    bg = Image.fromarray(np.stack([g, g, g], -1))
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(C.fps), "-i", "-", "-frames:v", str(n), *ENC_V, "-an", path], stdin=subprocess.PIPE)
    for i in range(n):
        k = min(1.0, i / max(1, n * 0.75))
        k = 1 - (1 - k) ** 3
        v = a + (b - a) * k
        s = f"{int(v):,}"
        im = bg.copy()
        d = ImageDraw.Draw(im)
        tw = f.getlength(s)
        frac = v - int(v)
        d.text(((W - tw) / 2, H * 0.5 - f.size * 0.62), s, font=f, fill=(225, 225, 225))
        if 0.05 < frac < 0.95 and i < n * 0.75:  # last digit rolling
            d.rectangle([(W + tw) / 2 - f.size * 0.6, H * 0.5 - f.size * 0.62, (W + tw) / 2 + 4, H * 0.5 + f.size * 0.7], fill=tuple(bg.getpixel((W // 2, H // 2))))
            ld = str((int(v) + 1) % 10)
            d.text(((W + tw) / 2 - f.getlength(s[-1]), H * 0.5 - f.size * 0.62 - frac * f.size), s[-1], font=f, fill=(225, 225, 225))
            d.text(((W + tw) / 2 - f.getlength(ld), H * 0.5 - f.size * 0.62 + (1 - frac) * f.size), ld, font=f, fill=(225, 225, 225))
        proc.stdin.write(np.asarray(im, np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()


def render_typewriter(o, path, n):
    W, H = C.W, C.H
    s = o["text"]
    f = font(F_TITLE, H * float(o.get("size", 0.11)))
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                             "-r", str(C.fps), "-i", "-", "-frames:v", str(n), "-vf", "rgbashift=rh=-3:bh=3", *ENC_V, "-an", path],
                            stdin=subprocess.PIPE)
    per = max(1, int(C.fps * 0.07))
    for i in range(n):
        k = min(len(s), i // per)
        cur = "|" if (i // int(C.fps * 0.35)) % 2 == 0 else " "
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        lay = text_layer(s[:k] + cur, F_TITLE, H * float(o.get("size", 0.11)), WHITE, squash=0.8)
        im.alpha_composite(lay)
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    proc.wait()


def build_picture():
    T = C.total_frames
    ovs = sorted([o for o in C.overlays if o["t"] in ("broll", "split", "sting", "counter", "typewriter", "jumpscare")],
                 key=lambda o: o["_a"])
    pieces, cur = [], 0
    for k, o in enumerate(ovs):
        o["_k"] = k
        f0 = int(round(o["_a"] * C.fps))
        f1 = min(T, f0 + nframes(o["_d"]))
        if f0 < cur:
            print(f"  WARN overlay {o['t']} at {o['_a']:.2f}s overlaps the previous one; trimmed", flush=True)
            f0 = cur
        if f1 <= f0:
            continue
        if f0 > cur:
            pieces.append(("spine", cur, f0))
        pieces.append((o, f0, f1))
        cur = f1
    if cur < T:
        pieces.append(("spine", cur, T))
    paths = []
    for j, (o, f0, f1) in enumerate(pieces):
        n = f1 - f0
        p = os.path.join(C.work, "picture", f"p{j:04d}.mov")
        if o == "spine":
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{f0 / C.fps:.5f}", "-i", C.spine_mov, "-frames:v", str(n), *ENC_V, "-an", p])
        else:
            t = o["t"]
            if t == "broll" or t == "jumpscare":
                if t == "jumpscare":
                    o.setdefault("fx", ["bw", "rgb_heavy", "grain", "vignette"])
                media_piece(o, p, n, key=f"o{o['_k']}")
            elif t == "split":
                render_split(o, p, n, f0 / C.fps)
            elif t == "sting":
                render_sting(o, p, n)
            elif t == "counter":
                render_counter(o, p, n)
            elif t == "typewriter":
                render_typewriter(o, p, n)
            print(f"  pic {t:10s} {f0 / C.fps:8.2f}s  {n / C.fps:5.2f}s  {os.path.basename(str(o.get('src', o.get('text', ''))))}", flush=True)
        paths.append(p)
    lst = os.path.join(C.work, "picture.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", C.picture_mov])


# ---------------------------------------------------------------- text / graphics pass
def text_png(o, key):
    s = o.get("style", "keyword")
    txt = o["text"]
    H = C.H
    if s == "stamp":       # date / place: white light geometric, centred ~38 % height, host dimmed ~70 %
        lay = text_layer(txt, F_STAMP, H * 0.05, WHITE, center=(0.5, 0.38), glow=0.08)
        return save_layer(lay, key, (0, 0, 0, int(255 * o.get("dim", 0.68))))
    if s == "year":
        lay = text_layer(f"year : {txt}", F_STAMP, H * 0.045, WHITE, center=(0.5, 0.42), glow=0.08)
        return save_layer(lay, key, (0, 0, 0, int(255 * o.get("dim", 0.72))))
    if s == "keyword":     # red lowercase bold grotesque with glow over the host dimmed to ~25 %
        col = GREEN if o.get("color") == "green" else (WHITE if o.get("color") == "white" else KEY_RED)
        lay = text_layer(txt.lower() if not o.get("keep_case") else txt, F_BOLD, H * o.get("size", 0.085), col,
                         center=tuple(o.get("pos", (0.5, 0.5))), glow=0.18, fringe=True)
        return save_layer(lay, key, (0, 0, 0, int(255 * o.get("dim", 0.84))))
    if s == "kword":       # Kinetic-doc heavy word (the user's approved base style): optional small line above in Inter,
        # ONE heavy word/phrase in Oswald caps (house white #F4F3EF or the one red #D63A2F), soft shadow, NO dim on the
        # speaker. pos "left" = column beside the face (x 5.5 %, bottom 82 %); "center" = low band over a picture.
        W_ = C.W
        col = (214, 58, 47) if o.get("color") == "red" else (244, 243, 239)
        maxw = W_ * float(o.get("maxw", 0.27 if o.get("pos", "left") == "left" else 0.80))
        big_px = H * float(o.get("size", 0.115))
        fb = font(F_TITLE, big_px)
        words, lines = txt.upper().split(), []
        while fb.getlength(txt.upper()) * 0.9 > maxw and big_px > H * 0.07 and len(words) == 1:
            big_px *= 0.92
            fb = font(F_TITLE, big_px)
        cur = ""
        for w_ in words:   # wrap the heavy phrase to the column
            t2 = (cur + " " + w_).strip()
            if cur and fb.getlength(t2) * 0.9 > maxw:
                lines.append(cur)
                cur = w_
            else:
                cur = t2
        lines.append(cur)
        small = o.get("small", "")
        fs = font(F_STAMP, H * 0.042)
        asc, desc = fb.getmetrics()
        lhb = int((asc + desc) * 0.92)
        sh_h = int(H * 0.06) if small else 0
        blk_w = int(max([fb.getlength(l) * 0.9 for l in lines] + [fs.getlength(small) if small else 0]) + 40)
        blk_h = sh_h + lhb * len(lines) + 30
        tl = Image.new("RGBA", (blk_w, blk_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(tl)
        left = o.get("pos", "left") == "left"
        if small:
            sw = fs.getlength(small)
            d.text((10 if left else (blk_w - sw) / 2, 0), small, font=fs, fill=(244, 243, 239, 255))
        for i, l in enumerate(lines):
            lw = int(fb.getlength(l)) + 20
            li = Image.new("RGBA", (lw, lhb + 20), (0, 0, 0, 0))
            ImageDraw.Draw(li).text((0, -int(big_px * 0.08)), l, font=fb, fill=col + (255,))
            li = li.resize((int(lw * 0.9), li.height), Image.LANCZOS)
            tl.alpha_composite(li, (10 if left else (blk_w - li.width) // 2, sh_h + i * lhb))
        out = Image.new("RGBA", (W_, H), (0, 0, 0, 0))
        x0 = int(W_ * 0.055) if left else (W_ - blk_w) // 2
        y0 = int(H * (0.82 if left else 0.86)) - blk_h
        a = tl.split()[3]
        shd = Image.new("RGBA", (W_, H), (0, 0, 0, 0))
        shd.paste(Image.merge("RGBA", (Image.new("L", tl.size, 0),) * 3 + (a.point(lambda v: int(v * 0.85)),)), (x0 + 3, y0 + 5))
        out.alpha_composite(shd.filter(ImageFilter.GaussianBlur(H * 0.012)))
        out.alpha_composite(tl, (x0, y0))
        return save_layer(out, key, (0, 0, 0, int(255 * o.get("dim", 0))) if o.get("dim") else None)
    if s == "quote":
        q = f"“{txt}”"
        col = KEY_RED if o.get("color") == "red" else WHITE
        lay = text_layer(q, F_BOLD, H * 0.045, col, center=(0.5, 0.5), glow=0.06, shadow=True)
        return save_layer(lay, key, (0, 0, 0, int(255 * o.get("dim", 0.75))))
    if s == "slam":        # the scariest line: title font, red, over a red-tinted frame
        lay = text_layer(txt.upper(), F_TITLE, H * o.get("size", 0.17), RED, squash=0.78, glow=0.12, echo=True)
        return save_layer(lay, key, (60, 0, 4, int(255 * o.get("dim", 0.72))) if C.grade else (0, 0, 0, int(255 * o.get("dim", 0.72))))
    if s == "name":
        pos = tuple(o.get("pos", (0.74, 0.62)))
        lay = text_layer(txt, F_BOLD, H * 0.042, WHITE, center=pos, shadow=True)
        if o.get("sub"):
            lay.alpha_composite(text_layer(o["sub"], F_STAMP, H * 0.026, KEY_RED, center=(pos[0], pos[1] + 0.055), shadow=True))
        return save_layer(lay, key)
    if s == "sub":
        return save_layer(text_layer(txt.lower(), F_MONO, H * 0.036, SUB_RED if o.get("color") == "red" else WHITE,
                                     center=(0.5, 0.92), outline=max(2, int(H * 0.003))), key)
    if s == "warning":
        lay = text_layer(txt.upper(), F_TITLE, H * 0.24, (224, 0, 0), squash=0.85, glow=0.1, fringe=True)
        return save_layer(lay, key, (0, 0, 0, int(255 * o.get("dim", 0.6))))
    raise SystemExit(f"unknown text style {s}")


def build_text(out_mov):
    evs = []
    for k, o in enumerate(C.overlays):
        if o["t"] == "text":
            evs.append((o["_a"], o["_d"], text_png(o, f"txt_{k:03d}"), o.get("fade", 0.15), o.get("style")))
        elif o["t"] == "flash":
            col = {"white": (255, 255, 255), "red": (200, 0, 0), "green": (60, 220, 0)}[o.get("color", "white")]
            p = save_layer(Image.new("RGBA", (C.W, C.H), col + (int(255 * o.get("alpha", 0.9)),)), f"flash_{k:03d}")
            evs.append((o["_a"], o["_d"], p, -1, "flash"))
        elif o["t"] == "dim":
            p = save_layer(Image.new("RGBA", (C.W, C.H), (0, 0, 0, int(255 * o.get("dim", 0.6)))), f"dim_{k:03d}")
            evs.append((o["_a"], o["_d"], p, 0.3, "dim"))
    src = C.picture_mov
    if not evs:
        shutil.copy(src, out_mov)
        return
    evs.sort()
    for pi in range(0, len(evs), 40):
        chunk = evs[pi:pi + 40]
        dst = out_mov if pi + 40 >= len(evs) else os.path.join(C.work, f"text_pass{pi // 40}.mov")
        inputs = ["-i", src]
        fc, last = "", "0:v"
        for j, (a, d, p, fade, st) in enumerate(chunk):
            inputs += ["-loop", "1", "-framerate", str(C.fps), "-t", f"{d:.4f}", "-i", p]
            if fade == -1:   # flash: full then decay
                fx = f"fade=t=out:st=0:d={d:.3f}:alpha=1"
            else:
                fx = f"fade=t=in:st=0:d={fade}:alpha=1,fade=t=out:st={max(0, d - 0.2):.3f}:d=0.2:alpha=1"
            fc += (f"[{j + 1}:v]format=rgba,{fx},setpts=PTS-STARTPTS+{a:.4f}/TB[g{j}];"
                   f"[{last}][g{j}]overlay=eof_action=pass:enable='between(t,{a:.4f},{a + d:.4f})'[v{j}];")
            last = f"v{j}"
        fc += f"[{last}]format=yuv420p[out]"
        sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[out]", *ENC_V, "-an", dst])
        src = dst
        print(f"  text pass {pi // 40 + 1}: {len(chunk)} overlays", flush=True)


# ---------------------------------------------------------------- audio
def read_pcm(p, ch=2):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", str(ch), "-ar", "48000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).copy()


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def build_audio(out_wav):
    SR = 48000
    A = C.edit.get("audio", {})
    comp = os.path.join(C.work, "narration_comp.wav")
    nar_f = ("acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1.6:knee=4" if A.get("voice_comp", True) else "anull")
    sh(["ffmpeg", "-v", "error", "-y", "-i", C.spine_mov, "-vn", "-af", nar_f, "-ar", "48000", "-ac", "2", comp])
    nar = read_pcm(comp)
    N = C.total_frames * SR // C.fps
    nar = np.pad(nar, ((0, max(0, N - len(nar))), (0, 0)))[:N]
    mono = nar.mean(1)
    fr = mono[: len(mono) // 960 * 960].reshape(-1, 960)
    fdb = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-12)
    V = float(np.percentile(fdb[fdb > -45], 90)) if (fdb > -45).any() else -20.0
    mix = nar.copy()
    t = np.arange(N) / SR
    rep = {"voice_p90_dbfs": round(V, 1)}
    # music bed: constant, dark, ~11 dB under the voice (measured FING: -4..-18, median ~-10), light duck, no swells
    for bi, bed in enumerate(A.get("music", [])):
        m = read_pcm(bed["src"])
        body = m[int(min(len(m) - 1, 5 * SR)):int(min(len(m), 35 * SR))]
        ref = db(body) if len(body) else db(m)
        a0 = resolve_at(bed) if any(k in bed for k in ("at", "at_src", "at_word")) else 0.0
        if "to" in bed:
            a1 = float(bed["to"])
        elif "to_word" in bed:
            a1 = src_to_out(find_phrase(bed["to_word"], float(bed.get("after_src", 0)))[1])
        else:
            a1 = N / SR
        a1 = min(a1, N / SR)
        L = int((a1 - a0) * SR)
        reps = int(math.ceil(L / len(m))) + 1
        mm = np.concatenate([m] * reps)[int(float(bed.get("in", 0)) * SR):][:L]
        if len(mm) < L:
            mm = np.pad(mm, ((0, L - len(mm)), (0, 0)))
        g = 10 ** ((V + float(bed.get("level_db", -11)) - ref) / 20)
        fi, fo = float(bed.get("fade_in", 1.5)), float(bed.get("fade_out", 2.0))
        tt = np.arange(L) / SR
        env = np.clip(tt / max(fi, 1e-3), 0, 1) * np.clip((L / SR - tt) / max(fo, 1e-3), 0, 1)
        i0 = int(a0 * SR)
        mix[i0:i0 + L] += (mm * (g * env)[:, None])[: N - i0]
        rep[f"music{bi}"] = {"src": os.path.basename(bed["src"]), "from": round(a0, 2), "to": round(a1, 2), "level_db_rel_voice": bed.get("level_db", -11)}
    # duck the music (everything but narration) under speech, and fully under clip audio / black holds if asked
    music = mix - nar
    duck = float(A.get("duck_db", 3.0))
    h = 240
    ve = 20 * np.log10(np.sqrt(np.convolve(mono ** 2, np.ones(h * 4) / (h * 4), "same")[::h]) + 1e-12)
    on = np.clip((ve - (V - 22)) / 10, 0, 1)
    gg = np.zeros_like(on)
    for i in range(1, len(on)):
        a = 1 - math.exp(-1 / 5) if on[i] > gg[i - 1] else 1 - math.exp(-1 / 70)
        gg[i] = gg[i - 1] + a * (on[i] - gg[i - 1])
    dd = np.interp(np.arange(N), np.arange(len(gg)) * h, gg) * duck
    for it in C.spine:   # real footage with its own audio: music down 8 dB more under it
        if it["t"] == "clip" and it.get("audio", "own") == "own":
            i0, i1 = int(it["_o0"] * SR), int((it["_o0"] + it["_od"]) * SR)
            dd[i0:i1] = np.maximum(dd[i0:i1], float(A.get("clip_duck_db", 8)))
    for it in C.spine:   # optional: kill the bed in a black hold for a dead-air beat
        if it["t"] == "black" and it.get("silence"):
            i0, i1 = int(it["_o0"] * SR), int((it["_o0"] + it["_od"]) * SR)
            dd[i0:i1] = 60
    music *= (10 ** (-dd / 20))[:, None]
    # SFX: auto (sting, title, slam, flash, jumpscare) + explicit
    sfx = []
    for o in C.overlays:
        key = o["t"] if o["t"] in DEFAULT_SFX else (o.get("style") if o["t"] == "text" and o.get("style") == "slam" else None)
        if key and A.get("auto_sfx", True) and o.get("sfx", True) is not False:
            f, g = DEFAULT_SFX[key]
            sfx.append((o["_a"], os.path.join(SFX_LIB, f), g))
    for it in C.spine:
        if it["t"] == "title" and A.get("auto_sfx", True) and it.get("sfx", True) is not False:
            f, g = DEFAULT_SFX["title"]
            sfx.append((it["_o0"], os.path.join(SFX_LIB, f), g))
    for s in A.get("sfx", []):
        f = s["src"] if os.path.isabs(s["src"]) or os.path.exists(s["src"]) else os.path.join(SFX_LIB, s["src"])
        sfx.append((resolve_at(s), f, float(s.get("gain_db", -4))))
    for at, f, g in sfx:
        x = read_pcm(f)
        x = x / (np.abs(x).max() + 1e-9)
        i0 = int(at * SR)
        if i0 >= N:
            continue
        n = min(len(x), N - i0)
        music[i0:i0 + n] += x[:n] * 10 ** ((V + 3 + g) / 20)
    rep["sfx"] = [[round(a, 2), os.path.basename(f), g] for a, f, g in sorted(sfx)]
    out = nar + music
    pk = np.abs(out).max()
    if pk > 0.98:
        out *= 0.98 / pk
    raw = os.path.join(C.work, "mix_raw.wav")
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", raw],
                       input=out.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode:
        raise SystemExit(p.stderr.decode()[-2000:])
    I, TP = float(A.get("lufs", -14)), float(A.get("true_peak", -1.0))
    r = sh(["ffmpeg", "-hide_banner", "-i", raw, "-af", f"loudnorm=I={I}:TP={TP}:LRA=7:print_format=json", "-f", "null", "-"])
    js = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    sh(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
        f"loudnorm=I={I}:TP={TP}:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
        f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000",
        "-c:a", "pcm_s24le", out_wav])
    rep["loudnorm_in"] = {k: js[k] for k in ("input_i", "input_tp", "input_lra")}
    C.audio_rep = rep


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit")
    ap.add_argument("--out")
    ap.add_argument("--only", choices=["spine", "picture", "text", "audio", "mux"], help="redo from this stage on (earlier stages reused)")
    ap.add_argument("--still", type=float, help="render one frame of the host look at this HOST second and exit")
    ap.add_argument("--keep", action="store_true", help="keep build/fing pieces")
    args = ap.parse_args()
    E = json.load(open(args.edit))
    base = os.path.dirname(os.path.abspath(args.edit))
    ab = lambda p: p if (p is None or os.path.isabs(p)) else os.path.normpath(os.path.join(base, p))

    C.edit = E
    C.W, C.H = E.get("frame", [1920, 960])
    C.fps = int(E.get("fps", 24))
    h = E["host"]
    C.host_video, C.host_audio = ab(h["video"]), ab(h.get("audio", h["video"]))
    C.matte = ab(h.get("matte"))
    # NO colour grading unless the user asked for it (CLAUDE.md, 2026-11-28): "grade": true unlocks the host grade,
    # room relight/darken, vignette, B&W host ranges and the colour B-roll fx. Without it the footage stays as shot.
    C.grade = bool(E.get("grade", False))
    C.room = h.get("room", "darken") if C.grade else "none"
    C.origin = h.get("origin", [0.5, 0.42])
    C.eye = float(h.get("eye", 0.40))
    C.tight = float(h.get("tight", 1.18))
    C.brand = E.get("brand", {})
    hp = probe(C.host_video)
    C.host_w, C.host_h = hp["w"], hp["h"]
    C.words = load_words(ab(E["words"])) if E.get("words") else []
    C.work = os.path.join(base, "build", "fing")
    C.gfx = os.path.join(C.work, "gfx")
    for d in ("spine", "picture", "gfx"):
        os.makedirs(os.path.join(C.work, d), exist_ok=True)
    C.spine_mov = os.path.join(C.work, "spine.mov")
    C.picture_mov = os.path.join(C.work, "picture.mov")
    # crimson wash (upper right) for the room relight
    gw = Image.new("RGB", (480, 270), (0, 0, 0))
    yy, xx = np.mgrid[0:270, 0:480]
    cx, cy = h.get("wash_center", [0.78, 0.18])
    rr = np.sqrt(((xx / 480 - cx) / 0.38) ** 2 + ((yy / 270 - cy) / 0.45) ** 2)
    k = np.clip(1 - rr, 0, 1) ** 1.6
    wash = h.get("wash_rgb", [122, 0, 39])
    arr = np.stack([k * wash[0], k * wash[1], k * wash[2]], -1).astype(np.uint8)
    C.glow_png = os.path.join(C.gfx, "wash.png")
    Image.fromarray(arr).resize((1920, 1080), Image.BICUBIC).save(C.glow_png)

    # resolve the spine timing
    C.spine = [dict(it) for it in E["spine"]]
    for it in C.spine:
        for k in ("in", "out"):
            if isinstance(it.get(k), str):
                C.words or sys.exit("word-anchored spine needs 'words'")
                s, e = find_phrase(it[k], float(it.get("after_src", 0)))
                it[k] = s - 0.45 if k == "in" else e + 0.5
    hosts = [it for it in C.spine if it["t"] == "host"]
    C.spine_first_host_in = hosts[0]["in"] if hosts else 0.0
    o = 0.0
    for it in C.spine:
        it["_o0"] = o
        if it["t"] == "host":
            d = nframes(it["out"] - it["in"]) / C.fps
        elif it["t"] == "clip":
            d = nframes(float(it["dur"])) / C.fps
        else:
            d = nframes(float(it.get("dur", {"black": 1.0, "title": 4.5, "end": 6.0}[it["t"]]))) / C.fps
        it["_od"] = d
        o += d
    C.total_frames = int(round(o * C.fps))
    # B&W host ranges in HOST seconds
    C.bw_src = []
    if E.get("bw") and not C.grade:
        print("  note: 'bw' ranges ignored ('grade' is off: no colour work without the user's OK)", flush=True)
    for b in (E.get("bw", []) if C.grade else []):
        if "at_word" in b:
            s, e = find_phrase(b["at_word"], float(b.get("after_src", 0)))
            C.bw_src.append((s - float(b.get("pre", 0.15)), e + float(b.get("hold", 0.6))))
        else:
            C.bw_src.append((float(b["from_src"]), float(b["to_src"])))
    C.overlays = [dict(x) for x in E.get("overlays", [])]
    for it in C.spine + C.overlays + E.get("audio", {}).get("music", []):
        if it.get("src"):
            it["src"] = ab(it["src"])
        if isinstance(it.get("bg"), dict) and it["bg"].get("image"):
            it["bg"]["image"] = ab(it["bg"]["image"])
    for s in E.get("audio", {}).get("sfx", []):
        if not os.path.exists(os.path.join(SFX_LIB, s["src"])):
            s["src"] = ab(s["src"])
    for ov in C.overlays:
        ov["_a"] = resolve_at(ov)
        ov["_d"] = resolve_dur(ov, ov["_a"])
        if ov["t"] == "sting":
            ov["_d"] = float(ov.get("dur", 2.4))

    if args.still is not None:
        p = host_still(args.still, "wide")
        dst = os.path.join(C.work, f"still_{args.still:.2f}.jpg")
        Image.open(p).convert("RGB").save(dst, quality=92)
        print(dst)
        return

    out = ab(args.out) if args.out else os.path.join(base, "exports", E.get("name", "fing-edit") + ".mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    stages = ["spine", "picture", "text", "audio", "mux"]
    start = stages.index(args.only) if args.only else 0
    text_mov = os.path.join(C.work, "text.mov")
    mix = os.path.join(C.work, "mix.wav")
    print(f"FING render: {o:.2f}s, {len(C.spine)} spine items, {len(C.overlays)} overlays -> {out}", flush=True)
    if start <= 0:
        build_spine()
    if start <= 1:
        build_picture()
    if start <= 2:
        build_text(text_mov)
    if start <= 3:
        build_audio(mix)
    sh(["ffmpeg", "-v", "error", "-y", "-i", text_mov, "-i", mix, "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
        "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(C.fps), "-c:a", "aac", "-b:a", "320k",
        "-movflags", "+faststart", "-shortest", out])
    tl = {"out": out, "duration_s": round(o, 3), "frame": [C.W, C.H], "fps": C.fps,
          "spine": [{"t": it["t"], "at": round(it["_o0"], 3), "dur": round(it["_od"], 3),
                     **({"in": it["in"], "out": it["out"], "size": it.get("size", "wide")} if it["t"] == "host" else {}),
                     **({"text": it.get("text")} if it["t"] in ("title", "end") else {}),
                     **({"src": it.get("src")} if it["t"] == "clip" else {})} for it in C.spine],
          "overlays": [{"t": ov["t"], "at": round(ov["_a"], 3), "dur": round(ov["_d"], 3),
                        **{k: ov[k] for k in ("style", "text", "src", "credit") if k in ov}} for ov in C.overlays],
          "bw_src": [[round(a, 2), round(b, 2)] for a, b in C.bw_src],
          "audio": getattr(C, "audio_rep", None)}
    json.dump(tl, open(os.path.splitext(out)[0] + ".timeline.json", "w"), indent=1, ensure_ascii=False)
    if not args.keep:
        for d in ("spine", "picture"):
            shutil.rmtree(os.path.join(C.work, d), ignore_errors=True)
    print("done:", out)


if __name__ == "__main__":
    main()
