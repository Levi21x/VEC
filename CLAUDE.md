# VEC: video editing with Claude

This workspace is a video-editing studio. The user films; Claude ingests, cuts, scores, captions, adds graphics and
renders; **the user makes the taste calls**. Every video is its own project folder with a **long-form** track and a
**short-form** track, and every step is written down in that track's `EDIT_LOG.md`.

## Layout

```
VEC/
  CLAUDE.md                 these rules (shared, in git)
  CLAUDE.local.md           YOUR taste + "Learned facts" (gitignored, never pushed)
  env.sh                    project environment, auto-loaded into Bash by the SessionStart hook
  .claude/skills/           ALL skills for this work: project-local, never global (sources: .claude/skills/SOURCES.md)
  .claude/agents/           reel-helper (ghost-editor's per-reel helper)
  .mcp.json                 OpenChatCut MCP server, this project only (gitignored: holds a token; from .mcp.json.example)
  library/                  shared across videos: config.json (edit defaults), brand/, music/, sfx/, fonts/, luts/
  scripts/                  setup.sh (fresh clone -> tools/), new_video.sh, doctor.sh, openchatcut.sh, connect_openchatcut.sh (+ long-form scripts as we build them)
  templates/video-project/  the skeleton copied for every new video
  tools/                    ffmpeg/ffprobe, Node 24, Python venvs, caches, OpenChatCut, Remotion (tools/remotion/).
                            Never install outside this. tools/vendor/video-skills/ = read-only mirror of 546 video
                            skill repos (skill `video-skills-library`: search it, review, then adopt one at a time)
  research/                 style research on reference channels (research/<channel>/: reports, metrics, frames;
                            gitignored; downloaded reference videos are private analysis copies: never commit or reuse)
  videos/                   gitignored: your projects never go to GitHub
    INDEX.md                every video project, one line each
    YYYY-MM-DD_<slug>/
      PROJECT.md            brief, raw-footage table, deliverables, status
      raw/                  THE USER DROPS FOOTAGE HERE. Read-only for Claude.
      long-form/
        EDIT_LOG.md         every long-form step: Plan before, Done after
        work/               transcripts, keep-lists, cut plans, settings.json, intermediates
        assets/             captions/ graphics/ music/ sfx/ broll/ that Claude makes or fetches
        exports/            previews and final masters
      short-form/
        EDIT_LOG.md         every reel step: Plan before, Done after
        reels/<reel-slug>/  one ghost-editor reel project ($P) per reel
        exports/            finished reels (copied from each $P)
```

## Starting work

- **"New video" / "we're working on a new video":** run `scripts/new_video.sh "<title>"` (the `new-video` skill), fill
  in PROJECT.md's brief with the user, and tell them the exact `raw/` path to drop footage into. Never reuse or
  modify another video's folder.
- **Continuing a video:** find it in `videos/INDEX.md`, read its PROJECT.md and the relevant EDIT_LOG.md
  "Current state" before doing anything.
- **Not sure which video?** List `videos/INDEX.md` and ask.
- Ask **long-form, short-form or both** when the user doesn't say. Raw footage is shared by both tracks.

## Documentation (non-negotiable)

1. Before each step, append a **Plan** entry to the track's EDIT_LOG.md (format in the template). After it, a **Done**
   entry: what was made, exact commands, output paths, and anything the user must check.
2. Keep "Current state" at the top of the log, PROJECT.md's deliverables table and `videos/INDEX.md` status up to date.
3. Decisions the user makes ("cut the intro", "music louder") go in the log in their words, with the date.
4. Nothing is "done" until its output file exists and was checked (ffprobe duration/streams, a contact sheet or frames).

## Long-form track (YouTube-style horizontal edits)

**House style:** if `CLAUDE.local.md` names a base style for a genre, use it. The `fing-style` skill is a toolbox for
horror / creepy-story pieces: borrow single techniques from it where a moment needs them (cold open, black hold, date
stamp, real footage + subtitle, censoring...), never a channel's whole look.

