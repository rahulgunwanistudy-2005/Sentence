**Maya’s inbox suddenly fills with sign-up confirmations. Buried among them is an alert that says her bank transfer was approved.** Maya is fictional. The tactic is not: email floods have been used to bury transaction and security alerts. [HHS sector alert](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf)

**SignalKept finds the alert buried in a flood of sign-up emails and shows you its original line.** One click on **Find the alert** turns a fictional 600-email flood into one item to check.

![The fictional 600-email inbox narrows to one card: “Your bank transfer was approved.” The tray shows simulated sender verification and local checks only.](https://raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/demo/payoff-tray.gif)

*Actual capture of the local replay: 600 fictional emails become one alert. Sender verification is simulated.*

**Live demo:** [signalkept.deployxa.online](https://signalkept.deployxa.online) · **Code:** [github.com/rahulgunwanistudy-2005/Sentence](https://github.com/rahulgunwanistudy-2005/Sentence) · **Run it:** `make setup` then `make run`, and click **Find the alert**. No account or API key needed.

## Impact

**A flood is cover. The alert it hides is the one message that needs action.** Subscription bombing signs one address up to many sites at once, so a fraud or sign-in alert sinks under confirmations. Researchers have studied the pattern ([Payer and Wüest, *Subscription Bombing: Email Under Attack*](https://hexhive.epfl.ch/publications/files/26CACM.pdf)), and HHS warned the health sector about it (linked above). Anyone whose address gets flooded is at risk, and the cost of a missed alert is a transfer or a takeover nobody stopped.

**What you do with SignalKept:**
1. Start the fictional replay, or open your own `.eml` or `.mbox` files in the local reader.
2. Read the alert that surfaced, quoted from the original message, with the reason it surfaced.
3. Follow the advice on screen: check the account in its official app or website.
4. Search the set-aside pile for everything else. In the one-alert replay, 599 messages land there. Nothing is deleted from the mailbox.

![The set-aside pile, searched for “password”, with one reset request opened to show its reason and original line.](https://raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/gallery/04-pile.png)

*Search the other 599. “password” finds reset requests in 5 languages, each with the reason it was set aside.*

## Technical execution

![Diagram: seeded replay and uploaded originals feed bounded intake, parsing and local ranking, ending in the review tray and searchable pile. Agentboxd and Gemini appear as dashed optional boxes.](https://raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/gallery/08-architecture.png)

*Diagram. Solid boxes run today. Dashed boxes are optional providers that run with their own keys.*

- **One reader for every source.** The seeded replay and uploaded originals go through the same parser and ranking queue. FastAPI streams results to a React interface. SQLite holds private sessions that expire after 24 hours.
- **Local ranking.** Repeated mail is grouped by template, a calibrated character n-gram model scores each message, and the reader picks the original line to quote.
- **Gemini Decisions (optional).** Asks fixed, typed questions about fictional mail only, and validates the returned probabilities and line index. Uploads and the rescue path run without it. Live check on 27 December: on 5 fictional development floods (405 messages), Gemini-assisted ranking found 5 of 5 alerts with 50 model calls, the same as the local reader. The hosted demo does not call it.
- **Agentboxd (optional).** Creates a temporary rescue address, verifies signed webhooks, and fetches the original MIME with `GET /v1/messages/:id/raw`. If Agentboxd screening holds a forwarded message, SignalKept skips it, counts it, and the tray says how many batches wait for release there. Live check on 27 December: a fictional email forwarded from Gmail as an attachment was first held by Agentboxd screening, and SignalKept reported it as withheld; after release, the original was found inside the raw MIME. The webhook and temporary-address paths are covered by contract tests.
- **Deployxa (hosting).** The public demo at [signalkept.deployxa.online](https://signalkept.deployxa.online) runs on Deployxa, built from the repo's Dockerfile and health-checked before traffic switched. The event stream works through its proxy. The current version was shipped by the included release script: it uploads a clean Git export with the Deployxa CLI, waits until `/readyz` reports the released commit, probes the stream, and runs `deployxa rollback previous` on failure. On 27 December the release reported its commit and the stream events arrived 0.69 s apart, so no rollback was needed.
- **Hosted demo:** runs the local reader on fictional mail, with uploads turned off, so anyone can try it without an account.

### Frozen synthetic benchmark

**SignalKept surfaced 21 of 32 buried alerts, 7 times as many as keyword search, at a cost of about 120 harmless messages to review per flood.**

| Reader | Buried alerts surfaced | Harmless messages flagged per flood | Empty floods correctly cleared |
| --- | ---: | ---: | ---: |
| SignalKept local reader | 21 of 32 | 119.8 | 0 of 5 |
| Swiss NCSC keyword search | 3 of 32 | 39.4 | 0 of 5 |

The test has **30 synthetic floods** and 58,710 messages, about 1,957 per flood. The replay is one seeded 600-email flood built for the demo. The test floods are larger, and there the reader flags more for review. The 95% Wilson intervals for alerts surfaced are **48% to 80%** for SignalKept and **3% to 24%** for keyword search. Neither reader correctly cleared any of the 5 empty floods. SignalKept quoted the expected line for **15 of the 21** alerts it surfaced. Training and test data share a synthetic authoring process, so performance on real incidents is unknown. Numbers and every miss: `eval/final-test.json` and `eval/final-test.md`. [Swiss NCSC guidance](https://www.bacs.admin.ch/en/26w6-en)

## Creativity

**The inbox stays visible at both ends of the decision.** One view shows what rose to the top. The other shows what was set aside, why, and lets you search it. When the reader finds nothing, it says so and admits it may have missed something.

![The nothing-hidden replay ends with “We didn’t find one. That isn’t proof there wasn’t one.” and a direct-check step.](https://raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/gallery/06-empty.png)

*An empty result is not a clean bill of health. SignalKept says so and points you to the account itself.*

UtilForge offers a [flood finder](https://utilforge.org/tools/find-email-in-signup-flood). SignalKept focuses on original mail, a quoted line you can check, and published misses.

## Presentation

**You can test it on your own fictional alert.** In **Hide your own alert**, write an imaginary message, bury it in a fresh flood, and see whether it surfaces or stays in the pile. The result also says whether Gemini checked it.

![Hide your own alert: a fictional sign-in notice buried in a fresh flood surfaces, and the result says which checks ran on it.](https://raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/gallery/05-challenge.png)

*Bury a fictional message and see whether it comes back. Sender verification is simulated.*

Every product screen in the video and on this page is the running app with fictional mail, and the diagram is labelled as one.

**Credits.** I built SignalKept with Python, FastAPI, Uvicorn, SQLite, React, TypeScript, Vite and Docker. APIs and services: the Gemini API (optional typed questions), Agentboxd (inboxes and raw originals) and Deployxa (hosting and releases). AI tools: OpenAI Codex wrote code and documentation with me, and Claude Code made the night-theme interface restyle, the demo captures and the gallery cards. Footage was captured with Playwright, and the demo video was assembled with Remotion. The narration is a synthetic text-to-speech voice. Playwright and axe-core checked the interface, and Anthropic design skills informed its design. The benchmark draws on documented flood patterns and Swiss NCSC guidance, with a separate offline SpamAssassin comparison. The repository’s `CREDITS.md` lists dependencies, adapters, fonts, references and licenses.
