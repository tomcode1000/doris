"""Generate the HyperFrames project for the Doris demo from the captured shots,
the narration cue sheet and the subtitles. Run: python video/build_film.py"""

import html
import re
import shutil
from pathlib import Path

V = Path(__file__).resolve().parent
FILM = V / "film"
(FILM / "compositions").mkdir(exist_ok=True)
(FILM / "assets").mkdir(exist_ok=True)
shutil.copy(V / "vo" / "guide-track.mp3", FILM / "assets" / "narration.mp3")

# scene: shot file, start, end, pan in px (0..320), scale from, scale to, transform origin
SCENES = [
    ("01-landing-top", 0.0, 8.0, 0, 1.00, 1.04, "30% 30%"),
    ("02-landing-activity", 8.0, 16.0, 300, 1.00, 1.03, "50% 50%"),
    ("03-landing-addresses", 16.0, 26.0, 120, 1.00, 1.12, "50% 45%"),
    ("04-diary-letter", 26.0, 44.0, 260, 1.05, 1.25, "45% 35%"),
    ("05-case-thread", 44.0, 53.0, 200, 1.00, 1.10, "65% 40%"),
    ("06-case-log", 53.0, 64.0, 160, 1.00, 1.15, "70% 45%"),
    ("07-how-journey", 64.0, 76.0, 120, 1.00, 1.12, "55% 40%"),
    ("08-gh-isolation", 76.0, 88.0, 60, 1.10, 1.45, "35% 40%"),
    ("09-how-keys", 88.0, 102.0, 160, 1.00, 1.10, "50% 40%"),
    ("10-gh-eval", 102.0, 116.0, 200, 1.05, 1.28, "52% 50%"),
    ("11-landing-rules", 116.0, 126.0, 80, 1.00, 1.12, "60% 30%"),
    ("12-landing-addresses", 126.0, 130.4, 40, 1.08, 1.14, "50% 50%"),
    ("13-landing-header", 130.4, 136.0, 0, 1.05, 1.00, "30% 30%"),
]
TOTAL = 136.0


def scene_html(i, shot, start, end, pan, s0, s1, origin):
    sid = f"s{i:02d}"
    dur = round(end - start, 2)
    fade_out = "" if i == len(SCENES) else (
        f'    tl.to("#{sid}-fade", {{ opacity: 0.0, duration: 0.35, ease: "power1.in" }}, {dur - 0.4:.2f});\n')
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: #f6f2e9; }}
    #{sid}-fade {{ position: absolute; inset: 0; }}
    #{sid}-img {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1400px;
                 transform-origin: {origin}; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-shot" class="clip" data-start="0" data-duration="{dur}" data-layout-allow-overflow>
      <div id="{sid}-fade"><img id="{sid}-img" src="assets/shots/{shot}.png" alt=""></div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{sid}-img", {{ y: 0, scale: {s0} }},
              {{ y: -{pan}, scale: {s1}, duration: {dur - 0.05:.2f}, ease: "sine.inOut" }}, 0);
    tl.fromTo("#{sid}-fade", {{ opacity: {1 if i == 1 else 0} }}, {{ opacity: 1, duration: 0.45, ease: "power1.out" }}, 0);
{fade_out}    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def srt_cues():
    text = (V / "vo" / "narration.srt").read_text(encoding="utf-8")
    out = []
    for block in text.strip().split("\n\n"):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", lines[1])
        a = [int(x) for x in m.groups()]
        s = a[0] * 3600 + a[1] * 60 + a[2] + a[3] / 1000
        e = a[4] * 3600 + a[5] * 60 + a[6] + a[7] / 1000
        out.append((s, e, " ".join(lines[2:])))
    return out


def split_lines(text, n=58):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return lines


def captions_html():
    groups, tweens, k = [], [], 0
    for s, e, text in srt_cues():
        speaker = "Doris" if text.startswith("DORIS: ") else ""
        text = text.replace("DORIS: ", "")
        lines = split_lines(text)
        # show at most two lines at a time: split long cues into timed chunks by length
        chunks = [lines[j:j + 2] for j in range(0, len(lines), 2)]
        total_chars = sum(len(" ".join(c)) for c in chunks)
        t = s
        for c in chunks:
            d = (e - s) * len(" ".join(c)) / total_chars
            k += 1
            cid = f"cap{k:02d}"
            who = f'<span class="who">{speaker}</span>' if speaker else ""
            body = "<br>".join(html.escape(x) for x in c)
            groups.append(f'    <div id="{cid}" class="clip cap" data-start="{t:.2f}" '
                          f'data-duration="{max(0.6, d - 0.05):.2f}"><p id="{cid}-t">{who}{body}</p></div>')
            tweens.append(f'    tl.fromTo("#{cid}-t", {{ opacity: 0, y: 8 }}, '
                          f'{{ opacity: 1, y: 0, duration: 0.2, ease: "power2.out" }}, {t:.2f});')
            t += d
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .cap {{ position: absolute; left: 0; right: 0; bottom: 40px; display: flex; justify-content: center; }}
    .cap p {{ margin: 0; max-width: 1340px; padding: 14px 26px; border-radius: 12px;
             background: rgba(31, 39, 34, 0.86); color: #fbf8f1; text-align: center;
             font: 500 30px/1.36 Inter, sans-serif; letter-spacing: -0.005em; }}
    .who {{ display: block; font: 700 18px/1 Inter, sans-serif; letter-spacing: 0.14em;
            text-transform: uppercase; color: #e8b9a8; margin-bottom: 8px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080">
{chr(10).join(groups)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tweens)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""


hosts = []
for i, (shot, start, end, pan, s0, s1, origin) in enumerate(SCENES, 1):
    sid = f"s{i:02d}"
    (FILM / "compositions" / f"{sid}.html").write_text(scene_html(i, shot, start, end, pan, s0, s1, origin),
                                                        encoding="utf-8")
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                 f'data-start="{start}" data-duration="{round(end - start, 2)}" data-track-index="1" '
                 f'data-track-kind="graphics" data-width="1920" data-height="1080"></div>')
(FILM / "compositions" / "captions.html").write_text(captions_html(), encoding="utf-8")

(FILM / "index.html").write_text(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Doris: demo</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style> html, body {{ margin: 0; background: #f6f2e9; }} </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}"
         data-width="1920" data-height="1080">
{chr(10).join(hosts)}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html"
           data-start="0" data-duration="{TOTAL}" data-track-index="2" data-track-kind="captions"
           data-width="1920" data-height="1080" style="z-index: 10"></div>
      <audio id="narration" src="assets/narration.mp3" data-start="0" data-track-index="3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""", encoding="utf-8")
print("scenes:", len(SCENES), "captions built")
