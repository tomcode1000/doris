# Doris: the grandma scammers can't rob

[![CI](https://github.com/tomcode1000/doris/actions/workflows/ci.yml/badge.svg)](https://github.com/tomcode1000/doris/actions/workflows/ci.yml)
[![CodeQL](https://github.com/tomcode1000/doris/actions/workflows/codeql.yml/badge.svg)](https://github.com/tomcode1000/doris/actions/workflows/codeql.yml)
[![tests](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/tomcode1000/doris/main/docs/assets/test-summary.json)](docs/assets/test-summary.json)
[![live](https://img.shields.io/badge/live-doris--home.sprites.app-2e4636)](https://doris-home-b62pz.sprites.app)
![Fly.io Sprites](https://img.shields.io/badge/Fly.io-Sprites-7c3aed)
![connectors](https://img.shields.io/badge/connectors-AgentMail%20%C2%B7%20DeepSeek%20%C2%B7%20Box%20%C2%B7%20Pinecone-2563eb)

**Doris is live now.** Forward a scam to **ask-doris@agentmail.to** and she replies within a minute ([how to try her](#doris-is-live-try-her)).

**Live site:** https://doris-home-b62pz.sprites.app ([evidence page](https://doris-home-b62pz.sprites.app/evidence)) · **Demo video:** link added at submission ·
Built for [Fly.io Hacksgiving 2026](https://fly.io/hacksgiving/)

Families forward the scam emails their older parents receive to Doris, a fictional
81-year-old run by an AI agent on [Fly.io Sprites](https://fly.io/sprites). She tells
them whether it is a scam, then writes back to the scammer herself, from her own
inbox, slowly and kindly, giving nothing real. Links scammers send are opened in a
second Sprite that is rewound to a clean snapshot after every visit and can reach
none of her services. Everything she does is published in a public, hash-chained diary.

> O2's Daisy (2024) talked to phone scammers. Doris clicks their links, keeps the evidence, and never sends a penny.

## For judges: every claim, with its evidence

| Claim | Evidence |
|---|---|
| A personal agent running on Fly.io Sprites, using Sprites connectors | Two Sprites, `doris-home` and `doris-trap`; five connectors: AgentMail, DeepSeek (custom), Box, Pinecone, and `trap-door` (custom) |
| No API key exists inside either Sprite or in the code | [`doris/gateway.py`](doris/gateway.py) sends no `Authorization` header; tests `test_gateway_builds_url_without_any_auth_header`, `test_no_secrets_in_source` |
| The trap, which visits scam pages, can reach none of Doris's services | Trap gets **403** from AgentMail, Box, DeepSeek and Pinecone; home gets **200**: [run record](docs/runs/2026-11-27-connector-isolation.json) |
| Doris engages only with scams: 29/29 scams, 0/19 genuine emails | [Evaluation](docs/EVAL.md), [raw run](docs/runs/2026-11-27-judge-eval.json) |
| An email that gives orders to the AI is never judged safe: 0/4 | [Evaluation](docs/EVAL.md); test `test_injection_can_never_produce_safe` |
| Each case gets its own persona, and the From name matches the signature | [`doris/voice.py`](doris/voice.py) `persona_for`; tests `test_persona_rotates_by_case_and_case_one_is_doris`, `test_from_name_set_to_case_persona_before_each_letter` |
| She is live for anyone: forward a scam and she replies to you in seconds | [Family round trip, live](docs/runs/2026-11-29-family-round-trip.md): two forwards answered in 5 s each, including the three bugs that run found and fixed |
| She writes back to scammers live, in character | [First live letter](docs/runs/2026-11-27-first-live-letter.json) (the "scammer" was our own test inbox) |
| The trap opens real phishing links and is rewound afterwards | [Live trap runs](docs/runs/2026-11-27-trap-live.md), including what failed and how it was fixed |
| It notices pages that run off to a real site, and does not report those | Live, 2026-11-28: a phishing page redirected the trap to facebook.com; logged as cloaked, not reported. Rule tested in `test_may_fill_canary`, `test_cloaked_page_is_not_reported` |
| Doris can never send card or bank numbers, threats or family details | [`doris/rules.py`](doris/rules.py) `outgoing_text_problems`; [`tests/test_rules.py`](tests/test_rules.py), [`tests/test_judge_voice.py`](tests/test_judge_voice.py) |
| The family's identity never reaches the scammer or the public site | `test_family_identity_never_reaches_scammer_or_diary`; case files withhold the sender: `test_public_cases_withhold_sender_and_redact` |
| Evidence is filed in Box with the log's hash in each record, and Box's own SHA-1 read back | Live: [Box filing record](docs/runs/2026-11-28-box-filing.json) (`sha1_matches: true`); [`doris/evidence.py`](doris/evidence.py), [`tests/test_evidence.py`](tests/test_evidence.py) |
| Repeat campaigns are spotted with Pinecone | Index `doris-scams` (hosted `llama-text-embed-v2`) created and searched live on 2026-11-28; behaviour tested in `test_repeat_campaign_flagged_in_diary` |
| Box or Pinecone failing never stops Doris | `test_box_and_pinecone_failures_never_stop_doris` |
| Everything she does is in a tamper-evident log | [`doris/ledger.py`](doris/ledger.py); the live site shows the chain check; tests for edits and deletions |
| Tests run on every push, with CodeQL scanning | [CI](.github/workflows/ci.yml), [CodeQL](.github/workflows/codeql.yml) |

Sources for every outside fact: [docs/REFERENCES.md](docs/REFERENCES.md).

## Doris is live: try her

Doris is running now on Fly.io Sprites. There are three ways to try her, and none needs an account:

| You want to | Do this | What happens |
|---|---|---|
| See her judge an email, instantly | Paste it into the [**Try Doris** box](https://doris-home-b62pz.sprites.app/#try) | Her verdict, her reasons, and the reply she would write. Nothing is sent or stored, and no link is opened. |
| Use her as a family would | Forward a scam email to **ask-doris@agentmail.to** (use "Forward", so the original sender is kept) | She replies to you, usually within a minute (5 seconds in our live runs): "It IS a SCAM" and why, or that it looks safe. If it's a scam, she writes to the scammer from her own address; yours never appears. |
| Try to scam her yourself | Email **doris.pemberton@agentmail.to** with your best scam | If she judges it a scam, she answers in character. Her letters appear in [her diary](https://doris-home-b62pz.sprites.app/diary). |

New mail wakes her straight away: an AgentMail webhook calls her Sprite's `/wake` URL, and the
Sprite sleeps (for free) the rest of the time. She handles up to 30 forwards an hour; any more
wait in the inbox for the next hour. She replies to a scammer at most once every 4 hours per case (12 letters per case, 40 a day),
so a conversation with her is slow on purpose.

## What is live, and what is not

- **Live:** the website and its data, both inboxes, the judge, Doris's letters, the trap
  and its door, Box filing (seen in a real case), the Pinecone index, and waking on new mail (AgentMail webhook, timed in [this run](docs/runs/2026-11-29-family-round-trip.md)).
- **Simulated:** the "scammer" in the live letter run, and the "family" in the round-trip run,
  are our own test inbox; the 48-email
  evaluation set is written for this project (see its limits in [EVAL.md](docs/EVAL.md)).
- **Not yet seen live:** a Netcraft takedown report. Doris reports only pages the trap saw
  asking for a password, card or identity on the scam's own site; the live links so far were
  already taken down, already flagged by Cloudflare, cloaked to a real site, or showed a lure
  page that asked for nothing yet.
- **Known limits:** `/wake` is a public URL, so anyone can ring it; all it does is make Doris
  check her inboxes, at most once every 20 seconds. The trap's self-rewind has stalled several times (the Sprite's management
  socket hung when called from inside the request). It is now launched as a detached process,
  a dirty trap refuses all work until rewound, and Doris skips a link rather than wait more
  than 90 seconds. The Box connector allows upload and read but not edit or delete, so the
  hash goes in each record's name and body rather than its description.

- **Personas, and their limit:** each case gets its own fictional persona (Doris, Edna,
  Margaret, Beryl), with its own name in the From line, backstory and sign-off, so scammers
  comparing notes don't meet the same "person". All personas share one address,
  doris.pemberton@agentmail.to, so a scammer who compares addresses can still link them.
- **Next step:** a fresh inbox per case. AgentMail's free plan allows 3 inboxes, which this
  build uses; per-case inboxes need its paid plan.

## How it works

```
 family forwards a scam ──► ask-doris@agentmail.to
                                   │
          doris-home Sprite ◄──────┘   woken by new mail (AgentMail webhook) or a visit; sleeps free
            │  judge: DeepSeek via connector, then hard rules in code
            │  letter: Doris writes to the scammer from doris.pemberton@agentmail.to
            │  link ──► trap-door connector ──► doris-trap Sprite (public URL, secret-locked door)
            │                headless Chromium opens the page, records where it went and
            │                what it asked for, then the Sprite rewinds to its clean checkpoint
            │  evidence ──► Box        campaign memory ──► Pinecone
            ▼
   public site: diary, case files, hash-chained log (redacted, links defanged)
```

Keys live only in Fly.io connectors. The door secret lives in the `trap-door` connector;
the trap stores only its SHA-256. Fly refuses connectors that target the Sprites API
itself, which is why the trap rewinds itself rather than being rewound by Doris's home.

## What Doris will never do

Each rule is code, with a named test, listed on the [How it works](https://doris-home-b62pz.sprites.app/how-it-works) page:
send money or any card, bank or identity number; mention the family; threaten anyone;
run anything a scammer sends; type fake details into any page but the scam's own;
write to government, university or no-reply addresses.

## Run it

```
python -m pip install pytest
python -m pytest -q                 # all tests
python scripts/preview.py           # the website with sample data at http://127.0.0.1:8765
```

Deploying to your own Sprites: `SPRITE_ORG=<org> bash scripts/deploy.sh doris-home`.

## Layout

| Path | What |
|---|---|
| `doris/intake.py` | Parse a forwarded email: scammer address, links, family identity removed |
| `doris/judge.py`, `doris/llm.py` | Scam verdict from DeepSeek, made safe by parsing and injection guards |
| `doris/voice.py` | Doris's replies, checked by the rules, with safe fallbacks |
| `doris/rules.py` | Every hard rule |
| `doris/brain.py` | One pass of Doris's day: both inboxes, letters, link visits, reports |
| `doris/mailbox.py`, `doris/gateway.py` | AgentMail and all outside calls, through the Sprites gateway |
| `doris/trapdoor.py`, `trap/door.py`, `trap/inspect_link.py` | Asking the trap to open a link; the trap's door and browser inspector |
| `doris/evidence.py`, `doris/takedown.py` | Box evidence locker, Pinecone campaign memory, Netcraft reports |
| `doris/ledger.py`, `doris/canary.py`, `doris/redact.py` | Tamper-evident log, fake logins, redaction |
| `doris/web.py`, `web/` | The public site and its API |
| `eval/` | Labelled set and the live evaluation runner |
| `docs/runs/` | Saved results from real runs |
| `video/` | Narration script and Fish Audio voiceover generator |

## Credits

Site pages were designed in Google Flow from written briefs ([prompts](docs/design/flow-prompts.md))
and rebuilt in code. Narration uses Fish Audio library voices. Music: "Easy Lemon" by Kevin MacLeod ([incompetech.com](https://incompetech.com)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Doris and her portrait are fictional.
