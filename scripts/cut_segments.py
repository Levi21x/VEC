#!/usr/bin/env python3
"""Cut a clip into a tightened "approved cut" folder from a list of keep-segments.

    cut_segments.py <src.mp4> <cut.json> <out-dir>

cut.json:
  {"fps": 30,
   "segments": [[0.0, 2.1], [2.367, 13.733], ...],      # keep ranges in source seconds (snapped to frames)
   "joins": ["hard", "hard", "dissolve", ...],          # one per join; "dissolve" = 0.2 s picture dissolve, audio hard cut
   "zoom": [1.0, 1.075, 1.0, 1.15],                     # optional, one per segment: punch-in scale (vlog-pacing:
                                                        #   alternate 1.0 / 1.075 on jump cuts, 1.15 for the punchline)
   "zoom_origin": [0.5, 0.35]}                          # optional: the point the zoom keeps still (fraction of w, h;
                                                        #   use the face centre from face_track.py)

Writes  <out>/assets/plate.mp4   the picture only (as shot, no grade), dissolves baked in, exactly as long as the voice
        <out>/assets/voice.wav   the voice, hard cuts with 10 ms anti-click fades
        <out>/build/plan.json    the segments (source frames), joins and the map source->edit seconds
A dissolve borrows 3 frames past each side of the cut from the source, so the cut's length never changes.
Reusable for any video (long or short form). Needs ffmpeg on PATH (env.sh).
"""
import json
import os
import subprocess
import sys

X = 3  # frames borrowed on each side of a dissolve (0.2 s at 30 fps)


