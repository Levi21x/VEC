#!/usr/bin/env python3
"""Product page 16:9: the native 1920x1080 builder of the Product page house (long-form / YouTube).

Same house as productpage.py (house.json: white pages, black two-tier titles in Inter Tight 800 + Playfair Display
Italic 600, white two-tier chest captions, the grey one-word pill, hairline line art with one black live part, ONE accent,
expo.out entrances, a camera inside the page, a ducked plucky bed with a drop-out, SFX only where something enters).
Only the frame changes: every scene is laid out fresh for 1920x1080 (house-16x9.json: geometry, type sizes, the
long-form budgets). Import this module INSTEAD of productpage (it sets FACEREEL_FRAME before facereel loads).

Times are edit seconds or word refs everywhere ("camera", "camera#2", "^camera", "camera+0.1", "I was", a number).

    import sys; sys.path.insert(0, "<skill>/recipes/product-page"); from productpage169 import *
    R = ProductPage169(P, plate="assets/plate.mp4", matte="assets/plate_matte.webm", accent="#2B4C7E", vcut=13.7)
    R.music("infinity", db=-22, duck=-8, drop_at=(1.70, 2.30))            # bed out under the hook payoff
    R.hook(2.30, [("I don't go", "sans"), ("anywhere without", "sans"), ("a camera.", "serif")],
           file_card=file_card("Camera bag", "everywhere", badge=("assets/bag.png", 186, 124)))
    R.face("f1", 2.30, 4.92); R.punch("abroad", 1.12)                   # full frame as shot, push 1.00 -> 1.04
    R.captions(2.30, 3.44, [("Even if I'm going", "sans"), ("abroad", "serif")], pos="centre")
    R.face("f2", 4.92, 6.78)
    R.overlay("ov1", "camera#2", 6.78, src="assets/bag.png", box=(1300, 170, 500, 420), frame="polaroid", enter="rise")
    R.captions(4.92, 6.78, [("I'm bringing a camera", "sans"), ("bag with me.", "serif")], pos="left")
    R.split("sp", 6.78, 8.62, side="left", picture=("assets/camera.jpg", (1060, 170, 360, 450)),
            inner=R.ui_card("uc", "Brand", ["Model", "Mk II"], 1480, 260, 340, at="something"))
    R.page("pg", 8.62, 10.72, drawing=(art.svg("w", 640, 640), (1100, 200, 640, 640)), enter="wipe",
           cam=[("time", (180, 70, 1640, 940))], callouts=[{"at": "time", "frm": (1420, 470), "to": (1180, 180), "text": "the time"}],
           title={"a": "I was", "a_at": "I was", "b": "ten years old.", "b_at": "ten"})
    R.gallery("gl", 10.72, 12.48, "assets/drawer.png", grid=(10, 5), cells=(.06, .09, .9, .83),
              counter=(0, 1, "first"), counter_label="first camera", highlight=[(12, "bought"), (23, "my"), (34, "first")])
    R.face("f3", 12.48, R.T)
    R.overlay("tag", "40", R.T, html=R.price_tag("pt", "$40", 0, 0, at="40"), box=(1380, 520, 320, 130), frame="plain", enter="pop")
    R.lower_third("lt", 12.48, R.T, "Brand", "my first camera", box=(96, 880, 420, 100))
    R.pill([(6.80, 8.62), (8.62, 9.60), (10.72, 12.48)])                    # the one-word pill over split / pages
    R.build()                                                               # waive=("inserts",) only for a test reel

The calls (all draw in screen pixels of the 1920x1080 frame):
  face(id, a, b, push=(1.0, 1.04), origin=None, hit=True)   the plate full frame AS SHOT, slow linear push about the face
                                                           (origin defaults to the face); a cine hit 2 ref frames in
  punch(at, scale=1.12, origin="face"|(x, y), until=None)  a hard punch-in on a word inside a face scene (<= 3 a reel);
                                                           origin can be any point (the hands, the object)
  captions(a, b, tiers, pos="centre"|"left"|"right", top=None, scrim=True)  white two-tier chest captions over a face
                                                           scene: tiers [(text, "sans"|"serif"|"reg")], the words must be
                                                           the words spoken in [a, b); guarded off the face core
  pill(windows)                                            the grey one-word pill in [(a, b), ...] (off while a title is up)
  overlay(id, a, b, src=|html=, box=(x, y, w, h), frame="card"|"polaroid"|"tag"|"plain", enter="rise"|"pop"|"slide"|"drop",
          caption=None, exit="fade"|"cut")               a picture / UI card on the full-frame speaker, beside him; the
                                                           build fails if its box touches the face core (after push / punch)
  page(id, a, b, picture=(src, (x, y, w, h)), drawing=(svg, (x, y, w, h)), inner="", cam=[(at, (x, y, w, h)[, dur, ease])],
       title={"a", "a_at", "b", "b_at", "x"=120, "top", "align"="left"}, callouts=[{"at", "frm": (x, y), "to": (x, y), "text"}],
       enter="push"|"rise"|"wipe"|"whip"|"cut", exit="cut"|"accel"|"wipe")   a full-screen white page (<= page cap)
  split(id, a, b, side="left"|"right", picture=(src, box), inner="")   the footage card + cut-out on `side`, the white
                                                           panel from the other edge; `inner` / `picture` in screen pixels
  hook(b, headline, file_card=None, a=0.0, exit="wash"|"cut")   gradient page, footage card + cut-out on the right,
                                                           file card + black headline on the left, frame 0 reads
  gallery(id, a, b, src, grid=(cols, rows), cells=(fx, fy, fw, fh), counter=(from, to, at), counter_label=None,
          highlight=[(cell index | (c, r), at), ...], pic=None)   a picture of a grid of objects, cells lighting on words,
                                                           a counter rolling on a word (full screen, <= page cap)
  numeral(id, text, x, y, at, size=200, voice="sans", roll=None, color=None) -> html   (roll=(from, to): a rolling counter)
  label(id, text, x, y, at, size=36, align="left", dot=True) -> html
  price_tag(id, text, x, y, at, h=120) -> html                 (the accent tag swinging in on its word, pop-3)
  ui_card(id, title, rows, x, y, w, at, row_at=None) -> html   (a light UI card; rows land on their words)
  lower_third(id, a, b, tier1, tier2=None, box=None, x=None, y=None)  an opaque dark house card; grows to cover `box`
  music(id="infinity", db=-22.0, duck=-8.0, drop_at=None)   the house bed, ducked, dropping out in (t0, t1) / from t
  build(waive=())                                          index.html + build/{beats,plan,sfx_events,capboxes}.json;
                                                           fails on: face < 65 %, a page over the cap, > 3 inserts a
                                                           minute, text under the floor, anything outside the safe box,
                                                           a graphic on the face core, a pill under a title, a gap in
                                                           the timeline
Parts (numeral / label / price_tag / ui_card) return html in the coordinates of the box they are placed in (screen
pixels on pages and in split panels; the overlay box for overlay html). Drawings: the kit from productpage (Art, iso,
box, line, cyl, poly, place) is re-exported; draw new props per reel.

Needs in $P: the plate as shot (assets/*.mp4), assets/voice.wav, build/words.json (edit seconds), build/face.json,
assets/<plate>_matte.webm over the hook + split windows (scripts/matte.py --ranges), the pictures in assets/.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["FACEREEL_FRAME"] = "1920x1080"
sys.path.insert(0, HERE)
import productpage as PP  # noqa: E402
from productpage import (Art, BOOK_GLYPH, CAM_PUSH, CAPTION, G0, G1, G2, INK, KX, PAGE, PAL, REF, VOICE, WHIP_B,  # noqa: E402,F401
                         WHIP_BLUR, BuildError, box, cyl, esc, iso, letters, line, norm, place, poly, r3)

FR = PP.FR
W, H = FR.W, FR.H
if (W, H) != (1920, 1080):
    raise BuildError("productpage169: facereel was loaded before FACEREEL_FRAME=1920x1080; import productpage169 first, never productpage")
H169 = json.load(open(os.path.join(HERE, "house-16x9.json")))
GEO, TYPE = H169["geometry"], H169["type"]
BUD = {**PP.BUD, **H169["budgets"]}
SX0, SY0, SX1, SY1 = GEO["safe"]
FLOOR = TYPE["floor_px"]
FONTS = PP.FONTS
PC = GEO["plate_card"]
PILL = TYPE["pill"]
CAP = TYPE["captions"]
SH = PAL["shadows"]
FAM = {"sans": "'Inter Tight'", "serif": "'Playfair Display'", "reg": "'Playfair Display'"}


def tstyle(voice, size, color=INK, extra=""):
    fam, wt, style, css = VOICE[voice]
    ls = "letter-spacing:-1px;" if voice == "sans" else ""
    return f"font-family:'{css}';font-style:{style};font-weight:{wt};font-size:{size}px;line-height:{size}px;color:{color};{ls}{extra}"


def file_card(title, sub, badge=None, glyph=BOOK_GLYPH, left=None, top=None, w=None, h=None):
    """the hook's dark file card (the thing's name, a grey '> [glyph] second row'), the real picture as its corner badge:
    badge=(src, w, h) (a cover 124 x 186, a 3:2 product 186 x 124, an app icon square)"""
    l0, t0, w0, h0 = GEO["hook"]["file_card"]
    left, top, w, h = left or l0, top or t0, w or w0, h or h0
    html = (f'<div id="hk_cd" class="abs" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;background:{PAL["card"]};border-radius:16px;">'
            f'<p class="abs" style="left:0;top:{h * 0.2:.0f}px;width:{w}px;text-align:center;margin:0;font-family:Inter;font-weight:600;font-size:48px;line-height:56px;color:#fff;letter-spacing:0.3px;">{esc(title)}</p>'
            f'<svg class="abs" style="left:30px;top:{h * 0.6:.0f}px" width="96" height="44" viewBox="0 0 96 44">'
            f'<polyline points="4,10 16,22 4,34" fill="none" stroke="{PAL["card_glyph"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
            f'{glyph}</svg>'
            f'<p class="abs" style="left:112px;top:{h * 0.6 - 6:.0f}px;margin:0;font-family:\'Inter Tight\';font-weight:600;font-size:48px;line-height:56px;color:{PAL["card_sub"]};">{esc(sub)}</p></div>')
    if badge:
        src, bw, bh = badge
        html += (f'<img id="hk_badge" class="abs" src="{src}" style="left:{left + w - bw + 34}px;top:{top - 66}px;width:{bw}px;height:{bh}px;'
                 f'object-fit:cover;border-radius:6px;box-shadow:{SH["badge"]};" alt="">')
    return {"html": html, "box": (left, top - (66 if badge else 0), w + (34 if badge else 0), h + (66 if badge else 0)), "bottom": top + h}


def css169():
    return f"""
