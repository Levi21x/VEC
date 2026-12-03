#!/usr/bin/env python3
"""Kinetic doc 16:9: the VEC port of kdoc.py for long-form / YouTube (1920x1080, the plate's own fps).

Same house (house.json: word-pop captions, one heavy word, B&W pictures as objects, grey turn pages, ONE red, hard cuts,
a flat bed, SFX only under picture events) and the same calls as kdoc.KineticDoc; only the frame changes:
  - CAPTIONS on the face sit in a COLUMN beside the face in the lower third (left column x 96 to <= 760, narrowed per phrase to clear
    the face (>= 400 px), bottom y 1000; the right column 1160-1824 when the face leans left), left-aligned to the title-safe edge, small words wrap to
    <= 2 lines. A close-up's chin sits at y 840-1050, so "under the face" leaves no room: the column is the lower third
    that stays clear of it (every caption is guarded against the face core). Over a full-screen scene the block is
    centred in a band at the bottom (x 200-1720, bottom y 930, clear of the credit rows). A phrase never straddles a scene cut.
  - TYPE for 1080 px of height: on the face small words Inter 500 74 px and the big word Oswald
    700 caps <= 164 px (over scenes 58 / 140 px), labels <= 104 px (a long one stacks in the column),
    credits Inter 500 23 px (pages keep the house sizes: 78 / 210 / 96 px fit a 1080-high page).
  - PRINT <= 1360 x 700 and WINDOW <= 1240 x 680, centred on PRINT_CY 430 (the caption band stays free below);
    FULL = full bleed (16:9 footage / stills); polaroids ride at y 110; page grounds are 1920x1080, falloff centred.
  - ZOOM: the hook push and the punch-ins pivot on the face (median face centre), not on the frame centre.
  - fps from the plate (Reel(fps=24)); waive=("inserts",) drops only the <= 3 inserts-a-minute rule (face >= 65 % stays).
  - credit(): the small credit line bottom-right inside the safe area (on a picture it lives in its scene);
    music(stop=s): the flat bed hard-cuts at s; stem(): a pre-rendered audio element of its own (diegetic music).

    import sys; sys.path.insert(0, "<skill>/recipes/kinetic-doc"); from kdoc169 import *
    K = KineticDoc169(P, fmt="A", fps=24, waive=("inserts",), music={"id": "vastness", "db": -19, "duck": 0, "stop": 44.6})
    K.picture("p1", "assets/x.jpg", a, b, "line", frame="print", credit="Photo: X · CC0 · Wikimedia Commons")
    K.credit("mus", a, b, "Music: ...");  K.stem("fe", "assets/fe.wav", 34.2, 44.6);  K.build(BIG=..., RED=...)

Import this module INSTEAD of kdoc (it sets FACEREEL_FRAME before facereel loads).
"""
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["FACEREEL_FRAME"] = "1920x1080"
sys.path.insert(0, HERE)
import kdoc as KD  # noqa: E402
from kdoc import (KineticDoc, BuildError, SAFE, W, H, LIB, esc, norm, r3, PAL, PRE, EM_SMALL, EM_BIG,  # noqa: E402,F401
                  media_size)

if (W, H) != (1920, 1080):
    raise BuildError("facereel was loaded before kdoc169 set FACEREEL_FRAME: import kdoc169 first")

CAP_SMALL, CAP_BIG, LAB_MAX, CREDIT_PX = 58, 140, 104, 23      # over a scene (the centred band)
COL_SMALL, COL_BIG = 74, 164                 # on the face (the column)
COL_L, COL_R = (96, 760), (1160, 1824)      # caption columns beside the face, at their widest (x0, x1)
COL_MIN = 400                                # a column narrows to clear the face, down to this width
CAP_BOTTOM = 1000                            # the face column's bottom edge (lower third)
SCN = (200, 1720, 930)                       # over a scene: band x0, x1, bottom (credits sit below it)
PRINT_BOX, WINDOW_BOX = (1360, 700), (1240, 680)
KD.PRINT_CY = PRINT_CY = 430
FM = 10                                      # air kept from the face core when picking a column (the guard keeps 9)

