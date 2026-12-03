# edit.json: the plan `fing_render.py` renders

Paths are relative to the edit.json's folder (or absolute). Times: `at` = output seconds, `at_src` = host-plate
seconds (= word timestamps of the cut), `at_word` = a phrase from `words` (+ optional `after_src` to pick a later
occurrence, `offset` seconds). Durations: `dur`, or `until_word` / `until_src`. Prefer `at_word`: it survives spine
changes. Working example: `templates/edit.example.json` (a generic short ghost story; replace every phrase with your own transcript).

```jsonc
{
 "name": "<video title>",
 "frame": [1920, 960], "fps": 24,                      // FING's frame; [1920,1080] for plain 16:9
 "words": "../cut/build/words.cut.json",                // whisper JSON of the PLATE (segments[].words[] or words[])
 "host": {
  "video": "../cut/assets/plate.mp4", "audio": "../cut/assets/voice.wav",
  "room": "relight",                                    // relight (needs matte) | darken | none
  "matte": "../cut/assets/plate-matte.webm",            // $GHOST_EDITOR/scripts/matte.py output, same length as video
  "origin": [0.52, 0.53],                               // face centre (fraction of the source frame)
  "eye": 0.36, "tight": 1.18,                           // eye line in the output; tight size zoom
  "wash_center": [0.78, 0.18], "wash_rgb": [122, 0, 39] // the crimson wall wash (relight)
 },
 "brand": {"sting": ["CHANNEL", "NAME"], "end_tag": "a true story."},
 "spine": [ ... ],     // sequential; the narration lives here
 "bw": [ ... ],        // B&W host ranges
 "overlays": [ ... ],  // picture replacements + text, on top of the spine; narration continues underneath
 "audio": { ... }
}
```

## spine (in order; output time accumulates)
| item | fields | rule it implements |
|---|---|---|
| `{"t":"host","in":s,"out":s,"size":"wide"\|"tight"}` | plate seconds (or phrases: `"in":"So the story"` = phrase start -0.45 s, `"out":"no one over there"` = end +0.5 s) | rule 4-5: split at every jump cut of the plate, alternate wide/tight |
| `{"t":"black","dur":1.5,"silence":true}` | `silence` kills the music too | rule 13: black after punchlines; dead air before the biggest reveal |
| `{"t":"title","text":"the cursed tiktoker","dur":4.5,"bg":{"host_at":53.0}}` or `"bg":{"image":"..."}` | narration pauses; auto hit SFX | rule 3 |
| `{"t":"clip","src":"real.mp4","in":12,"dur":18,"audio":"own","fit":"pillar","tag":"real footage","credit":"...","subs":[[0.5,3.2,"let's see how long i live","red"]]}` | `fit`: pillar (78 %), vertical (blurred fill), contain, cover; `gain_db` | rule 11: real footage with its own audio |
| `{"t":"end","dur":5,"text":"a true story.","size":0.035}` | `size` = fraction of the frame height | rule 15 |

## bw (host only)
`{"at_word":"this girl died","pre":0.15,"hold":0.6}` (the phrase + pre/hold) or `{"from_src":44.2,"to_src":46.8}`.

## overlays
| t | key fields | use |
|---|---|---|
| `sting` | `at` (0.2-1.0), `dur` 2.4 | brand sting over the opening black/host |
| `broll` | `src` (image/video), `at_*`, `dur`, `fit` (auto/cover/vertical/pillar/contain), `kind:"card"` (+`tilt`,`width`), `fx` [rgb, rgb_heavy, vignette, grain, vhs, bw, redtint, magenta, pixelate, solarize, dark, teal, amber, none], `push`, `in` (video start), `speed`, `rec:true`, `tag`, `credit`, `subs` | evidence every 4-8 s (rule 7-8, 12) |
| `split` | `src`, `at_*`, `dur`, `host_share` 0.5, `credit` | host left + evidence right |
| `jumpscare` | like broll, default fx bw+rgb_heavy+grain+vignette, auto hit | 0.5-2.5 s, max 3 per video |
| `counter` | `from`, `to`, `dur` | follower / view milestones |
| `typewriter` | `text`, `dur` | one thesis word on black |
| `text` | `style`: stamp, year, keyword (`color` red/green/white), quote, slam, name (`pos`,`sub`), sub (`color`), warning; `text`, `at_*`, `dur`, `dim`, `size`, `pos` | rules 9-10, 15 |
| `text` style `kword` | `text` (the heavy word, Oswald caps), `small` (Inter line above), `color` white/red (#D63A2F), `pos` left (column beside the face, 27 % wide) / center (low band over a picture), `size` (0.115), `fade` 0.034 = lands in one frame; no dim | the Kinetic-doc heavy word (added 2026-11-29) |
| `flash` | `color` white/red/green, `dur` 0.1-0.35 | accents on shock cuts |
| `dim` | `dim` 0-1, `dur` | darken the host under something |
Picture overlays (`broll`, `split`, `sting`, `jumpscare`, `counter`, `typewriter`) must not overlap each other (the
renderer trims and warns). Text overlays may sit on anything.

## audio
```jsonc
"audio": {
 "music": [{"src": "../../assets/music/bed.mp3", "at": 0.6, "level_db": -11, "fade_in": 2, "fade_out": 3, "in": 0}],
 "duck_db": 3, "clip_duck_db": 8, "voice_comp": true, "auto_sfx": true,
 "sfx": [{"src": "whoosh-cine.wav", "at_word": "and then", "gain_db": -6}],
 "lufs": -14, "true_peak": -1.0
}
```

## Workflow tips
- Build the spine from `work/cut/build/plan.json` (`map[].edit` = plate seconds of each kept segment): one host item
  per segment, alternating wide/tight, a `title` after the hook's last line, `black` after each punchline.
- Draft overlays as a beat table first (time · line · picture), get the user's OK, then write the JSON.
- Re-render only what changed: `--only picture` (B-roll), `--only text`, `--only audio`, `--only mux`.
- `--still <plate s>` renders one graded host frame in seconds: use it to set `origin`, `eye`, `room`.
