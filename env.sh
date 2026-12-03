# VEC project environment. Everything this workspace needs lives under tools/ — nothing global.
# Loaded automatically into Claude's shell by the SessionStart hook (.claude/settings.json).
# By hand:  source env.sh
# VEC = this folder, wherever it was cloned. The SessionStart hook sets it before this file runs;
# `source env.sh` by hand finds it from this file's own location (bash or zsh).
VEC="${VEC:-$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)}"
export VEC
export GHOST_EDITOR="$VEC/.claude/skills/ghost-editor"   # ghost-editor's $S

# binaries: static ffmpeg/ffprobe, Node 24, the media venv (python3, whisper)
export PATH="$VEC/tools/bin:$VEC/tools/node/bin:$VEC/tools/venvs/media/bin:$PATH"

# python venvs (ghost-editor reads these overrides)
export MEDIA_PY="$VEC/tools/venvs/media/bin/python"
export MLXW_PY="$VEC/tools/venvs/mlxw/bin/python"
export MATTE_VENV="$VEC/tools/venvs/ghost-matte"
export AUDIOQA_VENV="$VEC/tools/venvs/ghost-audioqa"
export CAPTIONS_VENV="$VEC/tools/venvs/ghost-captions"

# caches and model weights stay in the project
export XDG_CACHE_HOME="$VEC/tools/cache"          # whisper, huggingface, torch
export HF_HOME="$VEC/tools/cache/huggingface"
export GHOST_MATTE_CACHE="$VEC/tools/cache/ghost-matte"
export CUTOUT_FX_CACHE="$VEC/tools/cache/ghost-matte"
export GHOST_AUDIOQA_MODELS="$VEC/tools/cache/ghost-audioqa/clearvoice"
export U2NET_HOME="$VEC/tools/cache/rembg"
export npm_config_cache="$VEC/tools/cache/npm"
export UV_PYTHON_INSTALL_DIR="$VEC/tools/python"
export UV_CACHE_DIR="$VEC/tools/cache/uv"

# OpenChatCut (tools/OpenChatCut): projects, media, settings and its skills stay in the project
export OPENCHATCUT_DATA_DIR="$VEC/tools/openchatcut-data"
export OPENCHATCUT_SKILLS_DIR="$VEC/tools/openchatcut-data/skills"

# API keys: one file for the whole project (.secrets/keys.env, gitignored). Exported, never printed.
[ -f "$VEC/.secrets/keys.env" ] && { set -a; . "$VEC/.secrets/keys.env"; set +a; }

# DeepFilterNet (ghost-editor denoise.sh)
export DF_VENV="$VEC/tools/venvs/deepfilter"
# ClearerVoice / modelscope caches stay in the project
export MODELSCOPE_CACHE="$VEC/tools/cache/modelscope"
