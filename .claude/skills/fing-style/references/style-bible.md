# Style bible: the FING look, measured

Reference stills (FING's frames, for comparison only, never reuse in an edit):
`research/fing/analysis/<id>/frames/` (gXK5WodOEXE = newest, the best reference; d2HeIohvRsk; E5c-YCoYqIM; pSfqOHgb5BI = 2021).

## Measured numbers (4 videos)
| metric | viral 2021 | Jiang (newest) | Rotten.com | Marcin | target for us |
|---|---|---|---|---|---|
| length | 15:07 | 15:24 | 16:12 | 15:12 | 12-16 min |
| frame | 1920x1080 50p | 1920x960 24p | 1920x960 24p | 1920x960 24p | **1920x960 (2:1), 24 fps** |
| cuts/min overall | 7.4 | 8.2 | 6.5 | 7.5 | 6.5-9 |
| cuts/min 15-60 s | 1.3 | 10.7 | 8.0 | 13.3 | 8-13 |
| cuts/min last 15 % | 6.6 | 4.8 | 3.3 | 7.0 | 3-5 (held climax) |
| median shot | 4.2 s | 4.8 s | 7.0 s | 5.5 s | 4-7 s |
| host on screen | ~53 % | ~44 % | ~45 % | ~46 % | 40-55 % |
| median luma (0-255) | 32 | 29.8 | 22.8 | 30.7 | 20-35 |
| near-B&W frames | 25 % | 17 % | 25 % | 12 % | 12-25 % |
| frames with strong red | 3 % | 42 % | 6 % | 41 % | red set wash -> high |
| narration wpm | 158 | 208 | 193 | 194 | 160-210 |
| first word | 0.2 s* | 3.3 s | 1.9 s | 2.8 s | <= 3.5 s |
| title card at | none | 55.5 s | 50.5 s | 78 s | 50-60 s |
| integrated loudness | -13.2 | -13.8 | -13.3 | -14.2 | **-14 LUFS** |
| LRA | 5.3 | 2.8 | 3.1 | 3.3 | <= 5 LU |
| true peak | +2.3 | +2.0 | +0.8 | +0.8 | **<= -1 dBTP** (theirs clip) |
*the 2021 video talks under a catalogue card; its first real sentence is at 17 s.

## Host
- **Framing:** medium close-up, mid-chest up, into the lens. Eyes at 33-37 % from the top, headroom near zero (hair
  touches/cut by the frame top), face centre 0.45-0.6 of the width. Two sizes: wide and ~115-125 % tight; alternate at
  every jump cut. One fixed front camera, no second angle.
- **Set:** near-black room (bg ~#060601-#1e0a0b) with ONE saturated crimson/magenta wash on the upper wall behind one
  shoulder (#4b0018-#7a0027), a plant/chair silhouette, no bright practicals. Soft frontal key, warm skin
  (~#9a6c5c-#d2957f). Black tee, glasses optional.
- **Grade:** crushed blacks, warm skin, medium-high contrast, moderate saturation, natural falloff vignette.
- **Treatments:** B&W (hue 0 + contrast) for 1-4 s on shock words, ~1/min, up to ~50 % of host frames in the dark
  second half; host dimmed 70-84 % under stamps/keywords/quotes; split screen (host left 1/2-2/3, evidence right, 3-4 px
  white divider) for "look at this"; occasional 1-2 s double exposure into the subject image; fade/crush to black
  before the title. Never shake, never glitch the host (except into the title card).
- Renderer: `host.room` = `relight` (person matte + crimson wash, for any room) | `darken` (vignette only, for a room
  already dark) | `none`.

## B-roll (non-host ~50 % of runtime)
| type | share | treatment |
|---|---|---|
| subject's own clips / real footage | 25-60 % | vertical -> centred pillar on a blurred, darkened copy of itself; 16:9 real footage as `clip` (own audio) pillarboxed ~78 % width; keep native timecodes; VHS/grain + REC camcorder frame on found-footage clips |
| stock / cinematic | 20-50 % | literal per noun, full-frame, slow push, teal or amber grade, vignette, RGB fringe |
| screenshots, documents, news | 12-25 % | tilted floating card on black with drift (`kind: card`), or full-frame slow pan; red highlight box on the key number |
| AI images | 2-40 % | for scenes with no footage (90s rooms, evidence rooms); same look as stock |
| text on black / counters | ~10 % | year stamps, typewriter thesis word, odometer counter |
**Default look on every B-roll:** `["rgb", "vignette", "grain"]` + push 0.03 (video) / 0.06 (stills).
**Censoring (never plain gore):** `pixelate` | `redtint` / `magenta` on a small dark card | `solarize` + `rgb_heavy` |
withhold with a black hold | stock stand-in (burning car, ICU) | a family statement screenshot. Blur bystanders/chats.

## Text & graphics (renderer `style` names)
| element | look | size / place | timing |
|---|---|---|---|
| brand sting (`sting`) | 2 stacked words, white ultra-condensed, red ink burst behind, glitch blips | ~30 % of height, centre | 2-2.5 s at 0-4 s |
| title card (spine `title`) | UPPERCASE red #de0000 ultra-condensed (Oswald squashed 0.78), dark-red #8b0000 echo copies above/below, glow | cap ~16 % of height, ~45 % width, centre | fades in 0.5 s over the host darkening to ~38 %, holds ~4.5 s, then black |
| date / place stamp (`stamp`) | white light geometric sans (Inter Light), Title Case | ~5 % height, centre, 38 % from top, host dimmed ~68 % | 2.5-4 s, said aloud at the same moment |
| chapter year (`year`) | "year : 1996", white light | ~4.5 % | opens each chapter |
| keyword (`keyword`) | lowercase red #d80000 bold grotesque (Inter ExtraBold), glow + RGB fringe; green #60f800 for money/numbers | ~8.5 % height, centre, host dimmed ~84 % | 1.5-2.5 s, every 4-8 s in long host takes |
| quote (`quote`) | white bold in curly quotes, shadow | ~4.5 % | 2-3 s |
| scariest line (`slam`) | title font, red, echo, over a red-tinted dim frame | ~17 % | 1.2-2 s, then black |
| name tag (`name`) | white bold + shadow, red sub-line | ~4 %, beside the face | first appearance of a real person |
| subtitle (`sub` / clip `subs`) | lowercase bold mono (JetBrains Mono), white; red #be010c for the ominous line; dark outline | ~3.6 %, bottom centre at 92 % | under every foreign-language line |
| real-footage tag (clip `tag`) | white lowercase in a red #a50012 box, top-left | ~2.6 % | while real footage plays |
| credit (`credit`) | small white light text, bottom-left | ~1.9 % | while any third-party picture shows (project rule) |
| counter (`counter`) | odometer numerals on a grey radial gradient, last digit rolling | ~16 % | 2-3 s, repeat as a motif |
| typewriter (`typewriter`) | white condensed + cursor on black, RGB fringe | ~11 % | thesis word, once |
| warning (`warning`) | huge red condensed caps over a dim B&W host | ~24 % | content warning before disturbing material |
| end tag (spine `end`) | lowercase red small, glow, "a true story." | ~3.5 %, centre | 4-7 s on black |
Not used by FING (don't add): lower-third bars, progress bars, chapter headers with boxes, emojis on the host,
camera shake, whip/zoom transitions, light leaks, speed ramps.

## Transitions & accents
| accent | how often | renderer |
|---|---|---|
| hard cut | default (~110-126 per video) | everything |
| black hold 1-3 s after punchlines / before reveals | 6-8 per video | spine `black` (+ `"silence": true` for dead air) |
| B&W switch on the host | ~10-21 per video | top-level `bw` ranges |
| white flash (1 frame or 0.3 s decay) on cuts in the shock section / between chapters | 0-12 | overlay `flash` |
| red/green colour flash on a card | 0-2 | overlay `flash` color red/green |
| 0.3-0.6 s dissolve / double exposure | 0-6 | (not in the renderer: use a short black hold or a hard cut) |
| jump-scare flash 0.5-2.5 s with heavy RGB + grain + hit | 0-3 (made peaks in 2021) | overlay `jumpscare` |
| glitch | only into the title / on screenshots | built into sting; `rgb_heavy` fx |