def main():
    src, cfg_path, out = sys.argv[1:4]
    cfg = json.load(open(cfg_path))
    fps = cfg.get("fps", 30)
    segs = [(round(a * fps), round(b * fps)) for a, b in cfg["segments"]]
    joins = cfg.get("joins") or ["hard"] * (len(segs) - 1)
    assert len(joins) == len(segs) - 1, "one join per gap between segments"
    zooms = cfg.get("zoom") or [1.0] * len(segs)
    assert len(zooms) == len(segs), "one zoom per segment"
    ox, oy = cfg.get("zoom_origin", [0.5, 0.4])
    os.makedirs(f"{out}/assets", exist_ok=True)
    os.makedirs(f"{out}/build", exist_ok=True)

    if all(j == "hard" for j in joins):
        # Fast path (2026-11-29): with only hard joins, render each piece on its own with an input seek, then join with
        # the concat demuxer. One filter graph with ~80 trims of a 30-min source decoded the whole file per branch and
        # ran ~6x slower than real time. Same outputs and plan.json as the graph path.
        pd = f"{out}/build/pieces"
        os.makedirs(pd, exist_ok=True)
        threads = open(os.path.join(os.environ["GHOST_EDITOR"], "scripts", "X264_THREADS")).read().strip()
        vl, al = [], []
        for i, (a, b) in enumerate(segs):
            z, n = zooms[i], b - a
            zf = "" if abs(z - 1.0) < 1e-6 else (
                f"scale=iw*{z}:ih*{z}:flags=lanczos,crop=iw/{z}:ih/{z}:(iw-iw/{z})*{ox}:(ih-ih/{z})*{oy},")
            vp, ap = f"{pd}/v{i:03d}.mp4", f"{pd}/a{i:03d}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a / fps:.6f}", "-i", src, "-frames:v", str(n),
                            "-vf", f"{zf}setsar=1,fps={fps},format=yuv420p", "-an", "-c:v", "libx264", "-threads", threads,
                            "-preset", "medium", "-crf", "14", "-r", str(fps), "-g", str(fps), "-video_track_timescale",
                            str(fps * 512), vp,
                            "-ss", f"{a / fps:.6f}", "-i", src, "-t", f"{n / fps:.6f}", "-vn", "-af",
                            f"afade=t=in:d=0.01,afade=t=out:st={n / fps - 0.01:.4f}:d=0.01,apad,atrim=0:{n / fps:.6f}",
                            "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", ap], check=True)
            vl.append(f"file '{os.path.abspath(vp)}'")
            al.append(f"file '{os.path.abspath(ap)}'")
            if i % 10 == 9:
                print(f"  {i + 1}/{len(segs)} pieces", flush=True)
        open(f"{pd}/v.txt", "w").write("\n".join(vl) + "\n")
        open(f"{pd}/a.txt", "w").write("\n".join(al) + "\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{pd}/v.txt", "-c", "copy",
                        f"{out}/assets/plate.mp4"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{pd}/a.txt", "-c:a", "pcm_s16le",
                        "-ar", "48000", f"{out}/assets/voice.wav"], check=True)
        total = sum(b - a for a, b in segs)
        edit, t, mp = [], 0, []
        for (a, b) in segs:
            mp.append({"src": [a / fps, b / fps], "edit": [t / fps, (t + b - a) / fps]})
            t += b - a
        json.dump({"fps": fps, "segments_frames": segs, "joins": joins, "zoom": zooms, "map": mp, "length_s": total / fps},
                  open(f"{out}/build/plan.json", "w"), indent=1)
        print(f"{len(segs)} segments (piece path) -> {total / fps:.2f} s  ({out}/assets/plate.mp4, voice.wav)")
        return

    # picture: each segment's frame range, widened by X frames on the sides that dissolve
    vparts, fl = [], []
    for i, (a, b) in enumerate(segs):
        lo = a - (X if i > 0 and joins[i - 1] == "dissolve" else 0)
        hi = b + (X if i < len(segs) - 1 and joins[i] == "dissolve" else 0)
        z = zooms[i]
        zf = "" if abs(z - 1.0) < 1e-6 else (
            f",scale=iw*{z}:ih*{z}:flags=lanczos,crop=iw/{z}:ih/{z}:(iw-iw/{z})*{ox}:(ih-ih/{z})*{oy}")
        vparts.append(f"[0:v]trim=start_frame={lo}:end_frame={hi},setpts=PTS-STARTPTS{zf},settb=1/{fps},fps={fps}[v{i}]")
        fl.append(hi - lo)
    chain, cur, cur_len = [], "v0", fl[0]
    for i in range(1, len(segs)):
        nxt = f"c{i}"
        if joins[i - 1] == "dissolve":
            off = (cur_len - 2 * X) / fps
            chain.append(f"[{cur}][v{i}]xfade=transition=fade:duration={2 * X / fps:.4f}:offset={off:.4f}[{nxt}]")
            cur_len += fl[i] - 2 * X
        else:
            chain.append(f"[{cur}][v{i}]concat=n=2:v=1:a=0,settb=1/{fps}[{nxt}]")
            cur_len += fl[i]
        cur = nxt
    total = sum(b - a for a, b in segs)
    assert cur_len == total, (cur_len, total)

    aparts = [f"[0:a]atrim=start={a / fps:.6f}:end={b / fps:.6f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.01,afade=t=out:st={(b - a) / fps - 0.01:.4f}:d=0.01[a{i}]" for i, (a, b) in enumerate(segs)]
    acat = "".join(f"[a{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[aout]"
    threads = open(os.path.join(os.environ["GHOST_EDITOR"], "scripts", "X264_THREADS")).read().strip()
    fg = ";".join(vparts + chain + aparts + [acat])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", fg,
                    "-map", f"[{cur}]", "-an", "-c:v", "libx264", "-threads", threads, "-preset", "medium", "-crf", "14",
                    "-pix_fmt", "yuv420p", "-r", str(fps), "-g", str(fps), f"{out}/assets/plate.mp4",
                    "-map", "[aout]", "-vn", "-c:a", "pcm_s16le", "-ar", "48000", f"{out}/assets/voice.wav"], check=True)

    edit, t, mp = [], 0, []
    for (a, b) in segs:
        mp.append({"src": [a / fps, b / fps], "edit": [t / fps, (t + b - a) / fps]})
        t += b - a
    json.dump({"fps": fps, "segments_frames": segs, "joins": joins, "zoom": zooms, "map": mp, "length_s": total / fps},
              open(f"{out}/build/plan.json", "w"), indent=1)
    print(f"{len(segs)} segments, {joins.count('dissolve')} dissolves -> {total / fps:.2f} s  ({out}/assets/plate.mp4, voice.wav)")


if __name__ == "__main__":
    main()
