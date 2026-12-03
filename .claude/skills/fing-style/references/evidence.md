# Evidence: where every rule comes from

Research run 2026-11-28 (user-approved download of 4 videos at 720p for private analysis). Everything lives in
`research/fing/` (videos in `src/` are never committed or re-uploaded; delete on request):
- `channel_videos.json` (all 251 uploads with views), `meta_<id>.json` (metadata + YouTube "most replayed" heatmap)
- `analysis/<id>/report.md` (full shot-by-shot analysis, 12 sections + a recipe), `metrics.json`, `sound.json`,
  `transcript.txt` (Hindi captions in 10 s blocks with the heatmap), `cuts.txt`, `sheets/` (contact sheets),
  `frames/` (reference stills, named `<sec>_<what>.jpg`)
- `tools/analyze.py` (cuts, colour, faces, loudness, wpm, heatmap, sheets) and `tools/sound.py` (voice/music split).
  Re-run both on any new reference video: `$MEDIA_PY research/fing/tools/analyze.py <id>`.

| id | video | date | views | why chosen |
|---|---|---|---|---|
| pSfqOHgb5BI | REAL VIDEOS FOUND ON THE DARK WEB PART 1 (countdown) | 2021-10-13 | 7.6 M | most viral of 251 |
| gXK5WodOEXE | 16 Lakh Followers Begged Her to Stop... Jiang Xiaorou Case | 2026-11-06 | 2.4 M | newest; the user's link |
| d2HeIohvRsk | DARKEST WEBSITE ON THE SURFACE WEB - ROTTEN DOT COM | 2026-10-19 | 2.5 M | recent |
| E5c-YCoYqIM | He Killed His Housemate, Then Became Him!! - Marcin Stuart Case | 2026-10-25 | 874 K | recent, weakest (lessons) |

## Rule -> evidence (time stamps in the reference videos)
| rule (SKILL.md) | evidence |
|---|---|
| 1 open on the ending | Jiang 0:00-0:55 (death by 0:25, title at 0:55); Marcin's procedural open lost 0.38 -> 0.09 by 0:55 |
| 2 sting | Jiang 1.2-4 s, Rotten 0-2.2 s, Marcin 0-2.5 s, viral 11.7 s |
| 3 title card | Jiang 55.5 s "THE CURSED TIKTOKER" (#de0000 + echo), Rotten 50.5 s, Marcin 78 s (late) |
| 4 host look | all four (frames/*host*); crimson wash #4b0018-#7a0027 in Jiang/Marcin; teal + lamp in 2021 |
| 5 wide/tight alternation | ~115-125 % punch-ins in all four |
| 6 B&W on shock lines | Jiang ~22 % of host frames, ~50 % after 10:00; Marcin ~15 x; Rotten 13:40-15:10 continuous |
| 7 evidence cadence | Jiang 9-11 cuts/min in exposition, 30-37 s host holds at 10:18 / 12:33; Rotten 3.3/min in the climax |
| 8 B-roll look | Jiang (RGB 2-6 px, vignette, grain, VHS on her clips, blurred-fill verticals); Marcin (teal + fringe) |
| 9 stamps | Jiang 8 stamps; Rotten `year : YYYY` per chapter; Marcin red date cards |
| 10 keyword pops | Rotten ~10 x (0:06 "free speech", 1:30, 1:54, 2:34), host dimmed ~20 % |
| 11 real footage | viral: Etika stream 1.00; Jiang: Bloody Mary 0.90, phone call 1.00; Marcin: bodycam 0.54 |
| 12 no plain gore | Rotten: 5 censor kinds at every peak (Diana 1.00); Jiang: stock + family screenshot |
| 13 black holds | Jiang 6 (1.1-3.8 s); Rotten ~8; Marcin ~6 (8:09 before the 1.00 twist) |
| 14 sound | sound.md (bed -5..-18 dB, no swells, dark centroid, -13..-14 LUFS) |
| 15 ending | Jiang "comments mein batana" + 7 s "a true story."; Rotten silent tag; viral 44 s outro at 0.00 |
