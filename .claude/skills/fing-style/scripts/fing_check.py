#!/usr/bin/env python3
"""fing_check.py: measure a FING-style render against the targets measured on the reference channel.

    $MEDIA_PY $FING/scripts/fing_check.py OUT.mp4 [--timeline OUT.timeline.json] [--json report.json]

Measures the file (cuts, shot lengths, darkness, loudness) and reads the renderer's timeline (host share, title time,
black holds, B&W accents, text pops, credits). Prints PASS / WARN / FAIL per rule with the target and the evidence.
Targets come from references/style-bible.md ("Measured numbers"). A WARN is a deliberate-choice check, not a bug.
"""
import argparse
import json
import os
import re
import subprocess

import numpy as np


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--timeline")
ap.add_argument("--json")
a = ap.parse_args()
tl_path = a.timeline or os.path.splitext(a.video)[0] + ".timeline.json"
TL = json.load(open(tl_path)) if os.path.exists(tl_path) else None

dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.video]).stdout)
r = run(["ffmpeg", "-hide_banner", "-i", a.video, "-an", "-vf", "scale=256:-2,scdet=threshold=12:sc_pass=1", "-f", "null", "-"])
cuts = sorted(float(m) for m in re.findall(r"lavfi\.scd\.time:\s*([\d.]+)", r.stderr))
cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.15]
shots = np.diff([0.0] + cuts + [dur])
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vf", "fps=1,scale=160:-2,format=gray", "-f", "rawvideo", "-"],
                     capture_output=True).stdout
VW, VH = map(int, run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                       "-of", "csv=p=0", a.video]).stdout.strip().split(","))
w, h = 160, int(round(VH * 160 / VW / 2) * 2)
fr = np.frombuffer(raw, np.uint8)
fr = fr[: len(fr) // (w * h) * (w * h)].reshape(-1, h, w)
luma = float(np.median(fr.reshape(len(fr), -1).mean(1))) if len(fr) else 0
r = run(["ffmpeg", "-hide_banner", "-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
tail = r.stderr[r.stderr.rfind("Summary:"):]
g = lambda k: float(re.search(k + r":\s*(-?[\d.]+)", tail).group(1)) if re.search(k + r":\s*(-?[\d.]+)", tail) else None
I, LRA, TP = g("I"), g("LRA"), g("Peak")

rows = []


def check(name, ok, val, target, warn_only=False):
    rows.append({"rule": name, "status": "PASS" if ok else ("WARN" if warn_only else "FAIL"), "value": val, "target": target})


cpm = len(cuts) / (dur / 60)
check("cut rate (whole video)", 6.0 <= cpm <= 11.0, f"{cpm:.1f}/min", "6.5-10 cuts/min (FING 6.5-8.2)", True)
h60 = sum(1 for c in cuts if 15 <= c < 60) / 0.75 if dur > 60 else None
if h60 is not None:
    check("cut rate in the hook (15-60 s)", h60 >= 8, f"{h60:.1f}/min", ">= 8/min (FING 8-13.3)", True)
check("median shot length", 3.5 <= float(np.median(shots)) <= 7.5, f"{np.median(shots):.2f} s", "4-7 s", True)
check("overall darkness (median luma)", 15 <= luma <= 42, f"{luma:.1f}/255", "20-35 (FING 22.8-32)", True)
check("loudness", I is not None and -15.0 <= I <= -13.0, f"{I} LUFS", "-14 LUFS +-1")
check("true peak", TP is not None and TP <= -0.9, f"{TP} dBFS", "<= -1 dBTP")
check("loudness range", LRA is not None and LRA <= 8, f"{LRA} LU", "<= 7 LU (FING 2.8-5.3)", True)

if TL:
    sp, ov = TL["spine"], TL["overlays"]
    host = [s for s in sp if s["t"] == "host"]
    pic = [o for o in ov if o["t"] in ("broll", "split", "sting", "counter", "typewriter", "jumpscare")]
    host_t = sum(s["dur"] for s in host)
    covered = 0.0
    for s in host:
        a0, a1 = s["at"], s["at"] + s["dur"]
        for o in pic:
            share = 0.5 if o["t"] == "split" else 1.0
            covered += share * max(0, min(a1, o["at"] + o["dur"]) - max(a0, o["at"]))
    hs = (host_t - covered) / dur
    check("host on screen", 0.35 <= hs <= 0.62, f"{hs:.0%}", "40-55 % of runtime", True)
    first_host = host[0]["at"] if host else None
    check("narration starts early", first_host is not None and first_host <= 3.5, f"{first_host} s", "first words by ~3 s (no greeting)")
    titles = [s for s in sp if s["t"] == "title"]
    check("title card ends the hook", bool(titles) and titles[0]["at"] <= 75, f"{titles[0]['at']:.1f} s" if titles else "none",
          "one title card at ~50-60 s, after the premise")
    check("sting at the start", any(o["t"] == "sting" and o["at"] <= 4 for o in ov), "yes" if any(o["t"] == "sting" for o in ov) else "no",
          "channel sting in the first 4 s", True)
    blacks = [s for s in sp if s["t"] == "black" and s["at"] > 5]
    check("black holds after punchlines", len(blacks) >= max(1, dur / 150), f"{len(blacks)}", ">= 1 per ~2 min (FING 6 in 15 min)", True)
    bw = TL.get("bw_src", [])
    check("B&W host accents", len(bw) >= max(1, dur / 90), f"{len(bw)}", ">= ~1 per minute on shock lines", True)
    # longest stretch of host-only picture with no change (cut, overlay, text, bw)
    events = sorted(set([round(c, 2) for c in cuts] + [o["at"] for o in ov] + [o["at"] + o["dur"] for o in ov]))
    gaps = []
    for s in host:
        ev = [s["at"]] + [e for e in events if s["at"] < e < s["at"] + s["dur"]] + [s["at"] + s["dur"]]
        gaps += [(ev[i], ev[i + 1] - ev[i]) for i in range(len(ev) - 1)]
    lg = max(gaps, key=lambda x: x[1]) if gaps else (0, 0)
    check("no dead host stretch", lg[1] <= 14, f"{lg[1]:.1f} s at {lg[0]:.1f} s", "something changes every <= 12 s (text pop / B&W / cut-away)", True)
    nocredit = [o for o in ov if o["t"] in ("broll", "split") and not o.get("credit")]
    check("every third-party picture credited", not nocredit, f"{len(nocredit)} without credit", "credit on every picture not made by us (CLAUDE.md)")
    end = [s for s in sp if s["t"] == "end"]
    check("short silent end card", bool(end) and end[0]["dur"] <= 8, f"{end[0]['dur']:.1f} s" if end else "none", "'a true story.' tag, <= 8 s, no long outro", True)

w1 = max(len(x["rule"]) for x in rows)
for x in rows:
    print(f"{x['status']:4s}  {x['rule']:{w1}s}  {str(x['value']):>22s}   target: {x['target']}")
n = {s: sum(1 for x in rows if x["status"] == s) for s in ("PASS", "WARN", "FAIL")}
print(f"\n{n['PASS']} pass, {n['WARN']} warn, {n['FAIL']} fail   ({len(cuts)} cuts in {dur:.1f} s)")
if a.json:
    json.dump({"rows": rows, "cuts": cuts, "duration": dur}, open(a.json, "w"), indent=1)
