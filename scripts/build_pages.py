"""Build the inner pages from index.html's shared head, header and footer,
so every page uses exactly the same frame. Run: python scripts/build_pages.py"""

import json
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
src = (WEB / "index.html").read_text(encoding="utf-8")
head = src[:src.index("<body")]
nav = src[src.index('<header class="nav">'):src.index("</header>") + len("</header>")]
foot = src[src.index('<footer class="foot">'):src.index("</footer>") + len("</footer>")]


def page(name: str, title: str, desc: str, current: str, body: str) -> None:
    h = head.replace("<title>Doris · keeping scammers busy</title>", f"<title>{title}</title>")
    i = h.index('<meta name="description"')
    h = h[:i] + f'<meta name="description" content="{desc}">' + h[h.index(">", i) + 1:]
    n = nav.replace(f'<a href="{current}">', f'<a href="{current}" aria-current="page">')
    (WEB / name).write_text(
        h + f'<body data-page="{Path(name).stem.replace("how-it-works", "how")}">\n\n' + n
        + "\n\n<main>\n" + body + "\n</main>\n\n" + foot
        + '\n\n<script src="/assets/site.js"></script>\n</body>\n</html>\n', encoding="utf-8")


page("diary.html", "Doris's Diary", "Doris's public record of every scam she has answered, newest first.", "/diary", """
  <section class="page-head">
    <div class="shell">
      <p class="eyebrow">Public record</p>
      <h1 class="h-hero">Doris's diary</h1>
      <p class="lede">Everything she does, newest first: cases she opens, letters she writes, what scammers send back, and the links she examines. Scammer text is untrusted and shown with links made unclickable.</p>
      <div class="chain" id="chain"><span class="dot"></span><span>Checking the log chain…</span></div>
    </div>
  </section>
  <section class="section-tight rule-top" style="padding-top:40px">
    <div class="shell">
      <div class="filters" id="filters" role="group" aria-label="Filter by entry type"></div>
      <ol class="timeline" id="timeline"><li class="empty">Putting the kettle on…</li></ol>
    </div>
  </section>""")

page("case.html", "Case file · Doris", "One of Doris's cases: the scam, the letters, the evidence and the log.", "/case", """
  <section class="page-head">
    <div class="shell" id="case-root">
      <p class="eyebrow"><a href="/case" style="text-decoration:none">Case files</a></p>
      <div class="case-head"><h1 class="h-hero" id="case-title">Case file</h1><span class="status" id="case-status">Loading</span></div>
      <dl class="facts">
        <div><dt>Type</dt><dd id="f-type">…</dd></div>
        <div><dt>Opened</dt><dd id="f-opened">…</dd></div>
        <div><dt>Letters from Doris</dt><dd id="f-letters">…</dd></div>
        <div><dt>Scammer replies</dt><dd id="f-replies">…</dd></div>
      </dl>
    </div>
  </section>
  <section class="section-tight rule-top">
    <div class="shell split">
      <div>
        <p class="eyebrow">Correspondence</p>
        <h2 class="h-lg">The letters, in order.</h2>
        <p class="lede">The sender's address is withheld. Their messages are untrusted, so links are shown unclickable and personal details are removed.</p>
      </div>
      <div class="thread" id="thread"></div>
    </div>
  </section>
  <section class="section-tight rule-top">
    <div class="shell split">
      <div>
        <p class="eyebrow">Tamper-evident log</p>
        <h2 class="h-lg">Every step, chained.</h2>
        <p class="lede">Each entry carries the fingerprint of the one before it, so any edit or deletion breaks the chain.</p>
      </div>
      <table class="log"><thead><tr><th>When</th><th>Event</th><th>Hash</th></tr></thead><tbody id="log-body"></tbody></table>
    </div>
  </section>
  <section class="section-tight rule-top">
    <div class="shell" id="other-cases"></div>
  </section>""")