Method skills (from video-editor-skills): `rough-cut` (what to keep), `vlog-pacing` (pauses, pads, jump-cut zoom),
`broll`, `voice-and-audio`, `music-and-sound`, `captions`, `motion-overlays`, `youtube-export`, with `edit-video` as the
overall flow. Use `long-form-content-frameworks` for structure: outlines, scripts, chapter plans, hooks and the
argument of a long piece.

**VEC does not use DaVinci Resolve** (finish by hand in Premiere Pro or CapCut if you have them). So:
- Ignore the Resolve build steps in `edit-video` / `resolve-scripting`. The cut is rendered with **ffmpeg** from the
  keep-list, or built as an editable timeline in **OpenChatCut** (below), or handed to Premiere as an **FCPXML** when
  the user wants to finish by hand.
- Path mapping for those skills: `raw video/` → `videos/<v>/raw/`; `system/videos/<v>/` → `videos/<v>/long-form/work/`;
  `system/config.json` → `library/config.json`; `brand/` → `library/brand/`; `export edited video/` →
  `videos/<v>/long-form/exports/`; `system/scripts/` → `scripts/longform/` (build each small script when first needed,
  as `video-editor-setup` describes, and reuse it for every later video).
- Transcription is **local**: MLX Whisper (`$MLXW_PY`, fast on Apple silicon) or `whisper`, both with word timestamps.
  No paid speech API unless the user asks.
- Decisions are by word index, timing is by script. Never hand-edit generated cut files.

## Short-form track (vertical reels, Shorts, TikToks)

Use **ghost-editor** (`$GHOST_EDITOR`, its SKILL.md). Each reel is its own `$P = videos/<v>/short-form/reels/<reel-slug>/`.
Its approval gates (approval sheet, B-roll picks, preview) are real: stop and wait for the user's yes. Copy each
finished reel into `short-form/exports/`. Reels may be cut from the raw footage or from the long-form master.
Don't use `finals.py deliver` (it writes to an outside library); deliver into `short-form/exports/`.

## OpenChatCut (optional editable timeline)

`scripts/openchatcut.sh` starts it at http://localhost:5199 (data in `tools/openchatcut-data/`, imports allowed from
`videos/`). First time: open the page, then `scripts/connect_openchatcut.sh` and restart Claude Code to get the MCP tools.
Follow the `openchatcut` skill (begin_edit_session → edit → review_edit_session).

## Hard rules

- **Raw footage is read-only.** Never modify, move, rename, re-encode in place or delete anything in `raw/`.
- **Nothing global.** Skills go in `.claude/skills/`, agents in `.claude/agents/`, MCP servers in `.mcp.json`, binaries
  and venvs in `tools/`, caches in `tools/cache/`. No `~/.claude/...`, no `brew`, no `pip install --user`, no
  `npm -g`, no `claude mcp add --scope user`. Python packages: `uv pip install --python $MEDIA_PY <pkg>`.
- If `ffmpeg`/`python3` look wrong, run `source env.sh` (in the project root) first. `scripts/doctor.sh` checks everything.
- **Keys:** every API key lives in ONE file, `.secrets/keys.env` (chmod 600, gitignored). `env.sh` exports it, and
  `.claude/skills/ghost-editor/.env` is a symlink to it. Never print, echo, cat, grep or Read that file; check a key with
  `[ -n "$GEMINI_API_KEY" ]` only. New keys go in there, with a comment saying what uses them.
- Never publish or upload anything. Final files stay in `exports/`. Never `git add -f` anything under `videos/`,
  `research/`, `tools/` or `.secrets/`.
- A step that fails twice: stop and report the exact error.
- Never put back something the user removed. Re-read the current state before each change.

## Learned facts
Personal preferences and lessons from real edits go in **`CLAUDE.local.md`** (create it if missing; it is gitignored,
so each person's taste stays on their own machine). One dated line each; "Always …" from the user goes there.
