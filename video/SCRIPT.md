# Demo video: shot list

Narration: `video/vo/guide-track.mp3` (2:24), subtitles `video/vo/narration.srt`,
timings `video/vo/cues.md`. The finished video is built from these cues in `video/film` (HyperFrames);
this table says what is on screen for each line.

| Cue | Starts | Voice | On screen |
|---|---|---|---|
| 01 | 0:00.5 | Narrator | Landing page, top |
| 02 | 0:08.0 | Narrator | Portrait and the "current activity" band |
| 03 | 0:16.0 | Narrator | Mum forwards the scam to ask-doris (email card) |
| 04 | 0:24.0 | Narrator | Doris's real reply to the family (email card) |
| 05 | 0:34.0 | Doris | Diary: her letter to the scammer |
| 06 | 0:52.0 | Narrator | Case file: correspondence (personas mentioned) |
| 07 | 1:03.0 | Narrator | Case file: untrusted label, defanged link, log |
| 08 | 1:14.0 | Narrator | How it works: the journey |
| 09 | 1:26.0 | Narrator | GitHub: connector isolation run (403 vs 200) |
| 10 | 1:38.0 | Narrator | How it works: where the keys live |
| 11 | 1:52.0 | Narrator | GitHub: EVAL.md results |
| 12 | 2:06.0 | Narrator | Landing: what Doris will never do |
| 13 | 2:16.0 | Doris | Landing: the two addresses |
| 14 | 2:20.5 | Narrator | Landing header |

Optional live clip: send a scam from your own Gmail to doris.pemberton@agentmail.to, open
https://doris-home-b62pz.sprites.app/wake, and screen-record her reply arriving (about 30 s).
Insert it in CapCut at 0:51.5, between cue 05 and cue 06.

Regenerate: `node video/make-vo.mjs` (changed lines only), `python video/build_film.py`,
then render from `video/film` with HyperFrames.
