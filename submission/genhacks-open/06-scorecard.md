## Verdict
NOT READY. The pack scores 25 of 28 (89%), but there is no uploaded video yet (G2, G3, H5), the rough cut uses a TTS placeholder while voice mode is "own" (G8), and the form is not submitted (H7).

## Scorecard
| Item | Critic score | After edits | Note |
| --- | ---: | ---: | --- |
| P1 Name and elevator pitch | 1 | 2 | Tagline field is now "Finds the bank or login alert hidden in a flood of sign-up emails." (66 chars). The cover keeps "600 emails. One that matters." |
| P2 Opening | 2 | 2 | Maya (fictional), the flood, the buried transfer alert, then the flip and a GIF that shows it. |
| P3 Criteria answered | 2 | 2 | Impact, Technical execution, Creativity and Presentation each have a heading, a bold lead and an image. |
| P4 Skimmable | 1 | 2 | Bold lead on every section, a numbered "what you do" list, Technical split into bold-led bullets, a bold benchmark lead, clearer column names, an italic caption under every image. |
| P5 Visuals | 2 | 2 | Top GIF is now the tray-cropped `payoff-tray.gif` (alert line readable at body width). Cover crops to the alert card. Diagram is labelled in the image and in its caption. |
| P6 Polish | 1 | 2 | One name for the baseline ("Swiss NCSC keyword search"), code link under the GIF, "pending" reduced to one "Not yet live" line, the unlinked competitor names cut. |
| P7 Sponsor tech central | 1 | 1 | Agentboxd screening (held mail counted and reported), Deployxa's exact release steps and Gemini's job are now named precisely. All three stay optional, so they still do not do the hardest job. |
| P8 Sponsor tech visible and verifiable | 1 | 1 | Judge map has file:line for every provider, with `app.py#L378` fixed and held-mail links added. In the video the providers appear only on the diagram card, never working on screen. |
| P9 Honesty (gate) | 1 | 2 | Card 05 re-rendered with "see whether it comes back" (orchestrator fix, checked). I labelled the diagram caption, cut the unlinked competitors, added Claude Code and Remotion to the credits, and qualified providers in s08 narration. |
| V1 Title card | 2 | 2 | Fixed a render bug: `forWho` started with "For", and the card adds its own "For", so it would have read "For For people". |
| V2 First 30 s | 1 | 2 | s02 kicker is now "Maya (fictional)" and the card shows the real 600-tile inbox shot beside the text from 0:06. Product footage starts at 0:18. |
| V3 Payoff | 2 | 2 | Unchanged: real click, zoom on "Your bank transfer was approved." |
| V4 Proof | 1 | 2 | New s07b proof card: "21 of 32", "buried alerts surfaced. Keyword search: 3 of 32.", source line with the 120 vs 39 cost and `eval/final-test.json`. |
| V5 Product share and clean footage | 1 | 1 | Frozen holds cut from 10–14 s to about 3–6 s per clip by tightening narration and `minSeconds`. Product share is now about 54% (65 of 120 s), so still 50–65%. Fixing this needs a slower re-capture. |
| V6 Muted story | 1 | 2 | Digits in every caption ("21 of 32"), proof card, s04 label explains the Japanese rows ("“password” finds resets in 5 languages"), s07 label says "Gemini rows not yet run". Caption timing must be checked on the render. |
| **Total, P1–P8 and V1–V6** | **19 of 28 (68%)** | **25 of 28 (89%)** | Meets the 23-point rule with no zeros in P3, P7, P8, P9, V3, V4. Hard gates still fail. |

