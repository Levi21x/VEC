---
name: fing-style
description: A TOOLBOX of techniques measured from the YouTube horror channel FING (@FING., host-led Hindi horror / true-crime docs), to borrow SUBTLY and only where a moment needs it - e.g. a cold open that teases the ending, a date stamp, a 1-3 s black hold after a punchline, real footage with its own audio and a subtitle, censoring instead of gore, a moral question at the end, evidence B-roll cadence, a constant dark music bed. NOT a look to copy wholesale: the user's main style stays the one they approved (ghost-editor Kinetic doc 16:9 for horror). Use when an edit of the user's horror/creepy-story footage needs one of these tools, or when the user asks for "FING style". Has a renderer (edit.json -> mp4) and a QA checker; colour grading is OFF unless the user asks.
---

# FING toolbox: subtle techniques from a host-led horror documentary channel

## How to use this skill (the user's decision, 2026-11-28 - read first)
- **Subtle, when required. Not a FING copy.** Keep the user's approved base style (see CLAUDE.local.md; e.g. ghost-editor
  Kinetic doc 16:9) rather than the full FING look; take single techniques from
  here only where they make a moment work better, and say which ones you used and why in EDIT_LOG.md.
- **No colour grading of any kind until the user says so.** No grade on the host, no room relight/darken, no
  vignette, no B&W switches, no tints (teal/amber/red/magenta), no RGB split/VHS on footage. The renderer enforces
  this: everything colour-related stays off unless edit.json has `"grade": true`, which needs the user's explicit OK
  in chat. (Technical HDR->SDR conversion of phone footage is not grading; keep it neutral.) Where a technique below
  is a colour effect (B&W on shock lines, the crimson room, the B-roll look), skip it or offer it as a question.
- Good candidates to borrow (no colour involved): the cold-open structure, cliffhanger lines, date/place stamps, a
  1-3 s black hold after a punchline, real footage played with its own audio + subtitle + credit, censoring by
  pixelation/withholding, evidence every few seconds in exposition, the moral question at the end, the sound balance
  (constant dark bed, no swells), the title/thumbnail formulas.
- The sections below describe the FULL FING format for reference; treat them as a menu, not a checklist.

Measured from 4 FING videos on 2026-11-28 (the most viral, 7.6 M, plus the 3 newest; evidence in
`references/evidence.md`, raw research in `research/fing/`). **This is a style, not a copy:** never use FING's name,
logo, "FING VIDEO" sting, set, music or clips. The sting and end tag carry the USER's own brand (`brand` in edit.json;
ask for the channel name once and save it in CLAUDE.md "Learned facts").

`$FING = $VEC/.claude/skills/fing-style` · Python: `$MEDIA_PY` · ffmpeg from `env.sh`.

## The format in one paragraph
A host (the user) sits in a near-black room with one crimson wash behind him and tells one dark true story to the lens,
fast and serious. The first ~55 s gives the whole arc away (transgression, proof, death/outcome, the subject's most
chilling line), then a red ultra-condensed title card lands and the story is told from the start. Facts are proved on
screen (date stamps, screenshots, documents, real footage); the host's face carries "what it means". The edit cuts to
literal evidence every 4-8 s during exposition, holds on the host 30-40 s at the emotional peaks, turns him B&W on
shock lines, drops 1-3 s of pure black after each punchline, and lets real footage play with its own audio. Nothing
gory is ever shown plainly. It ends on a moral + a question to the audience, then a silent red "a true story." tag.

## Read before editing
| file | when |
|---|---|
| `references/story-and-script.md` | ALWAYS first: structure templates (case story / countdown / internet history), the hook formula, script devices, retention lessons, the ending, title + thumbnail formulas |
| `references/style-bible.md` | the look: host grade, B-roll treatments, every graphic (font, colour hex, size, position, timing), transitions, measured numbers |
| `references/edit-json.md` | the renderer's plan format, with each style rule mapped to the field that does it |
| `references/sound.md` | narration chain, bed level, ducking, SFX, master |
| `references/filming-guide.md` | give to the user BEFORE they film (set, light, framing, how to talk) |

## Pipeline (one video = `videos/<v>/long-form/`, log every step in EDIT_LOG.md as CLAUDE.md says)
1. **Brief.** Story, the user's angle, channel name for the sting/end tag. Pick the structure template
   (story-and-script.md §1). If the user has only raw talk, build the script order from what they said.
