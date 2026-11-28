# Demo video: shot list

Narration: `video/vo/guide-track.mp3` (2:14), subtitles `video/vo/narration.srt`,
timings `video/vo/cues.md`. Record the screen at 1920×1080, browser zoom 100%,
one clip per row, then lay the clips under the guide track in CapCut.

| Cue | Starts | Voice | On screen |
|---|---|---|---|
| 01 | 0:00.5 | Narrator | Landing page, top of page, still |
| 02 | 0:08.0 | Narrator | Slow scroll to the portrait and the "current activity" band |
| 03 | 0:16.0 | Narrator | Gmail: forward a scam to ask-doris@agentmail.to, press Send |
| 04 | 0:26.0 | Doris | Diary page: the "Letter sent" entry, zoom slowly on her letter |
| 05 | 0:44.0 | Narrator | Case file page: the correspondence column |
| 06 | 0:53.0 | Narrator | Case file page: the "Untrusted" label, a defanged link, then the log table |
| 07 | 1:04.0 | Narrator | How it works page: the 7-step journey (steps 04–06) |
| 08 | 1:16.0 | Narrator | GitHub: `docs/runs/2026-11-27-connector-isolation.json` (403 vs 200) |
| 09 | 1:28.0 | Narrator | How it works page: "Two computers, and neither holds a key" |
| 10 | 1:42.0 | Narrator | GitHub: `docs/EVAL.md` results table |
| 11 | 1:56.0 | Narrator | Landing page: "What Doris will never do" |
| 12 | 2:06.0 | Doris | Landing page: the two addresses band |
| 13 | 2:10.4 | Narrator | Landing page header, hold 3 seconds |

Regenerate the narration: `node video/make-vo.mjs --force`.