## Hard gates
| Gate | Status | What is needed |
| --- | --- | --- |
| G1 Video length | PASS (planned) | About 2:00 by estimate (limit 3:00). Measure the rendered cut. |
| G2 Required fields | FAIL | Code link is now filled and the tagline is 66 chars. The demo video field is still empty. |
| G3 Video public, plays signed out | FAIL | Upload, enable embedding, check signed out. |
| G4 Repo opens without login | PASS | https://github.com/rahulgunwanistudy-2005/Sentence is public. No license is required. |
| G5 Required sponsor tech | PASS (N/A) | No mandatory platform. |
| G6 No unsupported claim | PASS | Every number traces to `eval/final-test.json` or 02-evidence. |
| G7 No secrets, personal data or hazard | PASS for stills | Cards use `.example` senders and fictional mail. Re-check the new render (07 QA). |
| G8 No TTS when voice mode is "own" | FAIL | Record the owner's narration, or set `meta.voice.mode` to "tts" and disclose the synthetic voice in the credits and the video description. |
| G9 Music and third-party content | PASS | No music. Fonts and skills licensed in `CREDITS.md`. |
| G10 Chosen bonuses prepared | PASS | No sponsor bonus is opted in. |
| H1 Eligibility and registration | UNKNOWN | Owner confirms student status and registration. |
| H2 Built in window | PASS | First commit 2026-12-24. |
| H3 Story and AI tools disclosed | PASS after edits | Page credits and Built with now name OpenAI Codex and Claude Code. Add the TTS sentence if the uploaded video uses the placeholder voice. |
| H4 Code link | PASS | Public repo URL in fields.md and the judge map. |
| H5 Embedded video | FAIL | Same as G3. |
| H6 Track and team | UNKNOWN | Select the AI, Agentic Systems, Cybersecurity, and Dev Tools track. Verify the solo entrant. |
| H7 Submitted before cutoff | PENDING | Green Submitted status before Dec 26, 5:00 PM EST. |
| H8 Sponsor opt-ins backed | PASS | All three left unchecked. OpenDesign now says why: the video is assembled with Remotion. |