2. **Transcribe + rough cut** with the house tools: MLX Whisper word timestamps, `rough-cut` + `vlog-pacing` (cut false
   starts, apologies, self-talk; see CLAUDE.local.md for the speaker's own notes), `scripts/cut_segments.py` ->
   `work/cut/assets/plate.mp4` + `voice.wav` + `build/words.cut.json`. Clean the voice first (`voice-and-audio`;
   ClearerVoice MossFormer2 works well on phone audio). **Reorder for the cold open:** the hook is built from
   the strongest lines of the story (the ending, the chilling quote), placed first, even if said last.
3. **Room look (ONLY if the user asked for colour work).** HDR phone footage -> SDR first (`zscale ... tonemap=hable`). If the user's room isn't near-black +
   crimson, compute a person matte (`$GHOST_EDITOR/scripts/matte.py plate.mp4 -o plate-matte.webm --stride 2`) and use
   `"room": "relight"`; check one frame: `fing_render.py edit.json --still <host s>`. **Timing:** BiRefNet ran
   ~0.9 inferences/s on this Mac (47 s of 24 fps at stride 2 = 15 min), so a 12-15 min talk needs `--stride 4` and
   ~1.5-2 h: start it in the background right after the rough cut. A room filmed per `filming-guide.md` only needs
   `"room": "darken"` (no matte).
4. **Evidence list** (`broll` skill + CLAUDE.md picture rules): for every noun/claim, the literal picture: the subject's
   real clips/screenshots/documents/news first, then location/stock, then AI images (ChatGPT/Gemini in the browser,
   never claude.ai). Every third-party picture gets a `credit`. Note gore and plan its censor treatment.
5. **Write `work/fing/edit.json`** (start from `templates/edit.example.json`): spine (host pieces alternating
   wide/tight at every jump cut, title card at the end of the hook, black holds after punchlines, real-footage clips,
   end tag), overlays anchored to words (`at_word`), B&W on shock lines, music + SFX. Then show the user the plan as a
   short beat table (time · line · picture) - **approval gate**.
6. **Render:** `$MEDIA_PY $FING/scripts/fing_render.py work/fing/edit.json --out exports/<name>.mp4`
   (stages can be re-run: `--only picture|text|audio|mux`). Writes `<name>.timeline.json` beside the video.
7. **QA:** `$MEDIA_PY $FING/scripts/fing_check.py exports/<name>.mp4` (targets from the reference channel) + a contact
   sheet (1 fps tile) + full-res frames of every text card. Fix FAILs; WARNs are judgement calls - say which you kept.
8. **Preview to the user** (approval gate), then notes -> re-render -> final master (`youtube-export`): 1920x960 (2:1,
   FING's frame) or 1920x1080 if the user wants 16:9, H.264, -14 LUFS, TP <= -1. Write the YouTube title +
   thumbnail brief (story-and-script.md §6) into the log.

## The 15 rules of the full FING format (a menu: pick only what a moment needs; rules 4, 6, 8 and the host look are colour work = off by default)
1. Open on the ending: the whole arc in <= 55 s before the title card; first word ~"Socho..." by 3 s, no greeting.
2. A <= 2.5 s brand sting at 0-4 s (white condensed logo + red burst); narration may start under its tail.
3. Title card closes the hook (~50-60 s): red #de0000 ultra-condensed caps with dark-red echo, over the darkened host,
   ~4.5 s, narration paused, then ~1 s black.
4. Host: MCU, eyes at ~1/3 height, near-zero headroom, near-black room + one crimson wash, warm skin, black tee.
5. Jump cuts alternate wide / ~118 % tight (or hide under a cut-away). No transitions on talking cuts.
6. B&W host on shock lines (~1/min), more B&W as the story darkens; the climax often fully B&W.
7. Literal evidence every 4-8 s in exposition (8-11 cuts/min); hold the host 30-40 s at the emotional peaks.
8. One B-roll look: RGB split, heavy vignette, grain, slow push; vertical clips on a blurred copy of themselves.
9. Every dated event gets a white light stamp ("March 21, 2002" / "year : 1996") said aloud at the same moment.
10. Long host takes are carried by a red keyword pop every 4-8 s (host dimmed hard, one word centred).
11. Real footage plays with its own audio, un-narrated, 10-60 s, pillarboxed ~78 %, subtitled (white; red for the
    ominous line), credited. These are the retention peaks.
12. Gore is never shown plainly: pixelate, red/magenta tint, solarise + RGB split, a small degraded card, or withhold
    it with black.
13. 1-3 s of pure black after every punchline / before every reveal (~every 1.5-2.5 min).
14. Sound: narration always on top, a constant dark bass-heavy bed ~11 dB under it (no swells), hits on sting, title,
    slams; master -14 LUFS, LRA <= ~5.
15. End: moral + "comments mein batana" question (+ bittersweet line), 4-7 s black with "a true story." in small red.
    No spoken subscribe ask, no long outro (retention there is ~0).

## Honest limits
- The renderer covers the whole grammar above, but motion is simple (fades, push-ins, hard cuts): no 3-D tilts in
  motion, no tracked spotlight circles. For a moving red spotlight on CCTV, a tracked blur or a hand-made overlay,
  use OpenChatCut / Premiere via FCPXML.
- `fing_check.py` cut counts come from a scene detector and undercount on very dark footage; the timeline numbers
  (host share, holds, B&W) are exact.
- Fonts are OFL stand-ins (Oswald squashed for the title, Inter, JetBrains Mono): close in shape, not identical.
