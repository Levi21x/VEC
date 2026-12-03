# Where each project skill came from

Installed 2026-11-26. Local patches are listed under each source. To update: re-clone the source, re-copy, re-apply patches.

- ghost-editor @ d71bdb6
- claude-skills @ 9d281db
- video-editor-skills @ 6709678
- OpenChatCut @ f96502a

## What came from where
| Skill | Source | Track |
|---|---|---|
| ghost-editor | kurbaitaev/ghost-editor (whole repo) | short-form |
| edit-video, rough-cut, vlog-pacing, broll, captions, voice-and-audio, music-and-sound, motion-overlays, youtube-export, video-editor-setup, resolve-scripting, figma-roundtrip | appariciojunior/video-editor-skills (CC BY-NC 4.0, personal use) | long-form |
| long-form-content-frameworks | rampstackco/claude-skills (one skill only) | long-form structure |
| openchatcut | 0xsline/OpenChatCut `skills/openchatcut` (app source in tools/OpenChatCut, AGPL) | timeline editor |
| new-video | written for VEC | both |

## Local patches
- ghost-editor: every `~/.claude/skills/ghost-editor`, `~/.claude/agents/`, `~/.venvs/`, `~/.cache/` path rewritten to
  the project (`.claude/skills/ghost-editor`, `.claude/agents/`, `tools/venvs/`, `tools/cache/`). VEC banner in SKILL.md.
  `templates/agents/reel-helper.md` copied to `.claude/agents/`. Library restored with `--licensed-only` (no meme rips).
- edit-video, video-editor-setup, resolve-scripting: VEC override banner (no Resolve; layout per CLAUDE.md).
- openchatcut: references/getting-started.md notes the project `.mcp.json` and the connect script.
- tools/OpenChatCut: `git init` (its dev launcher needs a checkout), `.env.local` with AGENT_IMPORT_ROOTS=videos/.
- ghost-editor `.env`: now a symlink to the project's single key file `.secrets/keys.env`. The 5 regex readers of
  `GEMINI_API_KEY` (broll_vision, own_footage, image_sources, allframes_qa, doctor.sh) use `[ \t]*` instead of `\s*`, so an
  empty `KEY=` line no longer swallows the next line; doctor.sh needs `KEY=<something>` to call a key "set".
- ghost-editor 16:9 (2026-11-26): `scripts/lib/facereel.py` reads the frame from `FACEREEL_FRAME` (default 1080x1920;
  landscape gets a 5 % title-safe SAFE); `recipes/swiss-grid/swissgrid.py` reads its house from `SWISS_HOUSE`; NEW
  `recipes/swiss-grid/house-16x9.json` + `swissgrid169.py` (Grid169: page column left, plate slid right, sideways cards).
  9:16 behaviour is unchanged when the env vars are unset.
- ghost-editor Gemini models (2026-11-26): Google retired gemini-2.5-*. In scripts/recipes: 2.5-flash → 3.5-flash-lite,
  2.5-pro → 3.5-flash, 2.5-flash-image → 3.1-flash-image (image generation needs a paid tier; the user's browser route
  via ChatGPT / Gemini web is the alternative, CLAUDE.md).
- ghost-editor Kinetic doc 16:9 (2026-11-28): NEW `recipes/kinetic-doc/kdoc169.py` (KineticDoc169; face-column captions,
  landscape prints / windows / pages, credit(), stem(), music(stop=), waive=, hold_phrase()). kdoc.py untouched.
- ghost-editor Product page 16:9 (2026-11-26): NEW `recipes/product-page/productpage169.py` + `house-16x9.json`.

## fing-style (written for VEC, 2026-11-28)
Style skill for host-led horror documentaries, derived from measuring 4 videos of the YouTube channel FING
(research in `research/fing/`, rule-by-rule evidence in `fing-style/references/evidence.md`). Contains no FING
assets. Own code: `scripts/fing_render.py` (edit.json -> mp4: spine, picture overlays, text, audio, mux),
`scripts/fing_check.py` (QA vs measured targets). Fonts: OFL static instances of fonts already in ghost-editor.
Uses ghost-editor's `scripts/matte.py` (room relight) and `library/sfx/` (auto SFX).

## Remotion skills (installed 2026-11-28)
- remotion-dev/skills @ a3f4098: the 14 `skills/*` folders copied
  unchanged into `.claude/skills/remotion-*` (reviewed: instructions only; optional map providers mention API-key
  placeholders, not used). Engine: `tools/remotion/` (npm, Remotion 4.0.547, project-local node_modules + headless
  Chrome; smoke test `out/smoketest.mp4`). Licence: Remotion licence (free for individuals / small teams).

## video-skills-library (written for VEC, 2026-11-28)
- Index: zhuyansen/awesome-claude-video-skills @ 84eb135 in `tools/vendor/`; its 546 "safe" repos mirrored
  read-only in `tools/vendor/video-skills/` by `tools/vendor/clone_library.sh`; catalogue by `build_catalog.py`.
  Not installed; adopted one at a time per the skill's review steps.
