## Gates
| Gate | Status | Evidence | Fix |
| --- | --- | --- | --- |
| H1 Eligibility, joined event | UNKNOWN | Needs signed-in check | User confirms registration and student status |
| H2 Built in window | PASS | First commit `bfca632`, 2026-12-24, after Nov 1 opening | None |
| H3 Name, tagline, story, tools disclosed | FAIL | Credits and `CREDITS.md:3` name only OpenAI Codex. Today's restyle and capture work used Claude Code. Rules require disclosing all AI tools | Add Claude Code to Credits, Built with and `CREDITS.md`. Commits can stay unattributed |
| H4 / G4 Code URL signed out | PASS | Repo returns 200, `private:false`. All 15 judge-map files are tracked. No LICENSE, and none is required | Fill the `fields.md` Code link with this URL. Fix the "pending" lines in README line 18 and `readme-judge-map.md` |
| H5 / G3 Embedded video plays, ≤3:00, real product | UNKNOWN | Not uploaded. `signalkept-captioned-draft.mp4` (Dec 25) predates the night-theme footage in `raw/` (Dec 26 20:48) | Render from the new `raw/`, upload public with embedding on, check signed out |
| G1 Length | PASS (planned) | scenes.json minSeconds sum 155 s = 2:35, 25 s under 3:00 | Re-check after narration timing |
| H6 Track and team | UNKNOWN | Correct track named in `fields.md` | User selects it in Additional Info and checks Manage Team |
| H7 Submitted status | UNKNOWN | Now 10:28 EST. 6.5 h to the deadline | Submit, then confirm the green status |
| H8 / G10 Sponsor opt-ins | PASS | All three left unchecked, with reasons | None |
| G2 Fields within limits | FAIL | Tagline 29, name 10, one-liner 102 chars: fine. Code link "Pending". Story row has a stale image-path instruction. Video empty | Fill Code link, delete the stale note, add the video URL |
| G5 Required sponsor tech | PASS (N/A) | No mandatory platform | None |
| G6 Unsupported claims | PASS with a note | Providers are marked pending or optional. Card 08 says forwarded mail goes through the reader. Forwarding is unverified but dashed and labelled pending | Optional: start the card 08 caption with "Diagram." |
| G7 Secrets, personal data, hazards | PASS | All 8 cards opened: `*.example` senders, fictional mail, no faces, emails, keys or browser chrome. Only `.env.example` tracked. Page images return 200 and match local bytes, except `payoff.gif`, which is a stale CDN copy (max-age 300). The commit pin serves the new file | Recheck preview after 5 min |
| G8 No TTS when voice mode is "own" | UNKNOWN, at risk | `voice/raw/` is empty. The only narration is 26 synthetic clips in `voice/tts/`, processed into `voice/clean/` | Record own takes, or set `meta.voice.mode` to tts and disclose the synthetic voice in Credits |
| G9 Music and third-party content | PASS | `music.file: null`. Fonts and skills are licensed in `CREDITS.md` | None |

Links: NCSC and UtilForge return 200. HHS PDF returns 403 to a plain fetch, likely bot blocking. Open it once in a browser.

## Bonuses
| Bonus | Prepared? | What is missing |
| --- | --- | --- |
| Track (AI, Agentic, Cyber, Dev Tools) | Yes | Selection on the form |
| Best Use of Deployxa | No, correctly unchecked | Public deployed revision |
| Best Use of Agentboxd | No, correctly unchecked | Live forwarded round trip |
| Best Use of OpenDesign | No, correctly unchecked | Final cut exported via OpenMotion. The night-theme render path is not OpenMotion yet |
| Gallery (8 cards, 3:2, under 1 MB) | Yes | Upload and captions |

## Blocking
- G8/H5: no final video. Narration exists only as TTS while voice mode is "own", and the draft shows the old theme. Render from the Dec 26 footage, upload and embed. Highest risk.
- H3: AI-tool disclosure omits Claude Code. Add it to Credits, Built with and `CREDITS.md`.
- G2: Code link still "Pending" in `fields.md`, plus a stale image-path note. Paste the repo URL and fix the README and judge-map "pending" lines.
- H7: the green Submitted status must be confirmed before 17:00 EST.
