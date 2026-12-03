# Sound (measured with ClearerVoice voice/music separation on 3 windows x 4 videos)

| measure | viral 2021 | Jiang | Rotten.com | Marcin | what it means |
|---|---|---|---|---|---|
| music+SFX under speech (dB rel. voice) | -10 / -10 / -12 | -10 / -5 / -15 | -18 / -4 / -13 | -11 / -8 / -7 | bed sits ~5-18 dB under the voice, median ~-10 |
| music+SFX in pauses (dB rel. voice peak) | -12 / -16 / -17 | -13 / -8 / -14 | -16 / -8 / -16 | -14 / -11 / -14 | NO swell in the gaps: the bed is constant |
| bed never silent | yes | yes | yes | yes | the score runs under the whole video (except dead-air holds) |
| bed brightness (centroid) | 130-700 Hz | 57-260 Hz | 160-320 Hz | 160-190 Hz | dark, bass/drone heavy (50-90 % of energy < 150 Hz) |
| SFX hits / min | 11-19 | 2-9 | 2-16 | 3-9 | hits cluster in the hook and the shock sections |
| voice crest factor | 12-13 dB | 11-14 dB | 13-14 dB | 13-15 dB | narration is heavily compressed |
| master | -13.2 LUFS, LRA 5.3 | -13.8, 2.8 | -13.3, 3.1 | -14.2, 3.3 | loud and flat (their peaks clip; ours must not) |
(three numbers = hook / middle / most-replayed window). Data: `research/fing/analysis/<id>/sound.json`.

## Recipe (what `fing_render.py` does; tune in edit.json `audio`)
1. **Voice:** clean first (ClearerVoice MossFormer2 + HP 80 + light de-ess/shelf, see `voice-and-audio`); the renderer
   compresses the narration (`acompressor` 3:1, fast attack) unless `"voice_comp": false`.
2. **Bed:** one dark, slow, bass-heavy drone/ambient track for the whole video (`audio.music[]`, can be split into
   sections with `at`/`to`), level **-11 dB** under the voice's speech level (`level_db`), light **3 dB** duck under
   speech (`duck_db`), extra 8 dB down under real-footage clips (`clip_duck_db`). Fade in 1.5-2 s from the sting.
   Good sources: Mixkit "Piano Horror" (mixkit.co, free licence), `$GHOST_EDITOR/library/music/silent-descent.mp3`, `deep-techno-ambience.mp3`.
   Copy the chosen track into the video's `assets/music/` and add it to CREDITS.md.
3. **SFX (automatic):** sting -> cinematic-deep-boom; title card -> cinematic-cine-hit; `slam` -> impact-1; `flash` ->
   camera-flash; `jumpscare` -> cc0-dark-sting. Add others in `audio.sfx` (`{"src": "whoosh-cine.wav", "at_word": ...,
   "gain_db": -6}`; names from `$GHOST_EDITOR/library/sfx/`). Keep 2-10 hits/min; none on plain cuts.
4. **Dead air:** a spine `black` with `"silence": true` kills the bed for that hold (use once or twice, before the
   biggest reveal).
5. **Master:** two-pass loudnorm to **-14 LUFS, TP -1 dBTP** (YouTube's reference; FING's +2 dBTP peaks clip).