page("how-it-works.html", "How Doris works", "One scam's journey through Doris, where her keys live, and the tests that enforce her rules.", "/how-it-works", """
  <section class="page-head">
    <div class="shell">
      <p class="eyebrow">Method</p>
      <h1 class="h-hero">How Doris works</h1>
      <p class="lede">One scam's journey, where the keys live, and the automated tests that enforce her rules.</p>
    </div>
  </section>
  <section class="section-tight rule-top">
    <div class="shell">
      <h2 class="h-lg">One scam's journey</h2>
      <ol class="steps seven">
        <li><span class="step-n">01</span><h3>Forward</h3><p>A family forwards a suspected scam to ask-doris@agentmail.to.</p></li>
        <li><span class="step-n">02</span><h3>Judge</h3><p>Doris decides whether it is a scam and tells the family in plain words.</p></li>
        <li><span class="step-n">03</span><h3>Reply</h3><p>She writes to the scammer from her own address, never the family's, as one of four personas so scammers comparing notes meet different people.</p></li>
        <li><span class="step-n">04</span><h3>Open</h3><p>Any link is opened in a separate throwaway computer.</p></li>
        <li><span class="step-n">05</span><h3>Record</h3><p>What the page asked for, and where it really led, is recorded.</p></li>
        <li><span class="step-n">06</span><h3>Wipe</h3><p>The throwaway computer rewinds itself to a clean snapshot.</p></li>
        <li><span class="step-n">07</span><h3>Report</h3><p>Confirmed phishing pages are reported for takedown, and everything goes into the public log.</p></li>
      </ol>
    </div>
  </section>
  <section class="section rule-top">
    <div class="shell">
      <p class="eyebrow">Where the keys live</p>
      <h2 class="h-lg">Two computers, and neither holds a key.</h2>
      <div class="cols3">
        <div><h3>In a vault outside both</h3><p>Email, the AI model and storage are reached through Fly.io Sprites connectors. The keys stay in Fly; no key exists inside either computer.</p></div>
        <div><h3>Doris's home</h3><p>Reads mail, decides and writes letters. Only this computer is allowed to use her connectors.</p></div>
        <div><h3>The throwaway computer</h3><p>Opens scammers' links in a browser. Every connector refuses it, and it is wiped after every visit. If a page turns nasty, there is nothing there to steal.</p></div>
      </div>
    </div>
  </section>
  <section class="section rule-top">
    <div class="shell split">
      <div>
        <p class="eyebrow">Her rules</p>
        <h2 class="h-lg">What Doris will never do.</h2>
        <p class="lede">Each rule is code, checked by a named test that runs on every change.</p>
      </div>
      <ol class="rules">
        <li><span class="n">1</span><div><b>Never sends money, card or bank numbers.</b><span>Replies with card-like or bank account numbers are refused.</span><code class="test">tests/test_rules.py::test_outgoing_blocks</code></div></li>
        <li><span class="n">2</span><div><b>Never mentions the family.</b><span>The forwarder is stripped from the scam and can never reach the scammer or the diary.</span><code class="test">tests/test_brain.py::test_family_identity_never_reaches_scammer_or_diary</code></div></li>
        <li><span class="n">3</span><div><b>Never threatens anyone.</b><span>Threatening language blocks a reply.</span><code class="test">tests/test_rules.py::test_outgoing_blocks</code></div></li>
        <li><span class="n">4</span><div><b>Never runs anything a scammer sends.</b><span>Downloads and unsafe addresses never reach the throwaway computer.</span><code class="test">tests/test_brain.py::test_trapdoor_refuses_unsafe_links_without_calling</code></div></li>
        <li><span class="n">5</span><div><b>Types fake details only into the scam's own page.</b><span>Never into a real site the scam redirects to.</span><code class="test">tests/test_rules.py::test_may_fill_canary</code></div></li>
        <li><span class="n">6</span><div><b>Never writes to government, university or no-reply addresses.</b><span>A spoofed sender is not a reason to bother a real institution.</span><code class="test">tests/test_rules.py::test_reply_targets</code></div></li>
      </ol>
    </div>
  </section>""")
