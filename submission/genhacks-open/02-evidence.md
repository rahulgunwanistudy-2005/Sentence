# SignalKept submission evidence

## What it does today

- The local fictional replay feeds deterministic batches through the same parser and local ranking queue used for uploads. It can show a single useful alert, ask the user to check several items, or say it found nothing. It displays an original candidate line and explains its disposition. `signalkept/adapters/replay.py:10`, `signalkept/web/app.py:265`, `signalkept/engine/rank.py:43`, `signalkept/engine/rank.py:111`.
- The inbox shrinks into a searchable review pile without deleting mail. Similar sign-ups and reset requests are grouped. The user can inspect messages set aside and search the pile. `signalkept/engine/rank.py:89`, `frontend/src/Pile.tsx:54`, `frontend/tests/journeys.spec.ts:40`.
- The local reader accepts original email files and shows sender status and readable evidence. Uploaded originals use local checks. Fixture sender labels are simulated. `signalkept/web/app.py:297`, `signalkept/engine/mail.py:228`, `frontend/tests/journeys.spec.ts:84`.
- The fictional challenge inserts a user-written imaginary message and reports whether it surfaced or stayed in the pile. The tested local result explicitly says Gemini did not check it. `signalkept/web/app.py:278`, `signalkept/application/rescue.py:331`, `frontend/tests/journeys.spec.ts:68`.
- Each private rescue has an expiring link and streamed updates. Expired links clear prior results. `signalkept/web/app.py:289`, `signalkept/web/app.py:508`, `frontend/tests/journeys.spec.ts:79`.

## Sponsor tech: where it does the work

| Sponsor product / API | Job it does in this project | Call site (path:line) | Central or side? |
| --- | --- | --- | --- |
| Gemini Decisions API | Asks bounded questions about fictional mail, validates probabilities and returns a candidate line index. Local ranking prioritizes model checks. Live answer quality and latency are unverified. | `signalkept/adapters/gemini.py:105`, `signalkept/application/rescue.py:366`, `scripts/probes.py:59` | Optional ranking refinement |
| Agentboxd | Provisions temporary inboxes, fetches raw originals, and verifies signed webhook events. Tests use constructed HTTP responses and a synthetic attached original. Real Gmail forwarding and held-mail release are unverified. | `signalkept/adapters/agentboxd.py:70`, `signalkept/adapters/agentboxd.py:81`, `signalkept/web/app.py:385`, `tests/test_backend.py:117` | Optional inbox intake |
| Deployxa | The gated release script uploads a clean Git export, checks the revision, frontend and stream, and can attempt rollback. Only the local Docker path is verified. | `scripts/release.py:35`, `scripts/release.py:54`, `scripts/release.py:103`, `scripts/release.py:121` | Planned public hosting |
| OpenMotion | Imported the editable timeline, applied a native edit, and exported the reviewed 2:35 captioned draft. Owner narration is pending. | [`video/README.md`](video/README.md), [`07-video-qa.md`](07-video-qa.md) | Production tool |

Removing these providers would remove their corresponding refinement, forwarding, hosting or editing path. The local replay and file reader run independently.

## Real numbers we can show

