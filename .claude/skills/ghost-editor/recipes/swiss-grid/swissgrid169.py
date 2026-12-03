#!/usr/bin/env python3
"""Swiss Grid 16:9: the VEC port of swissgrid.py for long-form / YouTube (1920x1080, house-16x9.json).

Same house look (Inter only, one signal red, the precise ease, knife cuts, print foley, no music) and the same calls as
swissgrid.Grid; only the frame changes:
  - a FACE WORLD is the plate as shot, slid plate_dx px to the right (no scale, no grade), with the PAGE as a column on the
    left (x < page_right) carrying the column guides of cols 1-5. The page never touches the head (the build fails if it
    would). Text in a face world lives in cols 1-5: x from G.X[0] (96) to RIGHT (802); rows: w.y(row).
  - the HEADER (title, chapter counter, red rule) is the top 184 px of the page column only.
  - a CARD (<= 2.5 s, full screen) wipes sideways out of the page edge to the right edge of the frame, and wipes back into
    the page column when it ends, uncovering the next world. Card text may use all 12 columns: pass maxw (CARD_RIGHT - x).

    import sys; sys.path.insert(0, "<skill>/recipes/swiss-grid"); from swissgrid169 import *
    G = Grid169(P, plate="assets/plate.mp4", faces={"assets/plate.mp4": "build/face.json"}, title="...", chapters=3)
    w = G.face_world("w1", 0.0, 2.3)
    G.text(w, "w1a", "I don't go anywhere", X[0], w.y(1), "face")
    c = G.card("c1", 2.3, 4.6)
    G.numeral(c, "8", bottom=980, at=2.6, x=X[6]); G.counter([(2.3, "01")]); G.build()

Import this module INSTEAD of swissgrid (it sets FACEREEL_FRAME and SWISS_HOUSE before swissgrid / facereel load).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["FACEREEL_FRAME"] = "1920x1080"
os.environ["SWISS_HOUSE"] = os.path.join(HERE, "house-16x9.json")
sys.path.insert(0, HERE)
import swissgrid as SG  # noqa: E402
from swissgrid import (BuildError, E8, E16, FRM, H, PAL, RIGHT, W, X, World, col, esc, fr, norm, r3)  # noqa: E402,F401

PAGE_R = FRM["page_right"]                 # the paper edge of the page column (x)
DX = FRM["plate_dx"]                       # how far the plate slides right in a face world
CARD_RIGHT = FRM["card_right_edge"]        # cards: text may run to here
PAGE_X = X[:FRM["page_cols"]] + [RIGHT]    # the guide lines of the page column
ALL_X = X + [CARD_RIGHT]                   # the guide lines of a full-screen card
HEAD_AIR = 48                              # px the paper edge keeps from the head box


class Grid169(SG.Grid):
    def _guides_html(self, gid, y0, y1, color=None, grow=False, xs=None):
        c = color or PAL["guide"]
        return "".join(f'<div id="{gid}_g{i}" class="ln" style="left:{x}px;top:{y0}px;width:1px;height:{y1 - y0}px;background:{c}"></div>'
                       for i, x in enumerate(xs or PAGE_X))

    # the plate sits DX px to the right while a face world is on screen
    def xf(self, t, box):
        l_, t_, r_, b_ = box
        return [l_ + DX, t_, r_ + DX, b_]

    def _header(self):
        hh = FRM["header_h"]
        kids = [self._guides_html("hd", 0, hh)]
        kids.append(f'<div id="hd_rule" class="ln" style="left:{X[0]}px;top:{FRM["header_rule_y"]}px;width:{RIGHT - X[0]}px;height:2px;background:{PAL["ink"]}"></div>')
        kids.append(f'<div id="hd_sig" class="ln" style="left:0;top:{hh - 4}px;width:{PAGE_R}px;height:4px;background:{PAL["signal"]}"></div>')
        self._hdr = World("hd", 0.0, None, "header", 0)
        self._hdr.kids = kids
        self.bset("#hd_sig", {"scaleX": 0, "transformOrigin": "0% 50%"})
        self.tw("#hd_sig", {"scaleX": 0}, {"scaleX": 1}, 0.0, E8, "none")
        self.sound("pencil-write", 0.0, "the red line strikes under the header (ruling pen)", db=-4, maxlen=0.35, fade=0.1)

    def face_world(self, wid, t0, t1, plate=None, prev_top=None, gap=None):
        """the plate as shot (slid DX right) + the page column on the left (x < PAGE_R) with the guides of cols 1-5"""
        plate = plate or self._plate_rel
        ss = [s for s in self.samples(plate) if t0 - 0.3 <= s[0] <= t1 + 0.3] or self.samples(plate)
        head_l = min(min(s[3] for s in ss), min(SG.FR.head(s)[0] for s in ss)) + DX
        if head_l - HEAD_AIR < PAGE_R:
            raise BuildError(f"{wid}: the head's left edge {head_l:.0f} px (plate slid {DX}) is within {HEAD_AIR} px of the page edge {PAGE_R}")
        w = World(wid, t0, t1, "face", FRM["header_h"], plate)
        w.kids.append(f'<div class="pg" id="{wid}_pg" style="background:{PAL["page"]};clip-path:inset(0px {W - PAGE_R}px 0px 0px)"></div>')
        w.kids.append(self._guides_html(wid, FRM["header_h"], H))
        self.worlds.append(w)
        return w

    def card(self, cid, t0, t1, enter_from=None, exit_up=True, what="poster card", bg=None):
        """a full-screen poster card: the page edge wipes right to the frame edge (an eighth, precise ease, from t0);
        at t1 it wipes back into the page column over the next world. Counts as full screen t0 .. t1 + an eighth."""
        w = World(cid, t0, t1, "card", FRM["header_h"])
        w.enter = fr(t0 + E8)
        w.kids.append(f'<div class="pg" id="{cid}_pg" style="background:{bg or PAL["page"]}"></div>')
        self.worlds.append(w)
        sel = f"#{cid}"
        side = f"inset(0px {W - PAGE_R}px 0px 0px)"
        self.tw(sel, {"clipPath": side}, {"clipPath": "inset(0px 0px 0px 0px)"}, fr(t0), E8)
        if exit_up:
            w.tail = E8
            self.tw(sel, {"clipPath": "inset(0px 0px 0px 0px)"}, {"clipPath": side}, fr(t1), E8)
        self.full_screen(cid, t0, t1 + w.tail, what, cap=SG.BUD["card_max_s"], din=E8, dout=w.tail)
        self.sound("paper-flip", t0, f"{cid}: the page wipes out across the frame into a card", db=-2)
        return w

    def guides(self, w, at, y0=None, y1=H, step=E16 / 2):
        """a card's 12 column guides, growing down from y0 one after another (linear)"""
        y0 = FRM["header_h"] if y0 is None else y0
        w.kids.append(self._guides_html(f"{w.id}gd", y0, y1, xs=ALL_X))
        for i in range(len(ALL_X)):
            sel = f"#{w.id}gd_g{i}"
            self.bset(sel, {"scaleY": 0, "transformOrigin": "50% 0%"})
            self.tw(sel, {"scaleY": 0}, {"scaleY": 1}, fr(at + i * step), E8, "none")

    def text(self, w, tid, phrase, x, base, voice="face", *a, **k):
        if w.kind == "face" and x >= PAGE_R - 24 and not k.get("right"):
            raise BuildError(f"{tid}: x {x} is off the page column (text in a face world stays at x < {RIGHT})")
        return super().text(w, tid, phrase, x, base, voice, *a, **k)

    def _emit(self, w, z):
        if w.kind == "face":   # the plate runs an eighth past t1, under the next card's wipe-in (no black edge)
            self.BODY.append(f'<video id="{w.id}_v" class="clip vid" src="{w.plate}" muted playsinline data-start="{w.t0:.3f}" '
                             f'data-duration="{min(self.T, w.t1 + E8) - w.t0:.3f}" data-media-start="{w.t0:.3f}" data-track-index="{self.trk()}" '
                             f'style="transform:translateX({DX}px)"></video>')
        self.BODY.append(f'<div id="{w.id}" class="clip full" data-start="{w.t0:.3f}" data-duration="{min(self.T, w.t1 + w.tail) - w.t0:.3f}" '
                         f'data-track-index="{self.trk()}" style="z-index:{z};">' + "".join(w.kids) + "</div>")

    def build(self, recipe="swiss-grid 16:9 (VEC port of lemo swiss-motion)", extra=None):
        out = super().build(recipe, extra)
        # the header covers the page column only (super() clips it to the full width)
        p = os.path.join(self.P, "index.html")
        s = open(p).read()
        full = f"clip-path:inset(0px 0px {H - FRM['header_h']}px 0px)"
        if full not in s:
            raise BuildError("header clip not found in index.html (swissgrid.build changed?)")
        open(p, "w").write(s.replace(full, f"clip-path:inset(0px {W - PAGE_R}px {H - FRM['header_h']}px 0px)", 1))
        return out


Grid = Grid169