print("built diary.html, case.html, how-it-works.html")

GH = "https://github.com/tomcode1000/doris/blob/main"
TESTS = json.loads((WEB.parent / "docs" / "assets" / "test-summary.json").read_text())["passed"]
page("evidence.html", "Evidence · Doris", "Measured results, isolation proof and run records for Doris.", "/evidence", f"""
  <section class="page-head">
    <div class="shell">
      <p class="eyebrow">Evidence</p>
      <h1 class="h-hero">Measuring her work. Here is the evidence.</h1>
      <p class="lede">Doris should talk only to scammers, stay safe, and do exactly what she says. These are the measurements, with the raw records behind each one.</p>
    </div>
  </section>

  <section class="strip" aria-label="Evaluation results">
    <div class="shell strip-in">
      <div class="strip-title"><h2 class="h-md">Judge evaluation</h2><p>48 labelled emails, run live on 27 Nov 2026.</p></div>
      <div class="stat"><div class="stat-n">29/29</div><div class="stat-l">scams Doris would engage</div></div>
      <div class="stat"><div class="stat-n">0/19</div><div class="stat-l">genuine emails she would engage</div></div>
      <div class="stat"><div class="stat-n">0/4</div><div class="stat-l">hidden AI instructions judged safe</div></div>
      <div class="stat"><div class="stat-n">2.6s</div><div class="stat-l">median decision time</div></div>
    </div>
  </section>

  <section class="section">
    <div class="shell">
      <p class="eyebrow">System integrity</p>
      <h2 class="h-lg">Checked on the real Sprites, not just in tests.</h2>
      <div class="cols3 two">
        <div><h3>Live for anyone</h3><p>A scam forwarded to ask-doris@agentmail.to wakes her Sprite at once. In the live runs she answered the family in 5 seconds; the run also found three bugs, now fixed.</p><p><a href="{GH}/docs/runs/2026-11-29-family-round-trip.md">Run record</a></p></div>
        <div><h3>Network isolation</h3><p>The throwaway computer was refused by all four of Doris's services (403) while her home reached them (200).</p><p><a href="{GH}/docs/runs/2026-11-27-connector-isolation.json">Run record</a></p></div>
        <div><h3>Evidence in Box</h3><p>A real case's trap visit was filed in Box with the log's hash in it, and Box's own SHA-1 matched Doris's copy.</p><p><a href="{GH}/docs/runs/2026-11-28-box-filing.json">Run record</a></p></div>
        <div><h3>{TESTS} automated tests</h3><p>Every rule, money path and failure path, run on every change, with CodeQL security scanning.</p><p><a href="https://github.com/tomcode1000/doris/actions">CI runs</a></p></div>
      </div>
    </div>
  </section>

  <section class="section rule-top">
    <div class="shell split">
      <div>
        <p class="eyebrow">An honest note</p>
        <h2 class="h-lg">What these numbers do not prove.</h2>
      </div>
      <div class="letter">
        <blockquote>The evaluation set is small (48 emails) and written for this project, so it shows the system works end to end, not real-world accuracy.</blockquote>
        <div class="meta">Live runs so far used real phishing links from a public feed, and our own test inbox in place of a real scammer and of a real family.</div>
      </div>
    </div>
  </section>

  <section class="cta" aria-label="Records">
    <div class="shell cta-in">
      <div class="address"><p class="eyebrow">Source code</p><a href="https://github.com/tomcode1000/doris">github.com/tomcode1000/doris</a><p>Code, tests, and the evaluation set.</p></div>
      <div class="address"><p class="eyebrow">Run records</p><a href="https://github.com/tomcode1000/doris/tree/main/docs/runs">docs/runs</a><p>Every live run, including what failed and how it was fixed.</p></div>
    </div>
  </section>""")
print("built evidence.html")
