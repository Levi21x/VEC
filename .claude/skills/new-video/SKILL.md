---
name: new-video
description: Start a new video project in the VEC workspace. Use when the user says "new video", "we're working on a new video", "start a project for…", or drops footage for a video that has no folder yet. Creates videos/YYYY-MM-DD_<slug>/ with raw/, long-form/ and short-form/ tracks and their EDIT_LOG.md files.
---

# New video project

1. Get a working title from the user (ask only if they gave none; a short descriptive one is fine).
2. Run:
   ```bash
   $VEC/scripts/new_video.sh "<title>"
   ```
   It prints the new folder and adds a line to `videos/INDEX.md`. Never create the folders by hand and never reuse
   another video's folder.
3. Fill in the **Brief** in the new `PROJECT.md` from what the user said: platforms, long-form / short-form / both,
   target lengths, reel style, references. Leave unknowns blank; don't invent them.
4. Tell the user the exact path to drop footage into: `videos/<slug>/raw/`.
5. Once footage is in `raw/`: probe each file (`ffprobe`) and fill PROJECT.md's raw-footage table, then follow
   CLAUDE.md for the track(s) they want, logging every step in that track's `EDIT_LOG.md`.