| Number | What was counted | Source (test, script, data file, run log) | Reproducible by | Date |
| --- | --- | --- | --- | --- |
| 21/32 (95% CI 48–80%) vs 3/32 (3–24%) | Alerts surfaced for review by the local reader vs the Swiss keyword baseline across 30 frozen synthetic floods and 58,710 messages | `eval/final-test.json`, `eval/test-manifest.json`, `scripts/evaluate.py:85` | `make eval-final` for the first run. For an independent reproduction, use the documented reproduction reason. | 2026-12-24 |
| 119.8 vs 39.4 harmless messages per flood, 0/5 empty floods correctly cleared by either method | Review workload and conservative false alarms in that same frozen run | `eval/final-test.json`, `eval/final-test.md` | Same frozen evaluation | 2026-12-24 |
| 15/21 correct quotes | Correct candidate quote among surfaced local alerts in the frozen test | `eval/final-test.json` | Same frozen evaluation | 2026-12-24 |
| 101/250 vs 114/250 reviewed | Local reader vs keyword baseline on public SpamAssassin hard ham. This corpus has no alert annotations. | `eval/ood.json`; [corpus terms](https://spamassassin.apache.org/old/publiccorpus/readme.html) | `scripts/evaluate_ood.py` with the recorded archive | 2026-12-24 |
| 472 ms median, seven runs | First pass over 1,000 synthetic messages on an Apple M1 | `eval/performance.json`, `scripts/measure.py:22` | `make measure` | 2026-12-24 |
| 886 ms median, six runs per viewport | Click to original line after reveal in local Chrome, desktop and emulated 360 px | `eval/browser.json`, `frontend/measure.mjs` | Browser measure script against the local replay | 2026-12-24 |
| 64.37 MiB peak under 512 MiB | ARM64 local Docker load. Eight of 14 simultaneous rescues admitted and finished. Six returned 503. SSE probe gap 0.656 s. | `eval/container.json`, `scripts/measure.py:56`; commit `28cbeca` | Container load measurement on the recorded revision | 2026-12-24 |

The comparison uses local matching against [Swiss NCSC keyword advice](https://www.bacs.admin.ch/en/26w6-en). The synthetic profiles draw on [Payer and Wüest](https://hexhive.epfl.ch/publications/files/26CACM.pdf). [HHS documented the diversion tactic](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf). Use the frozen run as the headline. It measures review on a shared synthetic authoring process.

## Numbers to measure before the deadline

- For each remaining live integration, capture one successful controlled round trip. Check a usable Gemini decision on fictional mail, a Gmail forward whose original marker survives Agentboxd, and a publicly accessible Deployxa revision and stream. Follow `docs/integration-checks.md`.
- If consenting blind authors supply fixtures in time, report found/total and harmless review burden separately. Keep all real mail out of the video.

## Demo flows that can be filmed

| Flow | Start URL or screen | Steps | Ends on (the visible payoff) | Stable selectors present? | Needs seed data or login? |
| --- | --- | --- | --- | --- | --- |
| Single alert | Local `/` | Tap Find the alert | Original fictional transfer line, one for review, 599 set aside | `start-replay`, `verbatim`, `inbox-count` | Built-in seed, no login |
| Inspect review pile | Single-alert result | Open Review 599 set aside, search and expand a group | Visible reasons and original snippets | `open-pile`, `pile-search`, `pile` | Built-in seed, no login |
| Other outcomes | Local `/` | Choose `none` or `several` before Find the alert | Uncertainty warning or multiple items to check | `replay-scenario`, `rescue-result`, `kept-message` | Built-in seed, no login |
| Hide an alert | Local `/#challenge` | Enter fictional details, confirm, submit | Actual surfaced/stayed in pile status and model status | `challenge-subject`, `challenge-body`, `challenge-submit`, `challenge-result` | Fictional user input, no login |
| Evidence | How well it works | Open measured results | Side-by-side frozen benchmark and misses | `evaluation`; assertion in `frontend/tests/journeys.spec.ts:100` | Local result files, no login |

## Screens worth a screenshot

- `docs/design/round-3-after/desktop-found.png` shows the payoff. Use the fresh capture if its wording differs from this earlier review.
- The fresh evidence page should show the frozen test. Earlier evidence screenshots may show development results.

## Links

- Existing git remote is `https://github.com/rahulgunwanistudy-2005/Sentence`. Public access is unverified. Wait for the approved SignalKept repository URL.
- Test URL is `http://127.0.0.1:8000` with `make run`. The port was closed during this audit. Loopback Chrome and container checks were recorded separately. Deployed URL is pending.
- A project-level license file was not found. Vendored skills carry their own licenses. The README includes setup and evidence links. Replay needs no credentials.

## Claims we can't make

- Accuracy on real attacks, automatic recovery from fraud, guaranteed extraction, or confirmed sender identity from forwarded headers. The frozen data is synthetic and contains misses.
- Live Gemini improvement, real Gmail forwarding, or public hosting until each is independently verified. The OpenMotion export uses local capture.
- Real victims, measured demand, customer quotes, physical Moto G85 validation or a blind author set. No evidence yet.

## Risks for the video and page

- No likely key-pattern matches were detected in tracked text by a read-only heuristic scan. Only `.env.example` is tracked. Keep environment screens, account identifiers and private session links out of footage.
- Show the simulated transfer and sender label. Hide raw suspicious instructions, phone numbers and links. Keep local-check status visible.
- Start the local server before filming. Use the deterministic single-alert reset for the opening and expect the genuine result of any custom challenge. Keep empty and difficult benchmark results visible in the page.
