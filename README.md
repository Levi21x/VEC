# VEC: edit videos with Claude

A video-editing studio you run by talking to [Claude Code](https://claude.com/claude-code). You film; Claude
transcribes, cuts, scores, captions, adds graphics and renders. You make the taste calls. Every video gets a
**long-form** (YouTube, 16:9) track and a **short-form** (Reels / Shorts / TikTok, 9:16) track, and every step is
written down in that track's `EDIT_LOG.md`.

Built for **macOS on Apple silicon**. Everything installs inside this folder: no brew, no sudo, nothing global.

## Set up (once, after cloning)

```bash
git clone https://github.com/<owner>/VEC.git && cd VEC
scripts/setup.sh                 # ffmpeg, Node 24, uv, Python venvs, Remotion, media library (~3 GB, 10-20 min)
scripts/setup.sh --openchatcut   # optional: also the OpenChatCut timeline editor
```

Then:

1. Get a free Gemini API key at https://aistudio.google.com/apikey and paste it after `GEMINI_API_KEY=` in
   `.secrets/keys.env`. The other keys in that file are optional. The file is gitignored, so never commit it.
2. Run `scripts/doctor.sh`. Everything required should say `ok`.
3. Open the folder in Claude Code (`claude` in this directory, or the VS Code extension).

## Everyday use

1. **Start a video:** tell Claude *"new video: <title>"*. It creates `videos/YYYY-MM-DD_<slug>/` and gives you the
   `raw/` path.
2. **Drop footage** into that `raw/` folder. Claude never changes it.
3. **Say what you want:** *"long-form edit for YouTube"*, *"3 reels in Clean OS style"*, or both.
4. Claude logs every step in `long-form/EDIT_LOG.md` / `short-form/EDIT_LOG.md`. Outputs land in each track's
   `exports/`.
5. Give notes in plain words ("too choppy", "music louder"). Say *"always …"* and Claude saves it to your own
   `CLAUDE.local.md`.

## What stays private

`videos/`, `research/`, `tools/`, `.secrets/`, `.mcp.json` and `CLAUDE.local.md` are gitignored. Your footage,
edits, keys and personal preferences never leave your machine. `CLAUDE.md` holds the shared studio rules; put your
own taste in `CLAUDE.local.md` (Claude Code reads both).

## What's inside

| | Where |
|---|---|
| Skills: ghost-editor (reels), the video-editor-skills set (long-form method), long-form-content-frameworks, fing-style, Remotion skills, openchatcut, new-video | `.claude/skills/` (sources, patches: `SOURCES.md`) |
| Project rules for Claude | `CLAUDE.md` |
| Environment (auto-loaded into Claude's shell by a SessionStart hook) | `env.sh` |
| Setup, health check, new-video, OpenChatCut helpers | `scripts/` |
| Skeleton copied for every new video | `templates/video-project/` |
| Built by `setup.sh`: ffmpeg, Node, uv, Python venvs (`media`, `mlxw`), Remotion, caches, OpenChatCut | `tools/` |

Optional ghost-editor extras (person cut-out matte, audio QA, noise removal, film LUTs): ask Claude, and it runs
ghost-editor's own `setup_*.sh` scripts into `tools/`.

## OpenChatCut (optional editable timeline)

After `scripts/setup.sh --openchatcut`: run `scripts/openchatcut.sh`, open http://localhost:5199 once, run
`scripts/connect_openchatcut.sh`, then restart Claude Code.

## Licences

Third-party skills keep their own licences (see `.claude/skills/SOURCES.md`): ghost-editor is MIT, the
video-editor-skills set is **CC BY-NC 4.0 (non-commercial use only)**, OpenChatCut is AGPL, and Remotion has its own
licence (free for individuals and small teams). Music and SFX that `setup.sh` downloads come from their own licensed
sources; credit them as each file's notes say.
