## Claims

| # | Claim (quote) | Where | Verdict | Evidence or honest version |
| --- | --- | --- | --- | --- |
| 1 | “Maya is a fictional example of a diversion tactic” | Page opening, s02 | SUPPORTED | Maya is labelled fictional. HHS describes email bombing concealing transaction and security messages. [HHS sector alert, p. 1](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf) |
| 2 | “600 fictional emails become one item for review” and “599 messages go into that view” | Page, judge map, s01, s03–s04, s09 | SUPPORTED | Seeded one-alert replay only. The payoff capture shows one for review, 599 set aside, and the quoted transfer line. `video/raw/shots/payoff.png`, `frontend/tests/journeys.spec.ts:35`. |
| 3 | “keeps everything inspectable” and “Each message has its own reason and original text” | Page, s04, gallery | OVERSTATED | The pile exposes stored subjects, domains, reasons and available candidate excerpts. It does not expose the entire original text, and some excerpts are absent. The current capture expands a group without opening an individual row. Say “Open a row for its reason and any original excerpt.” `frontend/src/Pile.tsx:7–10`, `signalkept/web/app.py:481–504`. |
| 4 | “single-alert, multiple-alert and empty scenarios” and a fictional custom alert test | Page, fields, judge map, s05–s06 | SUPPORTED | All scenarios have browser assertions. The challenge capture explicitly states Gemini did not check the tested message. The empty replay shows a missed-alert caveat and direct account-check guidance. `frontend/tests/journeys.spec.ts:50–80`, `video/raw/shots/{empty,challenge}.png`. |
| 5 | “Seeded replay and uploaded originals use the same processing path” and “leaves the original mail untouched” | Page, s04, s08 | SUPPORTED | Both reach the bounded reader via `submit`. The local upload supplies copied inputs. Search and review operate on stored rows without changing the mailbox. `signalkept/web/app.py:263–274,296–331,481–504`. |
| 6 | “estimates the flood window, groups repeated sign-ups and ranks the batch locally” and streams short-lived SQLite session results | Page, judge map, s08 | SUPPORTED | `signalkept/engine/rank.py:91–124`, `signalkept/web/app.py:507–536`, `README.md:68–72`. The s08 diagram should visibly say “Diagram.” |
| 7 | “Gemini Decisions adapter asks fixed questions,” Agentboxd handles rescue addresses, and Deployxa probes a release | Page, judge map, s08 | SUPPORTED for implementation | Present these as conditional integration paths. Contract tests and local capture do not establish live provider calls or production readiness. `signalkept/adapters/gemini.py:68–113`, `signalkept/adapters/agentboxd.py:70–101`, `scripts/release.py:54–68,71–129`. |
| 8 | “30 synthetic floods,” “21 of 32” versus “3 of 32,” Wilson intervals “48% to 80%” and “3% to 24%” | Page, s07, gallery | SUPPORTED | `eval/final-test.json:4–20,176–185` and `scripts/evaluate.py:101–132,149–174`. The comparator matches four recommended terms. The advice also calls for checking important accounts directly. [Swiss NCSC guidance](https://www.bacs.admin.ch/en/26w6-en) |
| 9 | “119.8 harmless messages per flood” versus “39.4,” “0 of 5,” and “15 of the 21” | Page, s07 | SUPPORTED | `eval/final-test.json:121–153,286–309`. The empty-flood metric is zero messages retained for review. The quote metric compares against the expected authored line, and it applies only to surfaced alerts. |
| 10 | “Both” counts and workload appear on the benchmark still | Gallery | OVERSTATED | `video/raw/shots/benchmark.png` shows alert counts and intervals. Workload is in a collapsed panel. The inspected s07 frame shows the panel open. Use a still from that point or narrow the caption. |
| 11 | “One-minute test” starting with `make setup` | Judge map | UNSUPPORTED | The replay can be short after setup, but fresh dependency installation is outside that timing. Call it “Quick test after setup.” |
| 12 | Technologies, design references, benchmarks and access rules | Page, fields, YouTube, gallery | SUPPORTED | `CREDITS.md` documents technologies, Payer and Wüest, and the offline SpamAssassin comparison. Official event rules support the deadline, track, solo entry, accessible code and embeddable three-minute video. The 5 MB thumbnail rule and 3:2 recommendation are Devpost defaults. [GenHacks](https://genhacks-open.devpost.com/) [Track clarification](https://genhacks-open.devpost.com/updates/48392-clearing-up-confusion-about-track-selection) [Devpost submission steps](https://help.devpost.com/article/126-know-your-submission-steps) |

## Honesty and safety in the video and images

- Inspected payoff, pile, challenge, empty and benchmark stills. They show synthetic data and placeholder domains. The challenge shows a “Copy private link” control with no link value visible.
- The card says “Simulated sender verification.” Retain that label and “Local checks only” after any crop. Keep raw spoof instructions out of the final export.
- The storyboard allocates 155 seconds. Check rendered runtime, diagram labelling, expanded metrics and privacy on the exact upload candidate. Actual hosted links remain pending.

## Score

P9 honesty (every claim supported; nothing invented; hazards and personal data handled): 1 — The benchmark and demo facts check out. The draft overstates pile visibility, misdescribes one planned still and gives an unmeasured setup-inclusive time promise.

## Must-fix (any UNSUPPORTED claim or safety issue)

1. Limit the pile claim to reasons and available excerpts. Fix the benchmark caption or replace the still with one that shows workload.
2. Remove the one-minute promise from the fresh setup path. Label s08 “Diagram” in the export.
3. Replace link placeholders only after official access checks. Keep pending provider claims clearly conditional.
