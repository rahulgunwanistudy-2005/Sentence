## Claims
| # | Claim (quote) | Where | Verdict | Evidence or honest version |
|---|---|---|---|---|
| 1 | "600 emails" / "600 fictional emails" | tagline, cards 01-02, diagram | SUPPORTED | `signalkept/engine/fixtures.py:466` (count=600), replay seed `adapters/replay.py:7` |
| 2 | "One alert surfaces, quoted word for word" | card 03 | SUPPORTED | Quote is a stripped body line, `engine/rank.py:56-66`; fixture line `fixtures.py:513` |
| 3 | "Local checks only; sender verification is simulated" | card 03 caption, page | SUPPORTED | 02-evidence "Fixture sender labels are simulated"; badge visible in frame |
| 4 | "The other 599 are set aside, not deleted ... see why it landed there" | card 04 | SUPPORTED | Every `Ranked` carries a reason, `rank.py:70-88`; frame shows "Looks like a request to reset a password." |
| 5 | "Bury a fictional message and watch it come back." | card 05 on-image text | OVERSTATED | Result is genuine, but the outcome can be "stayed in pile" (`web/app.py:278`, `rescue.py:337`). Honest: "Bury a fictional message and see whether it comes back." The gallery.md caption already says this; the PNG does not. |
| 6 | "Gemini did not check that message" | card 05, page | SUPPORTED | `challenge_model_checked`, `rescue.py:337`; `use_model` defaults False, `app.py:253` |
| 7 | "No alert found is not proof. Check the account directly." | card 06 | SUPPORTED | On-screen app text; 02-evidence outcomes |
| 8 | 21/32 vs 3/32; 48-80% vs 3-24%; 119.8 vs 39.4; 0 of 5 each; 15 of 21; 30 floods | card 07, page, script | SUPPORTED | `eval/final-test.json` (0.4831-0.7959, 0.0324-0.2422, mean 119.8, nothing_hidden 0/5, correct_quotes 15/21, floods 30) |
| 9 | Diagram: "Replay, uploaded originals and forwarded mail all go through the same reader" | card 08 subtitle | SUPPORTED in code, live UNVERIFIED | Rescue intake uses the same queue and `_read` (`app.py:351-363`, `rescue.py:310-330`). Live Gmail forward unverified; dashed legend covers the Agentboxd box but not the subtitle. Safer: "Replay and uploaded originals (and, optionally, forwarded mail) go through the same reader." |
| 10 | "Nothing is deleted from the mailbox." | card 08 | SUPPORTED | Reader works on copies; no delete calls in `adapters/agentboxd.py` |
| 11 | "Bounded intake: size and count limits" | card 08 | SUPPORTED | `MAX_BATCH_BYTES`, `MAX_MESSAGES`, `web/limits.py:50-60`; 5,000 cap `app.py` upload |
| 12 | "Parse: headers, receiver provenance, flood window estimate" | card 08 | SUPPORTED | `engine/mail.py:1,120`; `engine/flood.py:9,53-59` |
| 13 | "template groups, calibrated score, original line picked" | card 08 | SUPPORTED | `rank.py:91-108` (groups by kind and normalized subject); `engine/classifier.py:1` "calibrated character n-gram model"; `rank.py:56` |
| 14 | "Gemini, optional: fixed typed questions, fictional mail only" | card 08, page | SUPPORTED | `adapters/gemini.py:10-57`; second pass only for replay (`app.py:270`) and opt-in challenge (`app.py:291`); upload and rescue default `second_pass=False` (`rescue.py:228`) |
| 15 | "Agentboxd: temporary rescue address, signed webhook, raw MIME" / "GET /v1/messages/:id/raw" | card 08, page | SUPPORTED (adapter), live UNVERIFIED | `agentboxd.py:81-89`, `app.py:385-404`; labelled optional and pending |
| 16 | "private 24 h session, streamed to React" | card 08 | SUPPORTED | `adapters/store.py:10` TTL 86,400 s; SSE per 02-evidence `app.py:508` |
| 17 | "Original .eml / .mbox uploaded to this instance" | card 08 | SUPPORTED | `adapters/files.py:39-59`, `frontend/src/Workflows.tsx:123` |
| 18 | "Python · FastAPI · SQLite · React · TypeScript" | card 08 footer | SUPPORTED | Repo stack, `CREDITS.md:11` |
| 19 | "Email floods have been used to divert attention" | page | SUPPORTED | HHS sector alert cited in 02-evidence |
| 20 | "Existing tools include UtilForge, signup-attack-defender, Sublime and Proofpoint" | page | PARTLY UNVERIFIED | Only UtilForge is linked. Add a link for each or cut to UtilForge. |
| 21 | Credits: built "with ... OpenAI Codex"; "Anthropic design skills informed its design"; footage "captured with Playwright" | page, fields | SUPPORTED with a gap | `CREDITS.md:3,12,15`. CREDITS says "scripted Chrome capture"; Playwright is UNVERIFIED in the repo text. The night-theme restyle and gallery cards were made in a Claude Code session; Built with and Credits name only Codex. If the rules ask for AI tool disclosure, add it. |
| 22 | "Each card is 1500×1000, under 1 MB ... mirrored in docs/gallery/" | gallery.md | SUPPORTED | Largest file 651 KB; all 8 cards byte-identical to tracked `docs/gallery/*.png` |
| 23 | "The draft runs 2:35"; OpenMotion export | script, fields | SUPPORTED | 02-evidence OpenMotion row, `07-video-qa.md` |
| 24 | Live Gemini, Gmail forward, Deployxa release | page, fields | PLAN, correctly labelled | Stated as "pending verification" throughout; bonus boxes left unchecked |

