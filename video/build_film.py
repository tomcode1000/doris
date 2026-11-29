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
SHOTS = [  # one per narration cue, in order: shot, pan px, scale from, scale to, origin
    ("01-landing-top", 0, 1.0, 1.02, "30% 30%"),
    ("02-landing-activity", 160, 1.0, 1.01, "50% 50%"),
    ("FORWARD", 0, 1.0, 1.0, "50% 50%"),
    ("FAMILY", 0, 1.0, 1.0, "50% 50%"),
    ("04-diary-letter", 160, 1.0, 1.08, "45% 35%"),
    ("05-case-thread", 160, 1.0, 1.04, "65% 40%"),
    ("06-case-log", 160, 1.0, 1.06, "70% 45%"),
    ("07-how-journey", 120, 1.0, 1.05, "55% 40%"),
    ("08-gh-isolation", 60, 1.0, 1.08, "35% 40%"),
    ("09-how-keys", 160, 1.0, 1.04, "50% 40%"),
    ("10-gh-eval", 160, 1.0, 1.08, "52% 50%"),
    ("11-landing-rules", 80, 1.0, 1.05, "60% 30%"),
    ("12-landing-addresses", 40, 1.0, 1.02, "50% 50%"),
    ("13-landing-header", 0, 1.03, 1.0, "30% 30%"),
]


def cue_starts():
    rows = re.findall(r"^\| (\d+) \| \w+ \| (\d+):([\d.]+) \| ([\d.]+)s \|", (V / "vo" / "cues.md").read_text(encoding="utf-8"), re.M)
    return [(int(m) * 60 + float(sec), float(d)) for _, m, sec, d in rows]


_c = cue_starts()
assert len(_c) == len(SHOTS), (len(_c), len(SHOTS))
TOTAL = round(_c[-1][0] + _c[-1][1] + 2.0, 1)
XF = 0.6  # crossfade length
_starts = [0.0] + [round(st - 0.35, 2) for st, _ in _c[1:]]
SCENES = [(shot, _starts[i], (_starts[i + 1] if i + 1 < len(_starts) else TOTAL), pan, s0, s1, o)
          for i, (shot, pan, s0, s1, o) in enumerate(SHOTS)]


