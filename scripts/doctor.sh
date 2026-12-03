#!/usr/bin/env bash
# Check the whole VEC toolchain (project-local only). Usage: scripts/doctor.sh
VEC="$(cd "$(dirname "$0")/.." && pwd)"; source "$VEC/env.sh"
ok=0; bad=0
pass() { echo "  ok    $1"; ok=$((ok+1)); }
miss() { echo "  MISS  $1  ->  $2"; bad=$((bad+1)); }
opt()  { echo "  opt   $1"; }
inproj() { case "$(command -v "$1")" in "$VEC"/*) return 0;; *) return 1;; esac; }

echo "VEC toolchain"
inproj ffmpeg  && pass "ffmpeg  $(ffmpeg -version | head -1 | awk '{print $3}')  (tools/bin)" || miss ffmpeg "re-download into tools/bin (README)"
inproj ffprobe && pass "ffprobe (tools/bin)" || miss ffprobe "re-download into tools/bin (README)"
inproj node    && pass "node $(node -v)  (tools/node)" || miss node "re-download Node 24 into tools/node (README)"
inproj python3 && pass "python $(python3 -V | awk '{print $2}')  (tools/venvs/media)" || miss python "uv venv tools/venvs/media (README)"
inproj whisper && pass "whisper (media venv)" || miss whisper "uv pip install --python \$MEDIA_PY openai-whisper"
"$MLXW_PY" -c "import mlx_whisper" 2>/dev/null && pass "mlx-whisper (tools/venvs/mlxw)" || miss mlx-whisper "uv pip install --python \$MLXW_PY mlx-whisper"
inproj yt-dlp  && pass "yt-dlp" || opt "yt-dlp not installed (only for reference reels from a link)"

echo "skills (.claude/skills)"
for s in ghost-editor new-video edit-video rough-cut vlog-pacing broll captions voice-and-audio music-and-sound motion-overlays youtube-export long-form-content-frameworks openchatcut; do
  [ -f "$VEC/.claude/skills/$s/SKILL.md" ] || miss "skill $s" "re-copy (see .claude/skills/SOURCES.md)"; done
pass "project skills present ($(ls -d "$VEC"/.claude/skills/*/ | wc -l | tr -d ' '))"
g=$(grep -rlE '~/\.claude/skills|~/\.venvs/' "$VEC/.claude/skills/ghost-editor/scripts" 2>/dev/null | wc -l | tr -d ' ')
[ "$g" = 0 ] && pass "ghost-editor scripts use project paths only" || miss "ghost-editor has $g scripts with global paths" "re-apply the patch in SOURCES.md"

echo "OpenChatCut"
[ -d "$VEC/tools/OpenChatCut/node_modules" ] && pass "installed (tools/OpenChatCut)" || miss OpenChatCut "cd tools/OpenChatCut && npm install"
curl -s -o /dev/null --max-time 2 http://localhost:5199/ && pass "running at http://localhost:5199" || opt "not running (scripts/openchatcut.sh)"
grep -q 'Bearer [A-Za-z0-9_-]\{43\}' "$VEC/.mcp.json" 2>/dev/null && pass "MCP token in .mcp.json" || opt "MCP not connected yet (open the editor once, then scripts/connect_openchatcut.sh)"

echo "API keys (.secrets/keys.env, values never shown)"
[ -f "$VEC/.secrets/keys.env" ] && pass "keys file present" || miss "keys file" "create .secrets/keys.env (README)"
[ -n "$GEMINI_API_KEY" ] && pass "GEMINI_API_KEY set" || miss "GEMINI_API_KEY empty" "paste it into .secrets/keys.env"
for k in APIFY_TOKEN ELEVENLABS_API_KEY PEXELS_API_KEY PIXABAY_API_KEY UNSPLASH_ACCESS_KEY FREESOUND_API_KEY; do
  [ -n "${!k}" ] && pass "$k set" || opt "$k not set (optional)"; done

echo "ghost-editor's own check"
bash "$VEC/.claude/skills/ghost-editor/scripts/doctor.sh" 2>&1 | grep -E '^  (MISS|ok|opt) .*GEMINI|^[0-9]+ ok' | sed 's/^/  /'

echo; echo "$ok ok, $bad missing"
[ "$bad" -eq 0 ]