## Honesty and safety in the video and images
- Cards 01-07 are real captures of the local app (capture config states nothing is mocked). Every frame keeps "Fictional replay", "Synthetic mail" or "Local checks only" visible.
- All senders are `*.example` domains. No real names, addresses, phone numbers, links or faces. The "Copy private link" button shows no token. No secrets on screen.
- Hazard handled: the transfer alert is shown as one benign line with official-channel advice; no raw suspicious instructions or callback numbers.
- Cards 01, 03 and 05 show the app reason "Reports activity from an authenticated sender." beside the "Simulated sender verification" badge. The badge makes it honest, but at gallery size the reason reads as a real authentication claim. Keep "sender verification is simulated" in the captions for 03 and 05 (05's caption lacks it).
- Card 08 is a diagram but neither the image nor its gallery caption says so. Its review-tray box renders the alert line in product styling. Start the caption with "Diagram:" as the page alt text already does.
- Card 07 shows "Gemini only / SignalKept with Gemini: Awaiting model evaluation". Good, it shows the gap.
- scenes.json s08 is titled "Diagram of the local reader" and its labels match the code.

## Score
P9 honesty (every claim supported; nothing invented; hazards and personal data handled): 1 — Every number traces to `eval/final-test.json` and nothing is invented. Card 05's baked-in line "watch it come back" implies the hidden message always resurfaces, which the product and benchmark do not support. It moves to 2 once that card is re-rendered and the diagram is labelled.

## Must-fix (any UNSUPPORTED claim or safety issue)
1. Re-render card 05 (`video/out/gallery/05-challenge.png` and `docs/gallery/05-challenge.png`) with "Bury a fictional message and see whether it comes back."
2. Gallery caption 8: begin with "Diagram:". Optionally add "Diagram" to the card's kicker.
3. Page competitor sentence: link signup-attack-defender, Sublime and Proofpoint, or name only UtilForge.

Should-fix: add "Sender verification is simulated." to caption 5; qualify "forwarded mail" in the card 08 subtitle as optional; check whether the event rules require disclosing every AI coding tool, and if so add Claude Code to Built with and Credits; confirm Playwright did the capture or say "scripted Chrome capture".