def scene_html(i, shot, start, end, pan, s0, s1, origin):
    sid = f"s{i:02d}"
    dur = round(end - start, 2)
    fade_out = "" if True else (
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
    tl.fromTo("#{sid}-fade", {{ opacity: {1 if i == 1 else 0} }}, {{ opacity: 1, duration: 0.6, ease: "sine.inOut" }}, 0);
{fade_out}    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


FAMILY_REASONS = ["Claims an unclaimed inheritance from a late relative",
                  "Asks for bank details and a processing fee",
                  "Requests payment via Apple gift cards, a common scam tactic"]  # case-0001, live


def family_html(i, dur):
    sid = f"s{i:02d}"
    reasons = "".join(f'<li id="{sid}-r{k}">{html.escape(r)}</li>' for k, r in enumerate(FAMILY_REASONS))
    tw = "\n".join(f'    tl.fromTo("#{sid}-r{k}", {{ opacity: 0, x: -10 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power2.out" }}, {1.5 + 0.4 * k});'
                    for k in range(len(FAMILY_REASONS)))
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #efe9dc; font-family: Inter, sans-serif; color: #1f2722; }}
    #{sid}-card {{ position: absolute; left: 260px; top: 40px; width: 1400px; background: #fbf8f1;
                  border: 1px solid #d8d0bf; border-radius: 16px; overflow: hidden; }}
    #{sid}-head {{ padding: 20px 44px; border-bottom: 1px solid #e6dfd0; font-size: 28px; line-height: 1.5; color: #5f675f; }}
    #{sid}-head b {{ color: #1f2722; font-weight: 600; }}
    #{sid}-body {{ padding: 22px 44px 26px; font-size: 30px; line-height: 1.42; }}
    #{sid}-body .big {{ font: 700 40px/1.2 "EB Garamond", serif; color: #8c3b2a; margin: 8px 0 14px; }}
    #{sid}-body ul {{ margin: 0 0 16px; padding-left: 30px; color: #3d463f; }}
    #{sid}-body p {{ margin: 0 0 14px; }}
    #{sid}-sign {{ font: italic 600 30px/1 "EB Garamond", serif; color: #2e4636; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-wrap" class="clip" data-start="0" data-duration="{dur}">
      <div id="{sid}-card">
        <div id="{sid}-head"><b>From:</b> Ask Doris &lt;ask-doris@agentmail.to&gt;<br><b>To:</b> you<br><b>Subject:</b> Re: Fwd: URGENT inheritance</div>
        <div id="{sid}-body">
          <p>Hello,</p>
          <div class="big" id="{sid}-big">Thank you for sending this to me. It IS a SCAM.</div>
          <ul>{reasons}</ul>
          <p id="{sid}-p1">Please do not reply to it, do not click anything in it, and do not send money or any details. You did exactly the right thing by asking.</p>
          <p id="{sid}-p2">I have written back to them myself, from my own address, so they will waste their time on me instead of you. They will never see your address.</p>
          <div id="{sid}-sign">Love, Doris x</div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{sid}-card", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 0.1);
    tl.fromTo("#{sid}-big", {{ opacity: 0, scale: 0.96 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)" }}, 1.2);
{tw}
    tl.fromTo("#{sid}-p1", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 2.6);
    tl.fromTo("#{sid}-p2", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 2.7);
    tl.fromTo("#{sid}-sign", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 4.1);
    tl.to("#{sid}-card", {{ y: -8, duration: {dur - 0.1:.2f}, ease: "none" }}, 0.7);
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""


def forward_html(i, dur):
    sid = f"s{i:02d}"
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #efe9dc; font-family: Inter, sans-serif; color: #1f2722; }}
    #{sid}-card {{ position: absolute; left: 260px; top: 190px; width: 1400px; background: #ffffff;
                  border: 1px solid #d8d0bf; border-radius: 16px; overflow: hidden; }}
    #{sid}-head {{ padding: 20px 44px; border-bottom: 1px solid #e6dfd0; font-size: 28px; line-height: 1.5; color: #5f675f; }}
    #{sid}-head b {{ color: #1f2722; font-weight: 600; }}
    #{sid}-body {{ padding: 22px 44px 28px; font-size: 30px; line-height: 1.42; }}
    #{sid}-note {{ font-size: 34px; margin: 0 0 18px; }}
    #{sid}-fwd {{ border-left: 4px solid #d8d0bf; padding: 6px 0 6px 24px; color: #3d463f; font-size: 28px; }}
    #{sid}-fwd .meta {{ color: #5f675f; font-size: 28px; margin-bottom: 10px; }}
    #{sid}-send {{ position: absolute; right: 44px; bottom: 26px; padding: 12px 26px; border-radius: 999px;
                  background: #2e4636; color: #fff; font: 600 28px/1 Inter, sans-serif; }}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
    <div id="{sid}-wrap" class="clip" data-start="0" data-duration="{dur}">
      <div id="{sid}-card">
        <div id="{sid}-head"><b>From:</b> Mum &lt;mum@example.com&gt;<br><b>To:</b> ask-doris@agentmail.to<br><b>Subject:</b> Fwd: URGENT inheritance</div>
        <div id="{sid}-body">
          <p id="{sid}-note">Doris, is this real? I don't want to get it wrong. x</p>
          <div id="{sid}-fwd">
            <div class="meta">Forwarded message from Barrister James</div>
            Your late relative left you 4.5 million USD. Send your bank details and a 250 USD fee in Apple gift cards.
          </div>
          <div style="height: 70px"></div>
        </div>
        <div id="{sid}-send">Send</div>
      </div>
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{sid}-card", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }}, 0.1);
    tl.fromTo("#{sid}-note", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 0.8);
    tl.fromTo("#{sid}-fwd", {{ opacity: 0, x: -12 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: "power2.out" }}, 0.4);
    tl.fromTo("#{sid}-body", {{ y: 0 }}, {{ y: -10, duration: {max(1.0, dur - 1.6):.2f}, ease: "none" }}, 1.8);
    tl.fromTo("#{sid}-send", {{ scale: 1 }}, {{ scale: 0.92, duration: 0.12, yoyo: true, repeat: 1, ease: "power1.inOut" }}, {max(1.0, dur - 1.4):.2f});
    tl.to("#{sid}-card", {{ y: -14, opacity: 0, duration: 0.45, ease: "power2.in" }}, {max(1.2, dur - 1.0):.2f});
    window.__timelines["{sid}"] = tl;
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
    hs = max(0.0, round(start - (XF if i > 1 else 0), 2))  # host starts early to crossfade
    if shot == "FAMILY":
        body = family_html(i, round(end - hs, 2))
    elif shot == "FORWARD":
        body = forward_html(i, round(end - hs, 2))
    else:
        body = scene_html(i, shot, hs, end, pan, s0, s1, origin)
    (FILM / "compositions" / f"{sid}.html").write_text(body, encoding="utf-8")
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                 f'data-start="{hs}" data-duration="{round(end - hs, 2)}" data-track-index="{1 + (i + 1) % 2}" '
                 f'data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index: {i}"></div>')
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
           data-width="1920" data-height="1080" style="z-index: 100"></div>
      <audio id="narration" src="assets/narration.mp3" data-start="0" data-track-index="3"></audio>
      <!-- "Easy Lemon" by Kevin MacLeod (incompetech.com), CC BY 4.0 -->
      <audio id="music" src="assets/music/EasyLemon.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="4"
             data-volume="0.13" data-fade-in="1.5" data-fade-out="3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""", encoding="utf-8")
print("scenes:", len(SCENES), "captions built")
