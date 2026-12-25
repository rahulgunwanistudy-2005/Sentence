**Maya’s inbox suddenly fills with sign-up confirmations. Buried among them is an alert that says her bank transfer was approved.** Maya is fictional. Email floods have been used to divert attention from transaction and security messages. [HHS sector alert](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf)

**SignalKept finds alerts buried in a subscription flood and shows the original lines worth checking.** Click **Find the alert** in the fictional replay to see 600 emails become one item for review.

![The fictional inbox narrows to the original transfer alert. The tray identifies local checks and simulated sender verification.](../../../docs/demo/payoff.gif)

## Impact

A sudden flood can make an account alert hard to spot when a decision matters. SignalKept narrows the batch to messages worth checking and presents the text behind its choice. The demo guides the reader to check account activity through the official app or website.

Start a fictional replay or open an original email file in the local reader. Review the messages that surfaced and see why they surfaced. Search the set-aside pile for the rest. Opening a row shows its reason and any available excerpt. In the one-alert replay, 599 messages go into that view. The original mailbox stays untouched.

## Technical execution

**Diagram of the local reader**

```text
Supplied mail → Parse, group and rank locally → Review tray and searchable pile
```

Seeded replay and uploaded originals use the same processing path. FastAPI streams results to a React interface. SQLite stores short-lived rescue sessions.

The optional Gemini Decisions adapter asks fixed questions about fictional messages and validates the returned probabilities and line index. The Agentboxd adapter handles temporary rescue addresses and signed webhooks. It fetches original MIME through `GET /v1/messages/:id/raw`. Its contract tests use synthetic fixtures. The Deployxa release workflow prepares a clean export and probes the deployed revision and stream. Live Gemini requests, a Gmail forwarding round trip, and a public Deployxa release are pending verification.

### Frozen synthetic benchmark

| Reader | Alerts surfaced | Harmless kept per flood | Empty floods cleared |
| --- | ---: | ---: | ---: |
| SignalKept local reader | 21 of 32 | 119.8 | 0 of 5 |
| Swiss NCSC keyword matching | 3 of 32 | 39.4 | 0 of 5 |

The test covers **30 synthetic floods**. The 95% Wilson intervals for alerts surfaced are **48% to 80%** for SignalKept and **3% to 24%** for keyword matching. SignalKept chose the expected excerpt for **15 of the 21** alerts it surfaced. The training and test sets share a synthetic authoring process. Performance on real incidents remains unknown. See the repository’s `eval/final-test.json` and `eval/final-test.md` for the numbers and misses. [Swiss NCSC guidance](https://www.bacs.admin.ch/en/26w6-en)

## Creativity

The inbox stays visible at both ends of the decision. One view shows what rose to the top. The other explains what was set aside and makes it searchable. The empty result acknowledges that the reader may have missed an alert and gives the reader a next step.

Existing flood-response tools include UtilForge, signup-attack-defender, Sublime and Proofpoint. SignalKept focuses on original mail, a reviewable excerpt and published misses. [UtilForge’s flood finder](https://utilforge.org/tools/find-email-in-signup-flood)

## Presentation

The demo shows the running app and its local-check label. It shows the original alert line, the set-aside pile, an imaginary sign-in notice entered through **Hide your own alert**, and the empty result. The challenge reports the disposition of the exact fictional message and whether Gemini checked it.

Run the same replay locally with `make setup` and `make run`. After setup, choose **Find the alert**, then **Review 599 set aside**. Replay needs no account or provider key.

**Credits.** I built SignalKept with Python, FastAPI, Uvicorn, SQLite, React, TypeScript, Vite, Docker and OpenAI Codex. The footage was captured with Playwright and the demo timeline was assembled in OpenMotion. Playwright and axe-core checked the interface, and Anthropic design skills informed its design. The benchmark draws on documented flood patterns and Swiss NCSC guidance, with a separate offline SpamAssassin comparison. The repository’s `CREDITS.md` lists dependencies, adapters, fonts, references and licenses.