CSS169 = f"""
.cap {{ right: auto; }}
.cap.col {{ text-align: left; }} .cap.col.r {{ text-align: right; }}
.cap.scn .csm {{ white-space: nowrap; }}
.cap.col .w.red.blk {{ margin-left: 0; }} .cap.col.r .w.red.blk {{ margin-left: auto; margin-right: 0; }}
.lab {{ right: auto; }}
.track {{ top: 110px; }}
.kcredit {{ position: absolute; right: 96px; text-align: right; font-family: Inter; font-weight: 500; font-size: {CREDIT_PX}px;
  line-height: 30px; color: rgba(244,243,239,.78); text-shadow: 0 1px 3px rgba(0,0,0,.8), 0 2px 12px rgba(0,0,0,.6);
  pointer-events: none; z-index: 5; }}
.page .kcredit {{ color: rgba(17,17,17,.72); text-shadow: none; }}
"""


class KineticDoc169(KineticDoc):
    def __init__(self, project, fmt="A", waive=(), **kw):
        kw.setdefault("fps", 24)
        self.waive = tuple(waive)
        bad = [x for x in self.waive if x != "inserts"]
        if bad:
            raise BuildError(f"waive {bad}: only 'inserts' (the <= 3 inserts a minute rule) can be waived")
        super().__init__(project, fmt=fmt, **kw)
        self._extra, self.credits = [], []
        if self.fmt == "A":
            fx, fy = self.face_mid()
            self.zoom_x, self.zoom_y = round(fx), round(fy)
        if self.waive:
            self.notes.append("waived: <= 3 inserts a minute (the user asked for pictures); face >= 65 % still holds")

    # ------------------------------------------------------------ the face on screen (push + punches pivot on the face)
    def xf(self, t, box):
        if self.fmt != "A":
            return box
        d, p = self.view(t)
        zx, zy = self.zoom_x, self.zoom_y
        f = lambda x, y: (zx + (x - zx) * d * p, zy + (y - zy) * d * p)
        (l2, t2), (r2, b2) = f(box[0], box[1]), f(box[2], box[3])
        return [l2, t2, r2, b2]

    def _side(self, a, b, need=0):
        """the caption column clear of the face over [a, b]: left (the default), else right"""
        F = [self.face_at(s) for s in self.face if a - 0.1 <= s[0] <= b + 0.1] or [self.face_at(s) for s in self.face]
        x1 = int(min(COL_L[1], min(f[0] for f in F) - FM))
        if x1 - COL_L[0] >= COL_MIN:
            return (COL_L[0], x1), ""
        x0 = int(max(COL_R[0], max(f[2] for f in F) + FM) + 1)
        if COL_R[1] - x0 >= COL_MIN:
            return (x0, COL_R[1]), " r"
        raise BuildError(f"no caption column clear of the face at {a:.2f}-{b:.2f} s")

    def _cap_top(self):
        return CAP_BOTTOM - 200 if self.fmt == "A" else SCN[2] - 200

    # ------------------------------------------------------------ baked looks
    def _ground(self, kind):
        """a page ground, 1920x1080: grey or warm paper, radial falloff centred on the frame + grain"""
        c, e = {"grey": ((221, 221, 221), (161, 161, 161)), "paper": ((230, 225, 214), (169, 164, 155)),
                "type": ((230, 225, 214), (169, 164, 155)), "dark": ((46, 46, 46), (12, 12, 12))}[kind]
        f = "min(1,pow(hypot((X-960)/1140,(Y-540)/640),1.7))"
        expr = ":".join(f"{ch}='{c[k]}-{c[k] - e[k]}*{f}'" for k, ch in enumerate("rgb"))
        def make(_i, o):
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={W}x{H}:d=1", "-vf",
                            f"format=rgb24,geq={expr},noise=alls=6:allf=u", "-frames:v", "1", "-q:v", "2", o], check=True)
        return self._kd(__file__, f"ground169-{kind}", "jpg", make)

    def _scene_html(self, sid):
        for i, h in enumerate(self.html):
            if h.startswith(f'<div id="{sid}" class="scene'):
                return i
        raise BuildError(f"no scene {sid!r}")

    # ------------------------------------------------------------ pictures: re-laid for a landscape frame
    def picture(self, pid, src, a, b, line, frame="print", credit=None, **kw):
        x, y, w, h = super().picture(pid, src, a, b, line, frame=frame, **kw)
        if frame in ("print", "window"):
            iw, ih = media_size(src if os.path.isabs(src) else os.path.join(self.P, src))
            bw, bh = PRINT_BOX if frame == "print" else WINDOW_BOX
            s = min(bw / iw, bh / ih)
            w2, h2 = int(iw * s), int(ih * s)
            x2, y2 = (W - w2) // 2, int(PRINT_CY - h2 / 2)
            i = self._scene_html(pid)
            self.html[i] = (self.html[i].replace(f"left:{x}px;top:{y}px;width:{w}px;height:{h}px",
                                                 f"left:{x2}px;top:{y2}px;width:{w2}px;height:{h2}px")
                            .replace(f"left:{x}px;top:{y + h - 96}px;width:{w}px", f"left:{x2}px;top:{y2 + h2 - 96}px;width:{w2}px"))
            x, y, w, h = x2, y2, w2, h2
        if frame == "full":            # a full-bleed still is ordinary in 16:9: not the hook burst (catalog sig)
            i = self._scene_html(pid)
            self.html[i] = self.html[i].replace('data-kd="pic-full"', 'data-kd="pic-full-169"', 1)
        if credit:
            self.credit(pid + "-cr", a, b, credit, host=pid)
        return (x, y, w, h)

    def credit(self, cid, a, b, text, host=None, row=0, maxw=None):
        """one small credit line, bottom-right in the safe area: inside a scene (host) or over the face (guarded)"""
        self._id(cid)
        maxw = maxw or (1000 if host else 460)
        est = len(text) * 0.54 * CREDIT_PX
        lines = max(1, math.ceil(est / maxw))
        wid, hgt = int(min(maxw, est)) + 8, lines * 30
        bottom = (H - SAFE["bottom"]) + row * 36
        div = f'<div class="kcredit" id="{cid}" style="bottom:{bottom}px;max-width:{maxw}px">{esc(text)}</div>'
        if host:
            i = self._scene_html(host)
            self.html[i] = self.html[i][:-len("</div>")] + div + "</div>"
        else:
            self.html.append(div)
            self.st(f"#{cid}", {"autoAlpha": 0}, 0)
            self.st(f"#{cid}", {"autoAlpha": 1}, a)
            if b < self.T - 0.02:
                self.st(f"#{cid}", {"autoAlpha": 0}, b)
            if self.fmt == "A":
                self.guard(f"credit {cid}", (W - 96 - wid, H - bottom - hgt, wid, hgt), a, b)
        self.credits.append((r3(a), r3(b), text))

    # ------------------------------------------------------------ labels: in the face column, or centred over a scene
    def label(self, lid, a, b, text, at=None, sub=None, sub_at=None, y=None, host=None, dim=True, caps=None):
        self._id(lid)
        at = a if at is None else at
        if host or self.fmt != "A":
            (x0, x1), r, bottom, align = (SCN[0], SCN[1]), "", H - SCN[2], "center"
        else:
            (x0, x1), r = self._side(at, b)
            bottom, align = H - CAP_BOTTOM, ("flex-end" if r else "flex-start")
        cw = x1 - x0
        fs = int(min(LAB_MAX, (cw - 68) / max(1, EM_BIG * max(len(x) for x in text.split()))))     # long labels stack
        ln = max(1, math.ceil(EM_BIG * len(text) * fs / (cw - 68)))
        h = ln * fs + 40 + (66 if sub else 0)
        sfs = int(min(42, (cw - 52) / max(1, EM_SMALL * len(sub)))) if sub else 42
        pos = f"top:{y}px" if y is not None else f"bottom:{bottom}px"
        if self.fmt == "A" and not host:
            self.guard(f"label {lid} «{text}»", (x0, H - bottom - h if y is None else y, cw, h), at, b)
        sub_html = f'<div class="lsub" id="{lid}-sub" style="font-size:{sfs}px"><span>{esc(sub)}</span></div>' if sub else ""
        self.html.append(f'<div class="lab" id="{lid}" data-kd="label" style="left:{x0}px;width:{cw}px;{pos};align-items:{align}">'
                         f'<div class="lbox" id="{lid}-box" style="font-size:{fs}px"><span>{esc(text)}</span></div>{sub_html}</div>')
        self.st(f"#{lid}", {"autoAlpha": 0}, 0)
        self.st(f"#{lid}", {"autoAlpha": 1}, at)
        if b < self.T - 0.02:
            self.st(f"#{lid}", {"autoAlpha": 0}, b)
        self.ft(f"#{lid}-box", {"clipPath": "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": 0.5, "ease": "power3.out"}, at)
        if sub:
            sa = sub_at if sub_at is not None else at + 0.45
            self.ft(f"#{lid}-sub", {"clipPath": "inset(0% 100% 0% 0%)"}, {"clipPath": "inset(0% 0% 0% 0%)", "duration": 0.4, "ease": "power2.inOut"}, sa)
        if host and dim:
            self.ft(f"#{host} .dim", {"opacity": 0}, {"opacity": 0.42, "duration": 0.4, "ease": "power1.out"}, at)
        if caps is None:
            caps = False                      # the label stands where the caption block stands
        if not caps:
            self.capoff.append((at, b))
        self.labels.append({"id": lid, "a": r3(at), "b": r3(b), "text": text, "sub": sub})
        self.sound("send-swoosh", at - 0.02, f"label {lid}", db=-8)
        self.beat(lid, "label", at, b, text)

    # ------------------------------------------------------------ captions: the face column / the scene band
    def hold_phrase(self, at):
        """from `at` on, a caption block is not broken after its big word: it runs to its full stop and holds (the payoff:
        "There was actually / NO ONE / over there." stays up together instead of NO ONE flashing for a few frames)"""
        self._hold_from = at

    def captions(self, BIG=(), RED=(), SERIF=()):
        if self._effects:
            raise BuildError("erase() is not ported to 16:9 yet")
        ws = self.words
        seen = {}
        for w in ws:
            seen[w["n2"]] = seen.get(w["n2"], 0) + 1
            w["occ"] = seen[w["n2"]]
        def matcher(S):
            any_, one = set(), set()
            for x in S:
                m = re.match(r"^(.+?)#(\d+)$", x)
                (one.add((norm(m.group(1)), int(m.group(2)))) if m else any_.add(norm(x)))
            return lambda w: w["n2"] in any_ or w["n"] in any_ or (w["n2"], w["occ"]) in one
        isbig, isred, isser = matcher(BIG), matcher(RED), matcher(SERIF)
        hide = list(self.capoff) + list(self.nocap)
        hidden = lambda t: any(a - 0.05 <= t < b for a, b in hide)
        starts = sorted(a for a, b in hide)
        cuts = sorted({s[0] for s in self.scenes} | {s[1] for s in self.scenes})
        endp = lambda w: w["raw"][-1] in ".,?!:;»–"
        def brk(cur, nxw):
            last = cur[-1]
            if nxw is None or nxw["s"] - last["e"] > 0.6 or any(last["s"] < c <= nxw["s"] + 0.06 for c in cuts):
                return True
            hf = getattr(self, "_hold_from", None)
            if hf is not None and cur[0]["s"] >= hf - 0.05:
                return endp(last)                              # hold_phrase(): one block to the full stop
            if endp(last):
                return True
            if isser(last) and isser(nxw):
                return False                                   # a title in the serif stays on one line
            bigs = [x for x in cur if isbig(x)]
            if isbig(last):
                return not (isbig(nxw) and len(bigs) == 1)
            n = sum(len(x["text"]) + 1 for x in cur if not isbig(x))
            if isbig(nxw):
                return n > 26 or bool(bigs)
            nl = len(nxw["text"])
            if endp(nxw) and n + nl <= 26 and len(cur) < 5:
                return False
            if len(cur) >= 4 or n + nl > 22:
                return not (last["text"] in PRE and n + nl <= 30)
            return False
        chunks, cur = [], []
        for i, w in enumerate(ws):
            if hidden(w["s"]):
                if cur:
                    chunks.append(cur)
                    cur = []
                continue
            cur.append(w)
            nxw = ws[i + 1] if i + 1 < len(ws) and not hidden(ws[i + 1]["s"]) else None
            if brk(cur, nxw):
                chunks.append(cur)
                cur = []
        if cur:
            chunks.append(cur)
        out, self.caps = [], []
        for ci, ch in enumerate(chunks):
            a = max(0.0, ch[0]["s"] - 0.02)
            nxt = chunks[ci + 1][0]["s"] - 0.02 if ci + 1 < len(chunks) else ch[-1]["e"] + 0.8
            b = min(nxt, ch[-1]["e"] + 0.5, self.T)
            b = min([b] + [h - 0.01 for h in starts if h > a] + [c - 0.01 for c in cuts if c > a + 0.02])
            hf = getattr(self, "_hold_from", None)
            if hf is not None and ch[0]["s"] >= hf - 0.05 and ci + 1 == len(chunks):
                b = self.T                                     # hold_phrase(): the last block stays up to the hard end
            scn = any(s[0] - 0.08 <= ch[0]["s"] < s[1] - 0.02 for s in self.scenes) or self.fmt != "A"
            if scn:
                (x0, x1), r = (SCN[0], SCN[1]), ""
            else:
                (x0, x1), r = self._side(a, b)
            cw = x1 - x0
            big = [w for w in ch if isbig(w)]
            small = [w for w in ch if not isbig(w)]
            stxt = " ".join(x["text"] for x in small)
            if scn:
                sfs, sl = int(min(CAP_SMALL, cw / max(1, EM_SMALL * len(stxt)))), 1
            else:
                sfs = int(min(COL_SMALL, 2 * cw * 0.96 / max(1, EM_SMALL * len(stxt))))
                sl = max(1, math.ceil(EM_SMALL * len(stxt) * sfs / (cw * 0.96)))
            spans_s, spans_b = [], []
            for k, w in enumerate(ch):
                wid = f"c{ci}w{k}"
                cls = "w" + (" red" if isred(w) else "") + (" serif" if isser(w) else "")
                if isbig(w):
                    self.marks.append(r3(w["s"]))      # a heavy word landing is a visual event (pace)
                    spans_b.append(f'<span id="{wid}" class="{cls}">{esc(w["text"].upper())}</span>')
                else:
                    spans_s.append(f'<span id="{wid}" class="{cls}">{esc(w["text"])}</span>')
                self.st(f"#{wid}", {"autoAlpha": 0}, 0)
                self.st(f"#{wid}", {"autoAlpha": 1}, r3(max(a, w["s"] - 0.02)))
            small_html = f'<div class="csm" style="font-size:{sfs}px">{" ".join(spans_s)}</div>' if spans_s else ""
            bline = " ".join(x["text"] for x in big)
            bfs = int(min(CAP_BIG if scn else COL_BIG, cw / max(1, EM_BIG * len(bline))))
            stack = len(big) > 1 and bfs < 90
            if stack:
                bfs = int(min(110, cw / max(1, EM_BIG * max(len(x["text"]) for x in big))))
                spans_b = [x.replace('class="w', 'class="w blk', 1) for x in spans_b]
            big_html = f'<div class="cbig" style="font-size:{bfs}px">{" ".join(spans_b)}</div>' if spans_b else ""
            ink = " ink" if any(la - 0.01 <= a < lb for la, lb in self.light) else ""
            bot = SCN[2] if scn else CAP_BOTTOM
            out.append(f'<div id="c{ci}" class="cap{" scn" if scn else " col"}{r}{ink}" '
                       f'style="left:{x0}px;width:{cw}px;bottom:{H - bot}px">{small_html}{big_html}</div>')
            hgt = (int(sfs * 1.15 * sl) + 8 if spans_s else 0) + ((bfs * (2 if stack else 1) + 14) if spans_b else 0)
            if self.fmt == "A" and not scn:
                self.guard(f"caption «{' '.join(x['text'] for x in ch)}»", (x0, bot - hgt, cw, hgt), a, b)
            if bot - hgt < SAFE["top"]:
                raise BuildError(f"caption c{ci} runs above the safe area")
            self.st(f"#c{ci}", {"autoAlpha": 0}, 0)
            self.st(f"#c{ci}", {"autoAlpha": 1}, r3(a))
            self.st(f"#c{ci}", {"autoAlpha": 0}, r3(max(b, a + 0.15)))
            self.caps.append((r3(a), r3(b), " ".join(x["text"] for x in ch)))
        return "".join(out)

    # ------------------------------------------------------------ sound
    def _music(self, id, db=-19.0, duck=0.0, start=0.0, fade_in=0.6, fade_out=1.2, stop=None):
        """the house bed; stop=s: it holds flat (no duck) and hard-cuts to silence at s"""
        tag = super()._music(id, db, duck, start, fade_in, fade_out)
        if stop is None:
            return tag
        vol = max(float(v) for v in re.findall(r'"v": ([\d.]+)', tag))
        lane = ('{"version": 1, "lanes": [{"target": "volume", "points": [{"t": 0.0, "v": 0.0}, '
                f'{{"t": {fade_in}, "v": {vol}}}, {{"t": {r3(stop - 0.02)}, "v": {vol}}}, {{"t": {r3(stop)}, "v": 0.0}}]}}]}}')
        self.notes.append(f"music {id}: hard cut to silence at {stop:.2f} s")
        tag = re.sub(r"data-automation='[^']*'", f"data-automation='{lane}'", tag)
        return re.sub(r'data-duration="[\d.]+"', f'data-duration="{stop:.3f}"', tag, count=1)

    def stem(self, aid, src, a, b, vol=1.0, track=21):
        """a pre-rendered audio element of its own (diegetic music), on from a to b"""
        self._id(aid)
        if not os.path.exists(src if os.path.isabs(src) else os.path.join(self.P, src)):
            raise BuildError(f"{aid}: {src} not found")
        self._extra.append(f'<audio id="{aid}" src="{src}" data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                           f'data-track-index="{track}" data-volume="{vol}"></audio>')
        self.notes.append(f"stem {aid}: {src} {a:.2f}-{b:.2f} s")

    def _audio(self):
        return super()._audio() + self._extra

    # ------------------------------------------------------------ pace: what lands on a page and the cut back to the face count
    def page(self, pid, a, b, kind, lines, **kw):
        toks = super().page(pid, a, b, kind, lines, **kw)
        self.marks += [r3(max(a, x[2])) for x in toks if x[3] in ("big", "red")]
        return toks

    def pace(self):
        saved = list(self.marks)
        self.marks += [r3(e) for _, e, *_ in self.scenes if e < self.TV - 0.05]
        try:
            return super().pace()
        finally:
            self.marks = saved

    # ------------------------------------------------------------ checks / page
    def check_budgets(self, extra_cover=()):
        m, errs = super().check_budgets(extra_cover)
        if "inserts" in self.waive:
            errs = [e for e in errs if "inserts a minute" not in e]
        return m, errs

    def build(self, BIG=(), RED=(), SERIF=(), css="", components=True):
        zoom = (f"\n#zoom, #drift {{ transform-origin: {self.zoom_x}px {self.zoom_y}px; }}\n" if self.fmt == "A" else "")
        return super().build(BIG, RED, SERIF, css=CSS169 + zoom + css, components=components)