#root {{ background:{PAGE}; }}
.abs {{ position:absolute; }}
.wrap {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
.vid {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:fill; }}
.ch, .cw {{ display:inline-block; }}
.sp {{ display:inline-block; white-space:pre; }}
.tl {{ position:absolute; margin:0; white-space:nowrap; }}
.pillrow {{ position:absolute; left:0; top:{PILL["top"]}px; width:{W}px; height:{PILL["h"]}px; display:flex; justify-content:center; z-index:900; }}
.pill {{ display:block; height:{PILL["h"]}px; padding:0 14px; border-radius:10px; background:{PAL["pill"]}; color:#fff; font-family:"Inter Tight";
        font-weight:700; font-size:{PILL["font"]}px; line-height:{PILL["h"]}px; letter-spacing:-0.5px; white-space:nowrap; }}
.num {{ font-variant-numeric: tabular-nums; }}
"""


class FaceSamples(list):
    """facereel keeps the face.json samples in Reel.face (a list); here R.face(...) is also the face-scene call"""
    def __init__(self, samples, call):
        super().__init__(samples)
        self._call = call

    def __call__(self, *a, **k):
        return self._call(*a, **k)


class ProductPage169(PP.ProductPage):
    """One 16:9 Product page edit. plate: the full-frame plate as shot; matte: its BiRefNet WebM (hook + splits);
    accent / accent45: the named thing's colour and its 45 % tint; vcut: stop the edit at this edit second."""

    def __init__(self, project, plate="assets/plate.mp4", matte=None, words=None, fixes=None, tail=0.35, fps=30,
                 accent=None, accent45=None, vcut=None, faces=None):
        FR.Reel.__init__(self, project, plate=plate, words=words, fixes=fixes, tail=tail, fps=fps, vcut=vcut)
        self.plate = self.rel(self.plate_src)
        self.matte = matte
        if matte and not os.path.exists(os.path.join(self.P, matte)):
            raise BuildError(f"the matte {matte} is not in {self.P} (scripts/matte.py {self.plate} -o {matte} --ranges <hook + splits>)")
        self.accent = accent or PAL["accent_c004"]
        self.accent45 = accent45 or PAL["accent45_c004"]
        fx = fixes or {}
        for w in self.words:
            key = w["raw"].strip(".,")
            w["show"] = w["raw"].replace(key, fx[key]) if key in fx else w["raw"]
        self.WD = self.words
        self._faces = {}
        self._face_files = faces or {self.plate: "build/face.json"}
        self.BODY, self.CSS, self.GUARD, self.CAPBOX = [], [], [], []
        self._trk = 100
        self.hook_ty, self.split_ty, self.n_pills = None, [], 0
        self.MET = self._metrics()
        self.PL, self.SC, self.FACES, self.TXT, self.BOX, self.TITLES, self.PILLW = [], [], [], [], [], [], []
        self.punches, self._z, self.last_box = [], 10, None
        self.music_cfg = None
        self.face = FaceSamples(self.face, self.face_scene)   # facereel's sample list, callable as R.face(...)
        del self.__dict__["music"]             # facereel keeps the bed dict in self.music; here music() is the call

    def _audio(self):
        self.__dict__["music"] = self.music_cfg
        try:
            return FR.Reel._audio(self)
        finally:
            del self.__dict__["music"]

    # ---------------------------------------------------------------- bookkeeping
    def _metrics(self):
        p = os.path.join(self.P, "build", "metrics.json")
        need = sorted({f"{fam}|{wt}" for fam, wt, _, _ in VOICE.values()} | {"Inter Tight|700", "Inter Tight|600", "Inter|600", "Inter|400"})
        met = json.load(open(p)) if os.path.exists(p) else {}
        miss = [k for k in need if k not in met]
        if miss:
            py = next((x for x in (PP.GHOST_PY, os.environ.get("MEDIA_PY", "")) if x and os.path.exists(x)), None)
            if not py:
                raise BuildError(f"build/metrics.json lacks {miss}: needs a python with fontTools + brotli ({PP.GHOST_PY} or $MEDIA_PY)")
            import subprocess
            subprocess.run([py, os.path.join(HERE, "fontwidths.py"), p, *miss], check=True)
            met = json.load(open(p))
        return met

    def zn(self, step=10):
        self._z += step
        return self._z

    def txt(self, what, px, kind="text"):
        self.TXT.append((what, round(px, 1), kind))

    def safe(self, what, x0, y0, x1, y1):
        self.BOX.append((what, x0, y0, x1, y1))

    def scene(self, sid, kind, a, b, label, keys=None):
        self.SC.append((sid, kind, a, b))
        self.beat(sid, kind, a, b, label, keys or [a + 0.1, (a + b) / 2])

    def xf(self, t, bx):
        """where a plate box sits on screen at t: the push / punch of a face scene, the card of the hook / a split"""
        for a, b, fn in self.PL:
            if a <= t < b:
                m = fn(t)
                x0, y0 = m(bx[0], bx[1])
                x1, y1 = m(bx[2], bx[3])
                return [x0, y0, x1, y1]
        return bx

    def _face_scene(self, t, what):
        sc = next((s for s in self.FACES if s["a"] - 0.001 <= t < s["b"]), None)
        if not sc:
            raise BuildError(f"{what}: {t:.2f} s is not inside a face scene (call face() first)")
        return sc

    def _onsets(self, text, at):
        """the onset of each word of `text`, spoken from `at` (else a 0.12 s stagger from `at`)"""
        t0 = self.t(at)
        toks = [norm(x) for x in text.split(" ")]
        ws = [w for w in self.WD if w["s"] >= t0 - 0.05][:len(toks)]
        if len(ws) == len(toks) and all(tk in (w["n"], w["n2"]) for tk, w in zip(toks, ws)):
            return [w["s"] for w in ws]
        return [round(t0 + 0.12 * i, 3) for i in range(len(toks))]

    # ---------------------------------------------------------------- the plate in a rounded card + the cut-out
    def _plate_card(self, sid, a, b, z, card_x):
        if not self.matte:
            raise BuildError(f"{sid}: the hook and splits need the cut-out: matte='assets/<plate>_matte.webm' (scripts/matte.py --ranges)")
        fs = [s for s in self.samples() if a - 0.2 <= s[0] <= b + 0.2] or self.samples()
        ht, hb = min(s[1] for s in fs), max(s[2] for s in fs)
        cx = sorted((s[3] + s[4]) / 2 for s in fs)[len(fs) // 2]
        k, top, w, r = PC["scale"], PC["top"], PC["w"], PC["radius"]
        ty = max(H - H * k + 2, top - PC["break_frac"] * k * (hb - ht) - k * ht, SY0 - k * ht)
        tx = card_x + w / 2 - k * cx
        tf = f"transform-origin:0 0;transform:translate({tx:.1f}px,{ty:.1f}px) scale({k})"
        clip = f"inset({top}px {W - card_x - w}px 0px {card_x}px round {r}px {r}px 0px 0px)"
        html = (f'<div id="{sid}_cc" class="wrap" style="z-index:{z + 1};clip-path:{clip}">' + self.video(f"{sid}_v", self.plate, a, b, tf) + "</div>"
                f'<div id="{sid}_mt" class="wrap" style="z-index:{z + 2}">' + self.video(f"{sid}_m", self.matte, a, b, tf) + "</div>")
        self.PL.append((a, b, lambda t: (lambda x, y: (tx + k * x, ty + k * y))))
        return html, round(ty, 1)

    # ---------------------------------------------------------------- type
    def _title(self, tid, t0, t1, x, top, a_text, a_times, b_text, b_times, z, align="left", sizes=None):
        """the house page title, tier A heavy sans rising 280 px (expo.out 14.5 f, per-letter fade + blur), tier B the
        italic serif ghosting in letter by letter from its word; returns its box"""
        sa0, sb0 = sizes or TYPE["title"]["sizes"]
        fa, fb = TYPE["title"]["fit"]
        sa, sb = self.fit(a_text, "sans", sa0, fa), self.fit(b_text, "serif", sb0, fb)
        self.txt(f"{tid} title A", sa)
        self.txt(f"{tid} title B", sb)
        yb = top + sa * 0.98
        wa, wb = self.tw(a_text, *VOICE["sans"][:2], sa), self.tw(b_text, *VOICE["serif"][:2], sb)
        if align == "left":
            pos, x0 = f"left:{x}px;", x
        elif align == "right":
            pos, x0 = f"left:0;width:{x}px;text-align:right;", x - max(wa, wb)
        else:
            pos, x0 = f"left:0;width:{W}px;text-align:center;", W / 2 - max(wa, wb) / 2
        html = (f'<p id="{tid}_a" class="tl" style="{pos}top:{top:.1f}px;{tstyle("sans", sa)}">{letters(a_text, tid + "a")}</p>'
                f'<p id="{tid}_b" class="tl" style="{pos}top:{yb - sb * 0.12:.1f}px;{tstyle("serif", sb)}">{letters(b_text, tid + "b")}</p>')
        self.BODY.append(self.clip("div", tid, t0, t1, "wrap", f"z-index:{z}", html))
        self.bset(f"#{tid}_a", {"y": 280})
        self.fromto(f"#{tid}_a", {"y": 280}, {"y": 0}, a_times[0], 14.5 / REF, "expo.out")
        for cls, text, times, frm, dur in [(tid + "a", a_text, a_times, {"opacity": 0, "filter": "blur(8px)"}, 3.5 / REF),
                                           (tid + "b", b_text, b_times, {"opacity": 0.1, "filter": "blur(3px)"}, 5 / REF)]:
            T_ = []
            for wi, word in enumerate(text.split(" ")):
                T_ += [round(times[min(wi, len(times) - 1)] + j * 0.6 / REF, 4) for j in range(len(word))]
            self.J(f'(() => {{ const els = gsap.utils.toArray(".{cls}"); const T = {json.dumps(T_)}; gsap.set(els, {json.dumps(frm)}); '
                   f'els.forEach((el, i) => tl.fromTo(el, {json.dumps(frm)}, {{opacity: 1, filter: "blur(0px)", duration: {dur:.3f}, ease: "power2.out", immediateRender: false}}, T[i])); }})();')
        bx = (x0, top + sa * 0.1, x0 + max(wa, wb), yb + sb * 0.95)
        self.safe(f"{tid} title", *bx)
        self.TITLES.append((t0, t1, tid))
        return bx

    # ---------------------------------------------------------------- FACE
    def face_scene(self, fid, a, b, push=(1.0, 1.04), origin=None, hit=True):
        a, b = self.t(a), self.t(b)
        z = self.zn()
        ox, oy = origin or self.face_mid(a, b)
        p0, p1 = push
        self.BODY.append(f'<div id="{fid}" class="wrap" style="z-index:{z}"><div id="{fid}_k" class="wrap">'
                         + self.video(f"{fid}_v", self.plate, a, b) + "</div></div>")
        self.bset(f"#{fid}", {"transformOrigin": f"{ox:.0f}px {oy:.0f}px", "scale": p0})
        self.bset(f"#{fid}_k", {"scale": 1})
        self.fromto(f"#{fid}", {"scale": p0}, {"scale": p1}, a, b - a, "none")
        sc = {"id": fid, "a": a, "b": b, "punch": []}
        self.FACES.append(sc)

        def fn(t, sc=sc):
            s = p0 + (p1 - p0) * (t - a) / max(1e-6, b - a)
            pk = next(((k, o) for at, k, o, u in sc["punch"] if at <= t < u), None)

            def m(x, y):
                if pk:
                    x, y = pk[1][0] + (x - pk[1][0]) * pk[0], pk[1][1] + (y - pk[1][1]) * pk[0]
                return ox + (x - ox) * s, oy + (y - oy) * s
            return m
        self.PL.append((a, b, fn))
        self.scene(fid, "face", a, b, f"face as shot, push {p0:.2f}->{p1:.2f}")
        if hit and a > 0.1:
            self.sound("cinematic-cine-hit", a + 2 / REF, f"cut into face beat {fid}", db=-6)
        return sc

    def punch(self, at, scale=1.12, origin="face", until=None):
        at = self.t(at)
        sc = self._face_scene(at, "punch")
        if len(self.punches) >= BUD["punch_max"]:
            raise BuildError(f"punch at {at:.2f}: more than {BUD['punch_max']} punch-ins in one edit")
        o = self.face_mid(sc["a"], sc["b"]) if origin in (None, "face") else origin
        u = min(self.t(until), sc["b"]) if until is not None else sc["b"]
        self.tset(f"#{sc['id']}_k", {"transformOrigin": f"{o[0]:.0f}px {o[1]:.0f}px", "scale": scale}, at)
        if u < sc["b"] - 0.01:
            self.tset(f"#{sc['id']}_k", {"scale": 1}, u)
        sc["punch"].append((at, scale, o, u))
        self.punches.append((at, scale, o))
        self.beats.append({"id": f"punch{len(self.punches)}", "type": "punch", "label": f"punch x{scale}", "t0": r3(at), "t1": r3(u), "keys": [r3(at + 0.1)]})

    def captions(self, a, b, tiers, pos="centre", top=None, scrim=True):
        a, b = self.t(a), self.t(b)
        self._face_scene(a, "captions")
        toks = [w for text, _ in tiers for w in text.split(" ")]
        times = self.wtimes(a, b, toks)
        cid = f"cap{len(self.CAPBOX)}"
        top = top or CAP["top"]
        maxw = CAP["fit"]["centre" if pos == "centre" else "side"]
        sx = CAP["side_x"]
        y, html, k, boxes = top, "", 0, []
        if scrim:
            s0 = top - (CAP["top"] - CAP["scrim_from"])
            html += (f'<div class="abs" style="left:0;top:{s0}px;width:{W}px;height:{H - s0}px;'
                     f'background:linear-gradient(180deg,rgba(0,0,0,0) 0px,rgba(0,0,0,0.40) 90px,rgba(0,0,0,0.50) {H - s0}px)"></div>')
        for text, voice in tiers:
            sz = self.fit(text, voice, CAP["sizes"][voice], maxw)
            self.txt(f"{cid} '{text}'", sz)
            spans = []
            for w in text.split(" "):
                spans.append(f'<span class="cw" id="{cid}w{k}">{esc(w)}</span>')
                t = max(times[k] - 0.02, a - 2 / self.fps) if times[k] > a + 0.02 else a - 2 / self.fps
                sel = f"#{cid}w{k}"
                self.bset(sel, {"opacity": 0, "y": 18, "filter": "blur(6px)"})
                self.fromto(sel, {"opacity": 0, "y": 18, "filter": "blur(6px)"}, {"opacity": 1, "y": 0, "filter": "blur(0px)"}, t, 4 / REF, "power2.out")
                k += 1
            wpx = self.tw(text, VOICE[voice][0], VOICE[voice][1], sz)
            if pos == "centre":
                ps, x0 = f"left:0;width:{W}px;text-align:center;", W / 2 - wpx / 2
            elif pos == "left":
                ps, x0 = f"left:{sx}px;", sx
            else:
                ps, x0 = f"left:0;width:{W - sx}px;text-align:right;", W - sx - wpx
            off = sz * 0.06 if voice != "sans" else 0
            bx = [x0, y + sz * 0.12, x0 + wpx, y + sz * 0.88]
            boxes.append(bx + [sz])
            self.guard(f"{cid} caption '{text}'", [bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1]], a, b)
            self.safe(f"{cid} caption '{text}'", *bx)
            html += (f'<p class="tl" style="{ps}top:{y - off:.1f}px;{tstyle(voice, sz, CAPTION)}">'
                     + '<span class="sp"> </span>'.join(spans) + "</p>")
            y += sz * (0.98 if voice == "sans" else 0.92)
        self.CAPBOX.append({"id": cid, "t": round(b - 0.06, 3), "tiers": boxes})
        self.BODY.append(self.clip("div", cid, a, b, "wrap", "z-index:700", html, track=95))
        self.capoff.append((a, b))
        return cid

    def pill(self, windows):
        ws = [(self.t(a), self.t(b)) for a, b in windows]
        self.PILLW += ws
        self.txt("pill", PILL["font"])
        for a, b in ws:
            words = [w for w in self.WD if a - 0.05 <= w["s"] < b]
            if words:
                wmax = max(self.tw(w["show"], "Inter Tight", 700, PILL["font"]) for w in words) + 28
                self.guard("pill", [W / 2 - wmax / 2, PILL["top"], wmax, PILL["h"]], a, b)
        self.pills(ws)

    # ---------------------------------------------------------------- OVERLAY on the full-frame speaker
    def overlay(self, oid, a, b, src=None, html=None, box=(1300, 180, 480, 400), frame="card", enter="rise", caption=None,
                exit="fade", line="", kind="stock"):
        a, b = self.t(a), self.t(b)
        self._face_scene(a, f"overlay {oid}")
        x, y, w, h = box
        if not (src or html):
            raise BuildError(f"overlay {oid}: pass src= (a picture) or html= (a UI card)")
        img = (lambda r: f'<img src="{src}" alt="" style="position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover;border-radius:{r}px;">')
        inner = html or ""
        if frame == "card":
            body = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:{h}px;background:{PAL["panel"]};border-radius:26px;box-shadow:{SH["picture"]};">'
                    f'<div class="abs" style="left:16px;top:16px;right:16px;bottom:16px;">{img(14) if src else inner}</div></div>')
        elif frame == "polaroid":
            cb = 84 if caption else 18
            cap = ""
            if caption:
                cs = self.fit(caption, "serif", 44, w - 40)
                self.txt(f"{oid} polaroid caption", cs, "small")
                cap = f'<p class="tl" style="left:0;width:{w}px;text-align:center;top:{h - cb + 14}px;{tstyle("serif", cs, INK)}">{esc(caption)}</p>'
            body = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:{h}px;background:{PAL["panel"]};border-radius:4px;box-shadow:{SH["picture"]};transform:rotate(-2.5deg);">'
                    f'<div class="abs" style="left:18px;top:18px;right:18px;bottom:{cb}px;overflow:hidden;">{img(2) if src else inner}</div>{cap}</div>')
        elif frame == "tag":
            th = h - 24
            ts = min(h * 0.36, 44)
            self.txt(f"{oid} tag text", ts, "small")
            body = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:{h}px;background:{PAL["panel"]};border-radius:{h / 2:.0f}px;box-shadow:{SH["icon"]};">'
                    f'<div class="abs" style="left:12px;top:12px;width:{th}px;height:{th}px;overflow:hidden;border-radius:50%;">{img(th) if src else ""}</div>'
                    f'<p class="tl" style="left:{th + 34}px;top:{(h - ts) / 2:.0f}px;font-family:\'Inter Tight\';font-weight:700;font-size:{ts:.0f}px;line-height:{ts:.0f}px;color:{INK};">{esc(caption or "")}</p></div>')
        else:
            body = (f'<div class="abs" style="left:0;top:0;width:{w}px;height:{h}px;border-radius:18px;overflow:hidden;box-shadow:{SH["picture"]};">{img(18)}</div>'
                    if src else inner)
        self.BODY.append(self.clip("div", oid, a, b, "abs", f"z-index:750;left:{x}px;top:{y}px;width:{w}px;height:{h}px", body))
        mg = 0.04 * max(w, h) if frame == "polaroid" else 0
        self.guard(f"overlay {oid}", [x - mg, y - mg, w + 2 * mg, h + 2 * mg], a, b)
        self.safe(f"overlay {oid}", x - mg, y - mg, x + w + mg, y + h + mg)
        if enter == "rise":
            self.bset(f"#{oid}", {"y": H - y + 60})
            self.fromto(f"#{oid}", {"y": H - y + 60}, {"y": 0}, a, 24 / REF, "expo.out")
            self.sound("whoosh-2", a, f"overlay {oid} rises", db=-6)
        elif enter == "pop":
            self.bset(f"#{oid}", {"scale": 0.7, "opacity": 0, "transformOrigin": "50% 60%"})
            self.fromto(f"#{oid}", {"scale": 0.7, "opacity": 0}, {"scale": 1, "opacity": 1}, a, 0.45, "expo.out")
            self.sound("pop-3", a, f"overlay {oid} pops in", db=-4)
        elif enter == "slide":
            dx = (W - x + 60) if x + w / 2 > W / 2 else -(x + w + 60)
            self.bset(f"#{oid}", {"x": dx})
            self.fromto(f"#{oid}", {"x": dx}, {"x": 0}, a, 45 / REF, "expo.out")
            self.sound("whoosh-2", a, f"overlay {oid} slides in", db=-6)
        elif enter == "drop":
            self.bset(f"#{oid}", {"y": -(y + h + 60)})
            self.fromto(f"#{oid}", {"y": -(y + h + 60)}, {"y": 0}, a, 22 / REF, "expo.out")
            self.sound("pop-1", a, f"overlay {oid} drops in", db=-4)
        if exit == "fade" and b < self.T - 0.05:
            self.fade_out(f"#{oid}", b - 7 / REF)
        if src:
            self.insert(oid, src, a, b, line, f"overlay {frame}", kind)
        self.beats.append({"id": oid, "type": "overlay", "label": f"overlay {frame}", "t0": r3(a), "t1": r3(b), "keys": [r3(min(b - 0.05, a + 0.9))]})

    # ---------------------------------------------------------------- PAGE
    def _cam_state(self, rect):
        x, y, w, h = rect
        s = min(W / w, H / h)
        return s, W / 2 - s * (x + w / 2), H / 2 - s * (y + h / 2)

    def page(self, pid, a, b, picture=None, drawing=None, inner="", cam=(), title=None, callouts=(), enter="push", exit="cut",
             line="", kind="stock", bg=None, radius=10, swell=True):
        a, b = self.t(a), self.t(b)
        pre = {"wipe": 0.30, "whip": 0.20}.get(enter, 0.0)
        a0, b1 = a - pre, b + (0.30 if exit == "wipe" else 0.0)
        z = self.zn() + (400 if exit == "wipe" else 0)
        content = ""
        if picture:
            src, (px, py, pw, ph) = picture
            content += (f'<img id="{pid}_img" class="abs" src="{src}" alt="" style="left:{px}px;top:{py}px;width:{pw}px;height:{ph}px;'
                        f'object-fit:cover;border-radius:{radius}px;box-shadow:{SH["picture"]};">')
            self.insert(pid, src, a0, b1, line, "page", kind)
        if drawing:
            svg, (dx, dy, dw, dh) = drawing
            content += place(svg, dx, dy, dw, dh, f"{pid}_art")
        content += inner
        # callouts (inside the camera: they ride with the picture)
        states = [(1.0, 0.0, 0.0)]
        moves = []
        for mv in cam:
            at, rect = self.t(mv[0]), mv[1]
            dur = mv[2] if len(mv) > 2 else 0.9
            ease = mv[3] if len(mv) > 3 else "power3.inOut"
            moves.append((at, self._cam_state(rect), dur, ease))
            states.append(moves[-1][1])
        svgl, labs = "", ""
        for i, c in enumerate(callouts):
            at = self.t(c["at"])
            (fx, fy), (lx, ly) = c["frm"], c["to"]
            d = 1 if lx >= fx else -1
            ex = lx + 44 * d
            cid = f"{pid}_c{i}"
            svgl += (f'<polyline id="{cid}_l" points="{fx},{fy} {lx},{ly} {ex},{ly}" fill="none" stroke="{INK}" stroke-width="2.4" '
                     f'stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>'
                     f'<circle id="{cid}_d" cx="{fx}" cy="{fy}" r="9" fill="{INK}"/>')
            self.bset(f"#{cid}_d", {"scale": 0, "svgOrigin": f"{fx} {fy}"})
            self.fromto(f"#{cid}_d", {"scale": 0}, {"scale": 1}, at, 0.25, "expo.out")
            self.fromto(f"#{cid}_l", {"attr": {"stroke-dashoffset": 1}}, {"attr": {"stroke-dashoffset": 0}}, at + 0.05, 0.32, "power2.out")
            labs += self.label(f"{cid}_t", c["text"], ex + 14 * d, ly, at + 0.3, size=c.get("size", TYPE["label"]),
                               align="left" if d > 0 else "right", dot=False)
            lw = self.tw(c["text"], "Inter Tight", 700, c.get("size", TYPE["label"]))
            lb = (ex + 14 * d if d > 0 else ex - 14 - lw, ly - 24, (ex + 14 + lw) if d > 0 else ex - 14, ly + 24)
            for s, tx, ty in states:
                self.safe(f"{cid} callout label (camera x{s:.2f})", tx + s * lb[0], ty + s * lb[1], tx + s * lb[2], ty + s * lb[3])
        if svgl:
            content += f'<svg class="abs" style="left:0;top:0;overflow:visible" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{svgl}</svg>'
        content += labs
        self.BODY.append(self.clip("div", pid, a0, b1, "wrap", f"z-index:{z};background:{bg or PAGE};overflow:hidden",
                                   f'<div id="{pid}_in" class="wrap"><div id="{pid}_cam" class="wrap">{content}</div></div>'))
        # the camera between rects
        self.bset(f"#{pid}_cam", {"transformOrigin": "0px 0px", "x": 0, "y": 0, "scale": 1})
        cur = (1.0, 0.0, 0.0)
        for at, st, dur, ease in moves:
            self.fromto(f"#{pid}_cam", {"scale": cur[0], "x": cur[1], "y": cur[2]}, {"scale": st[0], "x": st[1], "y": st[2]}, at, dur, ease)
            cur = st
        # entrance
        if enter == "push":
            self.bset(f"#{pid}_in", {"transformOrigin": "960px 540px"})
            self.lut(f"#{pid}_in", [(round(a + 0.04 + i * 0.04, 3), v) for i, v in enumerate(CAM_PUSH)], lambda v: {"scale": v})
        elif enter == "rise":
            self.bset(f"#{pid}_in", {"y": H})
            self.fromto(f"#{pid}_in", {"y": H}, {"y": 0}, a + 0.03, 24 / REF, "expo.out")
        elif enter == "wipe":
            self.bset(f"#{pid}", {"clipPath": "inset(0% 0% 0% 100%)"})
            self.fromto(f"#{pid}", {"clipPath": "inset(0% 0% 0% 100%)"}, {"clipPath": "inset(0% 0% 0% 0%)"}, a0, pre, "power3.out")
            self.sound("whoosh-2", a0, f"page {pid} wipes in", db=-6)
        elif enter == "whip":
            kx = W / 1080
            self.lut(f"#{pid}", [(a0 + dt - 0.12, round(v * kx)) for dt, v in WHIP_B], lambda v: {"x": v})
            self.lut(f"#{pid}_in", [(a0 + dt - 0.12, v) for dt, v in [(.12, 14.0), (.20, 14.0), (.24, 9.5), (.28, 1.2), (.32, 0.0)]],
                     lambda v: {"filter": f"blur({v}px)"})
            self.sound("whoosh-cine", a - 0.08, f"page {pid} whips in (lands with the page)", db=-3)
        if swell and enter in ("push", "rise"):
            self.sound("cinematic-drone-swell", a, f"page {pid} enters", db=-9, maxlen=1.1, fade=0.3)
        # exit
        if exit == "accel":
            self.bset(f"#{pid}_in", {"transformOrigin": "960px 540px"})
            self.fromto(f"#{pid}_in", {"scale": 1}, {"scale": 0.87}, b - 0.45, 0.45, "power2.in")
        elif exit == "wipe":
            self.fromto(f"#{pid}", {"clipPath": "inset(0% 0% 0% 0%)"}, {"clipPath": "inset(0% 100% 0% 0%)"}, b, 0.30, "power3.in")
        if title:
            at_a = self._onsets(title["a"], title.get("a_at", a))
            at_b = self._onsets(title["b"], title.get("b_at", at_a[-1] + 0.3))
            sa, sb = TYPE["title"]["sizes"]
            top = title.get("top", H / 2 - (sa * 0.98 + sb) / 2)
            self._title(f"{pid}_t", at_a[0] - 0.04, b1, title.get("x", 120), top, title["a"], at_a, title["b"], at_b, z + 5,
                        title.get("align", "left"))
        self.full_screen(pid, a0, b1, f"page {pid}", cap=BUD["page_max_s"], din=pre)
        self.scene(pid, "page", a0, b1, f"page ({enter} in, {exit} out)", [a + 0.15, (a + b) / 2, b - 0.1])

    # ---------------------------------------------------------------- SPLIT
    def split(self, sid, a, b, side="left", inner="", picture=None, line="", kind="stock"):
        a, b = self.t(a), self.t(b)
        z = self.zn()
        m = PC["margin"]
        card_x = m if side == "left" else W - m - PC["w"]
        sp = GEO["split"]
        pw = sp["panel_w"]
        px = W - pw if side == "left" else -60
        rad = f"0 0 0 {sp['radius']}px" if side == "left" else f"0 0 {sp['radius']}px 0"
        self.BODY.append(self.clip("div", f"{sid}_pg", a, b, "wrap", f"z-index:{z};background:{PAL['split_page']}"))
        html, ty = self._plate_card(sid, a, b, z, card_x)
        self.BODY.append(html)
        content = inner
        if picture:
            src, (qx, qy, qw, qh) = picture
            content = (f'<img id="{sid}_img" class="abs" src="{src}" alt="" style="left:{qx}px;top:{qy}px;width:{qw}px;height:{qh}px;'
                       f'object-fit:cover;border-radius:10px;box-shadow:{SH["picture"]};">') + content
            self.safe(f"{sid} picture", qx, qy, qx + qw, qy + qh)
            self.insert(sid, src, a, b, line, "split panel", kind)
        self.BODY.append(self.clip("div", f"{sid}_panel", a, b, "abs",
                                   f"z-index:{z + 3};left:{px}px;top:{sp['panel_top']}px;width:{pw + 60}px;height:{sp['panel_h']}px;"
                                   f"background:{PAL['panel']};border-radius:{rad};box-shadow:{SH['panel']};",
                                   f'<div class="abs" style="left:{-px}px;top:{-sp["panel_top"]}px;width:{W}px;height:{H}px;">{content}</div>'))
        dx = (pw + 120) if side == "left" else -(pw + 120)
        self.bset(f"#{sid}_panel", {"x": dx})
        self.fromto(f"#{sid}_panel", {"x": dx}, {"x": 0}, a + 0.034, 45 / REF, "expo.out")
        self.sound("whoosh-2", a, f"split {sid}: the panel slides in", db=-6)
        self.split_ty.append(ty)
        self.scene(sid, "split", a, b, f"split, footage card {side} + cut-out, panel")
        return ty

    # ---------------------------------------------------------------- HOOK
    def hook(self, b, headline, file_card=None, a=0.0, exit="wash", pop="pop-1", whoosh="tech-digital-whoosh"):
        a, b = self.t(a), self.t(b)
        z = self.zn()
        self.BODY.append(self.clip("div", "hk_page", a, b, "wrap", f"z-index:{z};background:{PAL['hook_page']}"))
        html, ty = self._plate_card("hk", a, b, z, W - PC["margin"] - PC["w"])
        self.BODY.append(html)
        hx = GEO["hook"]["headline_x"]
        y = (file_card["bottom"] + GEO["hook"]["headline_gap"]) if file_card else 300
        hl, wmax, y0 = "", 0, y
        for tier in headline:
            text, voice = tier[0], tier[1]
            size = tier[2] if len(tier) > 2 else TYPE["hook"]["sizes"][voice]
            sz = self.fit(text, voice, size, TYPE["hook"]["fit"])
            self.txt(f"hook '{text}'", sz)
            wmax = max(wmax, self.tw(text, *VOICE[voice][:2], sz))
            hl += f'<p class="tl" style="left:{hx}px;top:{y - (sz * 0.1 if voice == "serif" else 0):.1f}px;{tstyle(voice, sz)}">{esc(text)}</p>'
            y += sz * (0.98 if voice == "sans" else 1.0)
        hb = (hx, y0 + 8, hx + wmax, y)
        self.safe("hook headline", *hb)
        self.guard("hook headline", [hb[0], hb[1], hb[2] - hb[0], hb[3] - hb[1]], a, b)
        if exit == "wash":
            self.BODY.append(self.clip("div", "hk_wash", b - 0.22, b, "wrap", f"z-index:{z + 3};background:{PAGE};opacity:0"))
            self.bset("#hk_wash", {"opacity": 0})
            self.fromto("#hk_wash", {"opacity": 0}, {"opacity": 1}, b - 0.16, 4 / REF, "quad.in")
        if file_card:
            fl, ft, fw, fh = file_card["box"]
            self.safe("hook file card", fl, ft, fl + fw, ft + fh)
            self.BODY.append(self.clip("div", "hk_card", a, b + (0.20 if exit == "wash" else 0), "wrap", f"z-index:{z + 4}", file_card["html"]))
            self.bset("#hk_card", {"y": -13, "transformOrigin": f"{fl + fw / 2:.0f}px {ft + fh / 2:.0f}px"})
            self.fromto("#hk_card", {"y": -13}, {"y": -20}, a, 0.08, "power1.out")
            self.fromto("#hk_card", {"y": -20}, {"y": 0}, a + 0.08, 0.36, "sine.inOut")
            if exit == "wash":
                self.fromto("#hk_card", {"scale": 1, "y": 0}, {"scale": 1.14, "y": 73}, b - 0.32, 11 / REF, "power2.in")
                self.fromto("#hk_card", {"opacity": 1}, {"opacity": 0}, b - 0.12, 7 / REF, "none")
            self.sound(pop, a, "hook card in (frame 0)", db=-4)
        self.BODY.append(self.clip("div", "hk_head", a, b, "wrap", f"z-index:{z + 5}", hl))
        if exit == "wash":
            self.sound(whoosh, b - 0.26, "hook wash / card exit", db=-5)
        self.hook_ty = ty
        self.scene("hook", "hook", a, b, "hook: file card + headline + cut-out over the footage card", [a, (a + b) / 2, b - 0.25])
        return ty

    # ---------------------------------------------------------------- GALLERY
    def gallery(self, gid, a, b, src, grid=(3, 3), cells=(0, 0, 1, 1), counter=None, counter_label=None, highlight=(), pic=None,
                line="", kind="stock", radius=10):
        a, b = self.t(a), self.t(b)
        z = self.zn()
        px, py, pw, ph = pic or GEO["gallery"]["pic"]
        cols, rows = grid
        fx, fy, fw, fh = cells
        cw, ch = pw * fw / cols, ph * fh / rows
        hl = ""
        for i, (cell, at) in enumerate(highlight):
            c, r = (cell % cols, cell // cols) if isinstance(cell, int) else cell
            x, y = px + pw * fx + c * cw, py + ph * fy + r * ch
            hid = f"{gid}_h{i}"
            hl += (f'<div id="{hid}" class="abs" style="left:{x + 3:.1f}px;top:{y + 3:.1f}px;width:{cw - 6:.1f}px;height:{ch - 6:.1f}px;'
                   f'border:5px solid #FFFFFF;border-radius:12px;box-sizing:border-box;background:{self.accent45}66;box-shadow:0 0 0 3px {self.accent};"></div>')
            t = self.t(at)
            self.bset(f"#{hid}", {"opacity": 0, "scale": 0.95})
            self.fromto(f"#{hid}", {"opacity": 0, "scale": 0.95}, {"opacity": 1, "scale": 1}, t, 8 / REF, "none")
            if i:
                self.fromto(f"#{gid}_h{i - 1}", {"borderColor": "#FFFFFF"}, {"borderColor": self.accent45}, t, 8 / REF, "none")
            self.sound("tick-1", t, f"gallery cell {i} lights", db=-4)
        pic_html = (f'<img id="{gid}_img" class="abs" src="{src}" alt="" style="left:{px}px;top:{py}px;width:{pw}px;height:{ph}px;'
                    f'object-fit:cover;border-radius:{radius}px;box-shadow:{SH["picture"]};">')
        side = ""
        if counter:
            c0, c1, cat = counter
            cx, ctop, csz = GEO["gallery"]["counter_x"], GEO["gallery"]["counter_top"], GEO["gallery"]["counter_size"]
            side += self.numeral(f"{gid}_n", None, cx, ctop, at=cat, size=csz, roll=(c0, c1))
            self.safe(f"{gid} counter", cx, ctop, cx + csz * 0.6 * len(str(max(c0, c1))), ctop + csz)
            if counter_label:
                side += self.label(f"{gid}_lb", counter_label, cx + 6, ctop + csz + 50, self.t(cat) + 0.15, size=48, dot=True)
                self.safe(f"{gid} counter label", cx, ctop + csz + 20, cx + 40 + self.tw(counter_label, "Inter Tight", 700, 48), ctop + csz + 80)
        self.BODY.append(self.clip("div", gid, a, b, "wrap", f"z-index:{z};background:{PAGE}",
                                   f'<div id="{gid}_cam" class="wrap">{pic_html}{hl}</div>{side}'))
        k = 0.9977 ** ((b - a) * REF)
        self.camera(f"#{gid}_cam", f"{px + pw / 2:.0f}px {py + ph / 2:.0f}px", 1.0, [(a, k, b - a, "none")])
        self.sound("cinematic-drone-swell", a, f"gallery {gid} enters", db=-9, maxlen=1.1, fade=0.3)
        self.insert(gid, src, a, b, line, "gallery", kind)
        self.full_screen(gid, a, b, f"gallery {gid}", cap=BUD["page_max_s"])
        self.scene(gid, "gallery", a, b, f"gallery {cols}x{rows}, {len(highlight)} cells, counter {counter}", [a + 0.1, (a + b) / 2, b - 0.1])

    # ---------------------------------------------------------------- small parts (return html)
    def numeral(self, nid, text, x, y, at, size=200, voice="sans", roll=None, color=None, align="left"):
        at = self.t(at)
        self.txt(f"numeral {nid}", size)
        col = color or INK
        if roll:
            c0, c1 = roll
            step = 1 if c1 >= c0 else -1
            vals = list(range(c0, c1 + step, step))
            rows = "".join(f'<div style="height:{size}px;line-height:{size}px;">{v}</div>' for v in vals)
            html = (f'<div id="{nid}" class="abs num" style="left:{x}px;top:{y}px;height:{size}px;overflow:hidden;{tstyle(voice, size, col)}">'
                    f'<div id="{nid}_s">{rows}</div></div>')
            n = len(vals) - 1
            self.bset(f"#{nid}_s", {"y": 0})
            self.fromto(f"#{nid}_s", {"y": 0}, {"y": -n * size}, at, 0.5 if n < 4 else 0.9, "expo.out" if n < 4 else "power3.inOut")
            self.bset(f"#{nid}", {"opacity": 0})
            self.fromto(f"#{nid}", {"opacity": 0}, {"opacity": 1}, at - 0.5, 3 / REF, "none")
            return html
        html = (f'<p id="{nid}" class="tl num" style="left:{x}px;top:{y}px;{tstyle(voice, size, col)}">{letters(str(text), nid + "c")}</p>')
        T_ = [round(at + j * 0.6 / REF, 4) for j in range(len(str(text)))]
        frm = {"opacity": 0, "y": size * 0.4, "filter": "blur(8px)"}
        self.J(f'(() => {{ const els = gsap.utils.toArray(".{nid}c"); const T = {json.dumps(T_)}; gsap.set(els, {json.dumps(frm)}); '
               f'els.forEach((el, i) => tl.fromTo(el, {json.dumps(frm)}, {{opacity: 1, y: 0, filter: "blur(0px)", duration: {14.5 / REF:.3f}, ease: "expo.out", immediateRender: false}}, T[i])); }})();')
        return html

    def label(self, lid, text, x, y, at, size=None, align="left", dot=True, color=None):
        """a plain-fact label, vertically centred on y; fades in sliding 14 px on its word"""
        at = self.t(at)
        size = size or TYPE["label"]
        self.txt(f"label {lid}", size, "small")
        d = (f'<span style="display:inline-block;width:{size * 0.34:.0f}px;height:{size * 0.34:.0f}px;border-radius:50%;background:{self.accent};'
             f'margin-right:{size * 0.3:.0f}px;vertical-align:middle;position:relative;top:-{size * 0.06:.0f}px"></span>') if dot else ""
        pos = f"left:{x}px;" if align == "left" else f"left:0;width:{x}px;text-align:right;"
        html = (f'<p id="{lid}" class="tl" style="{pos}top:{y - size * 0.6:.1f}px;font-family:\'Inter Tight\';font-weight:700;font-size:{size}px;'
                f'line-height:{size * 1.2:.0f}px;color:{color or INK};letter-spacing:-0.3px;">{d}{esc(text)}</p>')
        dx = -14 if align == "left" else 14
        self.bset(f"#{lid}", {"opacity": 0, "x": dx})
        self.fromto(f"#{lid}", {"opacity": 0, "x": dx}, {"opacity": 1, "x": 0}, at, 8 / REF, "power2.out")
        return html

    def price_tag(self, pid, text, x, y, at, h=120, color=None):
        """the accent price tag (white Inter Tight 800, a punched hole and its string) swinging in on its word, pop-3"""
        at = self.t(at)
        fs = round(h * 0.52)
        self.txt(f"price tag {pid}", fs)
        tw = self.tw(text, "Inter Tight", 800, fs)
        w = round(tw + h * 0.62 + 48)
        n = h * 0.42
        col = color or self.accent
        d = (f"M{n:.0f},0 H{w - 14} Q{w},0 {w},14 V{h - 14} Q{w},{h} {w - 14},{h} H{n:.0f} L4,{h / 2 + 8:.0f} Q0,{h / 2:.0f} 4,{h / 2 - 8:.0f} Z")
        html = (f'<div id="{pid}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;">'
                f'<svg class="abs" style="left:0;top:0;overflow:visible" width="{w}" height="{h}">'
                f'<path d="M{n * 0.62:.0f},{h / 2:.0f} C{n * 0.2:.0f},{-h * 0.3:.0f} {-h * 0.2:.0f},{-h * 0.4:.0f} {-h * 0.5:.0f},{-h * 0.2:.0f}" fill="none" stroke="{G0}" stroke-width="2.4"/>'
                f'<path d="{d}" fill="{col}" style="filter:drop-shadow({SH["icon"].replace("rgba(0,0,0,0.22)", "rgba(0,0,0,0.18)")})"/>'
                f'<circle cx="{n * 0.62:.0f}" cy="{h / 2:.0f}" r="{h * 0.07:.0f}" fill="#fff"/></svg>'
                f'<p class="tl" style="left:{n + 18:.0f}px;top:{(h - fs) / 2:.0f}px;font-family:\'Inter Tight\';font-weight:800;font-size:{fs}px;line-height:{fs}px;color:#fff;letter-spacing:-1px;">{esc(text)}</p></div>')
        o = f"{n * 0.62:.0f}px {h / 2:.0f}px"
        self.bset(f"#{pid}", {"opacity": 0, "rotation": -24, "scale": 0.8, "transformOrigin": o})
        self.fromto(f"#{pid}", {"opacity": 0, "scale": 0.8}, {"opacity": 1, "scale": 1}, at, 0.2, "power2.out")
        self.fromto(f"#{pid}", {"rotation": -24}, {"rotation": 0}, at, 0.7, "expo.out")
        self.sound("pop-3", at, f"price tag {pid} on its word", db=-4)
        self.last_box = (x, y, w, h)
        return html

    def ui_card(self, uid, title, rows, x, y, w, at, row_at=None, check=True):
        """a light rebuilt-UI card (Inter, white, the alert shadow): a title, rows that land on their words with an accent dot"""
        at = self.t(at)
        rh, pad = 66, 30
        h = pad * 2 + 52 + len(rows) * rh
        self.txt(f"ui card {uid} title", 40, "small")
        self.txt(f"ui card {uid} rows", 34, "small")
        rs = ""
        for i, r in enumerate(rows):
            rs += (f'<div id="{uid}_r{i}" class="abs" style="left:{pad}px;right:{pad}px;top:{pad + 52 + i * rh}px;height:{rh}px;border-top:1.5px solid {PAL["tile_border"]};">'
                   + (f'<span class="abs" style="left:0;top:{rh / 2 - 7:.0f}px;width:14px;height:14px;border-radius:50%;background:{self.accent}"></span>' if check else "")
                   + f'<p class="tl" style="left:{28 if check else 0}px;top:{rh / 2 - 20:.0f}px;font-family:Inter;font-weight:400;font-size:34px;line-height:40px;color:{INK};">{esc(r)}</p></div>')
            ra = self.t(row_at[i]) if row_at else at + 0.12 * (i + 1)
            self.bset(f"#{uid}_r{i}", {"opacity": 0, "x": -12})
            self.fromto(f"#{uid}_r{i}", {"opacity": 0, "x": -12}, {"opacity": 1, "x": 0}, ra, 8 / REF, "power2.out")
        html = (f'<div id="{uid}" class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:#fff;border-radius:22px;box-shadow:{SH["alert"]},0 2px 8px rgba(0,0,0,0.06);">'
                f'<p class="tl" style="left:{pad}px;top:{pad}px;font-family:Inter;font-weight:600;font-size:40px;line-height:44px;color:{INK};">{esc(title)}</p>{rs}</div>')
        self.bset(f"#{uid}", {"opacity": 0, "y": 30})
        self.fromto(f"#{uid}", {"opacity": 0, "y": 30}, {"opacity": 1, "y": 0}, at, 0.5, "expo.out")
        self.sound("tick-1", at, f"ui card {uid} lands", db=-5)
        self.last_box = (x, y, w, h)
        return html

    def lower_third(self, lid, a, b, tier1, tier2=None, box=None, x=None, y=None):
        a, b = self.t(a), self.t(b)
        L = TYPE["lower_third"]
        s1, s2, pad, bar = L["t1"], L["t2"], L["pad"], L["bar"]
        self.txt(f"lower third {lid} tier 1", s1)
        if tier2:
            self.txt(f"lower third {lid} tier 2", s2, "small")
        tw_ = max(self.tw(tier1, "Inter Tight", 800, s1), self.tw(tier2, "Inter Tight", 600, s2) if tier2 else 0)
        w, h = round(tw_ + 2 * pad + bar + 10), round(pad * 2 + s1 + (s2 * 1.25 if tier2 else 0))
        x = GEO["lower_third"]["x"] if x is None else x
        y = GEO["lower_third"]["bottom"] - h if y is None else y
        x0, y0, x1, y1 = x, y, x + w, y + h
        if box:
            bx, by, bw, bh = box
            x0, y0, x1, y1 = min(x0, bx - 8), min(y0, by - 8), max(x1, bx + bw + 8), max(y1, by + bh + 8)
        tx, ty = x - x0, y - y0
        inner = (f'<div class="abs" style="left:0;top:0;width:{bar}px;height:100%;background:{self.accent}"></div>'
                 f'<div id="{lid}_tx" class="abs" style="left:{tx}px;top:{ty}px;">'
                 f'<p class="tl" style="left:{pad + bar + 10}px;top:{pad - 2}px;font-family:\'Inter Tight\';font-weight:800;font-size:{s1}px;line-height:{s1}px;color:#fff;letter-spacing:-0.8px;">{esc(tier1)}</p>'
                 + (f'<p class="tl" style="left:{pad + bar + 10}px;top:{pad + s1 + s2 * 0.2:.0f}px;font-family:\'Inter Tight\';font-weight:600;font-size:{s2}px;line-height:{s2}px;color:{PAL["card_sub"]};">{esc(tier2)}</p>' if tier2 else "")
                 + "</div>")
        self.BODY.append(self.clip("div", lid, a, b, "abs", f"z-index:780;left:{x0}px;top:{y0}px;width:{x1 - x0}px;height:{y1 - y0}px;"
                                   f"background:{PAL['card']};border-radius:16px;overflow:hidden;", inner))
        self.guard(f"lower third {lid}", [x0, y0, x1 - x0, y1 - y0], a, b)
        self.safe(f"lower third {lid}", x0, y0, x1, y1)
        self.bset(f"#{lid}", {"clipPath": "inset(0% 100% 0% 0%)"})
        self.fromto(f"#{lid}", {"clipPath": "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)"}, a, 0.5, "expo.out")
        self.bset(f"#{lid}_tx", {"x": -30, "opacity": 0})
        self.fromto(f"#{lid}_tx", {"x": -30, "opacity": 0}, {"x": 0, "opacity": 1}, a + 0.08, 0.5, "expo.out")
        if b < self.T - 0.05:
            self.fromto(f"#{lid}", {"opacity": 1}, {"opacity": 0}, b - 7 / REF, 7 / REF, "none")
        self.sound("whoosh-2", a, f"lower third {lid} slides in", db=-7)
        self.beats.append({"id": lid, "type": "lower3", "label": f"lower third {tier1}", "t0": r3(a), "t1": r3(b), "keys": [r3(min(b - 0.05, a + 0.6))]})
        return (x0, y0, x1, y1)

    def music(self, id="infinity", db=-22.0, duck=-8.0, drop_at=None):
        if drop_at is None:
            drops = []
        elif isinstance(drop_at, (list, tuple)) and len(drop_at) == 2 and not isinstance(drop_at[0], (list, tuple)):
            drops = [(self.t(drop_at[0]), self.t(drop_at[1]))]
        elif isinstance(drop_at, (list, tuple)):
            drops = [(self.t(p), self.t(q)) for p, q in drop_at]
        else:
            drops = [(self.t(drop_at), self.T + 1)]
        self.music_cfg = {"id": id, "db": db, "duck": duck, "drops": drops}

    # ---------------------------------------------------------------- BUILD
    def build(self, recipe="product-page 16:9", waive=(), extra=None):
        self.CSS.append(css169())
        body = "\n".join(self.BODY) + "\n" + "\n".join(self._audio())
        self.write_page("\n".join(self.CSS), body, list(FONTS))
        json.dump(self.CAPBOX, open(os.path.join(self.P, "build", "capboxes.json"), "w"))
        m = self.write_side_files(recipe, {"frame": f"{W}x{H}", "hook_ty": self.hook_ty, "split_ty": self.split_ty,
                                           "punches": self.punches, **(extra or {})})
        _, errs = self.check_budgets()
        for what, px, kind in self.TXT:
            if px < FLOOR[kind] - 0.05:
                errs.append(f"{what}: {px} px < the {kind} floor {FLOOR[kind]} px")
        for what, x0, y0, x1, y1 in self.BOX:
            if x0 < SX0 - 0.5 or y0 < SY0 - 0.5 or x1 > SX1 + 0.5 or y1 > SY1 + 0.5:
                errs.append(f"{what} [{x0:.0f},{y0:.0f} - {x1:.0f},{y1:.0f}] is outside the safe box {GEO['safe']}")
        for pa, pb in self.PILLW:
            for ta, tb, tid in self.TITLES:
                if pa < tb - 0.02 and pb > ta + 0.02:
                    errs.append(f"the pill ({pa:.2f}-{pb:.2f}) runs while title {tid} is up ({ta:.2f}-{tb:.2f})")
            for ca, cb in self.capoff:
                if pa < cb - 0.02 and pb > ca + 0.02:
                    errs.append(f"the pill ({pa:.2f}-{pb:.2f}) runs under captions ({ca:.2f}-{cb:.2f})")
        iv = sorted((a, b) for _, _, a, b in self.SC)
        t = 0.0
        for a, b in iv:
            if a > t + 0.02:
                errs.append(f"nothing on screen {t:.2f}-{a:.2f}")
            t = max(t, b)
        if t < self.T - 0.02:
            errs.append(f"nothing on screen {t:.2f}-{self.T:.2f}")
        bad, waived = [], []
        for e in errs:
            (waived if any(w in e for w in waive) or ("inserts" in waive and "inserts a minute" in e) else bad).append(e)
        print(f"{recipe}: {self.T:.2f} s | face on screen {m['face_on_screen_pct']} % (>= {BUD['face_min_pct']}) | full screen {m['full_screen_s']} s in "
              f"{m['full_screens']} (longest {m['longest_full_s']} s, cap {BUD['page_max_s']}) | inserts {m['inserts']} ({m['inserts_per_min']}/min) | "
              f"punches {len(self.punches)} | sfx {m['sfx']} ({m['sfx_per_10s']} per 10 s) | pills {self.n_pills} | text min "
              f"{min([p for _, p, _ in self.TXT] or [0])} px | hook ty {self.hook_ty} | split ty {self.split_ty}")
        for n in self.notes:
            print("  " + n)
        for bt in sorted(self.beats, key=lambda x: x["t0"]):
            print(f"  {bt['t0']:6.2f}-{bt['t1']:<6.2f} {bt['type']:<8} {bt['id']:<8} {bt['label']}")
        for e in waived:
            print("  WAIVED " + e)
        if bad:
            raise BuildError("BUILD FAILED (fix the generator):\n  " + "\n  ".join(bad))
        print("index.html written; next: hf.sh lint, hf.sh snapshot, finals.py preview (WAIT for the user's OK)")
        return m