## What I changed
- **page.md:** tray-cropped GIF at the top with a new caption; a code and run line under it; a bold lead on every section; an Impact section with a numbered user flow, a second source (Payer and Wüest) and who is at risk; Technical execution split into bold-led bullets for the reader, ranking, Gemini, Agentboxd and Deployxa, plus one "Not yet live" line; a benchmark lead ("21 of 32 ... 7 times as many as keyword search, at a cost of about 120 harmless messages"), clearer columns, the baseline renamed to "Swiss NCSC keyword search", and the flood size (58,710 messages across 30 floods, about 1,957 each); an italic caption under every image; competitor sentence cut to the linked UtilForge only; credits now list OpenAI Codex and Claude Code as AI tools, and Remotion for the video. Removed the OpenMotion claim, since the night-theme cut is not made in OpenMotion.
- **Agentboxd held mail:** added one sentence on screening holds. It is not in 02-evidence, so I checked the code first: `signalkept/adapters/agentboxd.py:122-131`, `frontend/src/Tray.tsx:127-128`, and the synthetic test at `tests/test_backend.py:133-146`. Deployxa steps checked in `scripts/release.py:50-60, 74, 92-93`.
- **fields.md:** new tagline, code link filled in, stale image-path note removed, Built with adds Remotion and Claude Code, OpenDesign decision explained, TTS disclosure check added.
- **gallery.md:** captions match the re-rendered cards (03, 04 "5 languages", 05 "see whether it comes back"); caption 8 starts with "Diagram:"; tray GIF path and the CDN wait noted.
- **readme-judge-map.md:** repo no longer "pending"; `app.py#L385` changed to `#L378`; links added for held-mail counting and the tray notice; providers listed as bullets under one "live checks pending" heading; Pile link points at `#L5-L13`.
- **scenes.json:** s01 `forWho` double-"For" fix; s02 kicker "Maya (fictional)", new text, and the opening inbox shot as its photo; tighter s03–s07 narration and `minSeconds` so clips hold for about 3–6 s instead of 10–14 s; s04 and s07 labels; new s07b proof card; s08 becomes an image scene showing the labelled `out/gallery/08-architecture.png` (no label, so the card's own "Diagram" kicker stays visible); s09 gets the repo link; every number is written as digits; `targetSeconds` set to 120. Scene ids s01–s09 kept, s07b added.
- **video-script.md and youtube.md:** rewritten to match the new scenes, timings and chapters. The YouTube description adds the code link, the benchmark and its cost.

## Narration lines changed (re-record these)
No owner takes are recorded yet (`voice/raw/` is empty), so record the full list in video-script.md. Changed or new against the previous take list:
- s03-0: "This is the running app with 600 fictional emails. I click Find the alert."
- s03-1: "One message rises into the review tray. Your bank transfer was approved."
- s03-2: "Sender verification is simulated. The advice is to check the account directly."
- s03-3: removed
- s04-0: "The other 599 are set aside, not deleted. I search for password."
- s04-1: "Reset requests come back in 5 languages. Each row shows why it landed here."
- s04-2: removed
- s05-0: "In Hide your own alert, I bury an imaginary sign-in notice in a fresh flood."
- s05-2: "It also says Gemini did not check this message."
- s06-0: "With nothing hidden, it says it found nothing, and that this is not proof."
- s06-1: "The next step is to check critical accounts directly."
- s07-0: "This is the frozen synthetic test. 30 floods, with 32 alerts buried in them."
- s07-1: "Neither reader cleared any of the 5 empty floods. Every miss is listed in the repo."
- s07-2, s07-3: removed
- s07b-0 (new): "SignalKept surfaced 21 of 32 buried alerts. Swiss keyword search surfaced 3."
- s07b-1 (new): "The cost is about 120 harmless messages to review per flood, against 39."
- s08-2: "Gemini and Agentboxd forwarding are optional steps on the same path. Their live checks are pending."
- s09-1: "600 emails. One that matters."

Unchanged: s01-0, s02-0, s02-1, s05-1, s08-0, s08-1, s09-0. The existing TTS clips for changed lines no longer match and will be regenerated on the next build.

## Tasks only the user can do (most valuable first, with time)
1. **Choose the voice, 5 to 30 min.** Either record the 22 lines with the teleprompter (about 20 to 30 min), or switch `meta.voice.mode` to "tts" and add "The narration is a synthetic text-to-speech voice." to the page credits and the YouTube description (about 5 min). Then re-render.
2. **Upload the video, 15 min.** YouTube, public, embedding on, using the title, description and chapters in youtube.md (check the chapter times against the export). Open it signed out, then paste the URL into Devpost.
3. **Fill and submit the Devpost form, 20 min.** Confirm eligibility, select the track, verify the solo entrant, paste page.md and fields.md values, upload the 8 gallery cards with captions, check the preview (all inline images and the GIF load), submit, and confirm the green Submitted status before 5:00 PM EST.
4. **Optional, only with spare time, 1 h or more.** Run the Agentboxd live probe with a synthetic forward. If it passes, add a short scene of the rescue address and the held notice, and only then consider the Agentboxd opt-in. This is the only route to raise P7 and P8.

## Remaining risks
- `docs/demo/payoff-tray.gif` and the re-rendered cards must be on `main` before the page preview, or the top image breaks. The raw CDN caches for about 5 minutes.
- The video now runs about 2:00, under the 2:09 to 2:59 range of past winners. That was traded for fewer frozen frames. Product share is about 54%. A slower re-capture (longer waits and hovers in `capture.config.mjs`) would fix both and is the next video improvement if time allows.
- Caption timing, the s02 photo layout, the s08 image readability at embed size and caption overlap on the s08 dashed-box legend are untested until the render. Run video QA (07) on the new cut.
- s07 footage still shows the two Gemini rows reading "Awaiting model evaluation". The label explains them. Cropping them out needs a re-capture.
- The "5 languages" pile claim rests on the orchestrator's check of the replay search. The held-mail sentence comes from code and a synthetic test, not a live Agentboxd run.
- The tagline says "bank or login alert". The replay shows a bank alert. The login case appears only as a user-written challenge message, not as a measured result.
- Credits say the video is assembled with Remotion. If the final export goes through OpenMotion instead, update that line.
- All provider paths (Gemini, Agentboxd, Deployxa) are unverified live. Sponsor tech stays at 1 of 2 on P7 and P8.
