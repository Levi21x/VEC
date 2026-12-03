#!/usr/bin/env bash
# Create a new video project from templates/video-project.
#   scripts/new_video.sh "My Video Title"            -> videos/YYYY-MM-DD_my-video-title/
#   scripts/new_video.sh "My Video Title" custom-slug -> videos/YYYY-MM-DD_custom-slug/
set -euo pipefail
VEC="$(cd "$(dirname "$0")/.." && pwd)"
TITLE="${1:?usage: new_video.sh \"Video title\" [slug]}"
DATE="$(date +%Y-%m-%d)"
BASE="${2:-$(printf '%s' "$TITLE" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g' | cut -c1-50)}"
[ -n "$BASE" ] || BASE="video"
SLUG="${DATE}_${BASE}"
DEST="$VEC/videos/$SLUG"
[ -e "$DEST" ] && { echo "already exists: $DEST" >&2; exit 1; }

cp -R "$VEC/templates/video-project" "$DEST"
find "$DEST" -name .keep -delete
TITLE_ESC=$(printf '%s' "$TITLE" | sed 's/[&|\\]/\\&/g')
find "$DEST" -name '*.md' -print0 | xargs -0 sed -i '' -e "s|{{TITLE}}|$TITLE_ESC|g" -e "s|{{DATE}}|$DATE|g" -e "s|{{SLUG}}|$SLUG|g"

IDX="$VEC/videos/INDEX.md"
[ -f "$IDX" ] || printf '# Video projects\n\n| Created | Project | Title | Status |\n|---|---|---|---|\n' > "$IDX"
printf '| %s | [%s](%s/PROJECT.md) | %s | waiting for footage |\n' "$DATE" "$SLUG" "$SLUG" "$TITLE" >> "$IDX"

echo "$DEST"
echo "Drop raw footage into: $DEST/raw/"
