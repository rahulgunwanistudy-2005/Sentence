# SignalKept

**600 emails. One that matters.**

SignalKept finds alerts buried in a subscription flood and shows the original lines worth checking.

![SignalKept surfaces an original alert in a fictional flood](docs/demo/payoff.gif)

## Try it

```sh
make setup
make run
```

Open [SignalKept locally](http://127.0.0.1:8000), choose **Find the alert**, and open the set-aside pile. Try the empty and several-alert scenarios, or write a fictional message and see whether it surfaces.

Or try the hosted demo: [signalkept.deployxa.online](https://signalkept.deployxa.online). It runs on Deployxa with uploads turned off. The replay requires no account. The hosted submission video is pending. [Submission pack](submission/genhacks-open/README.md)

## Results

<!-- evaluation:start -->
30 synthetic floods. Intervals are 95% Wilson confidence intervals.

| Reader | Alerts surfaced | 95% interval | Harmless messages kept per flood |
| --- | ---: | ---: | ---: |
| Swiss keyword search | 3 of 32 | 3% to 24% | 39.4 |
| SignalKept local | 21 of 32 | 48% to 80% | 119.8 |

Median first pass on 1,000 messages was 472 ms on Apple M1 over 7 runs. [Performance record](eval/performance.json)

[Machine-readable results](eval/results.json) · [Misses](eval/MISSES.md)
<!-- evaluation:end -->

The test is synthetic. Sender and template families are held apart, but the test shares an authoring process with the training set. The [greeting sensitivity check](eval/results.json) measures one shortcut the original model learned. The [public hard-ham check](eval/ood.json) estimates review workload on unrelated public mail with no alert labels. Blind authoring and live model evaluation remain pending.

## How it works

```mermaid
flowchart LR
    A[Seeded replay] --> B[Bounded intake]
    C[Original email files] --> B
    D[Agentboxd rescue address] --> B
    B --> E[Parse and estimate flood window]
    E --> F[Group and rank locally]
    F --> G[Prioritized Gemini questions for fictional mail]
    F --> H[Private result and searchable pile]
    G --> H
    H --> I[SQLite and streamed browser updates]
```

The [engine](signalkept/engine/) owns parsing, receiver provenance, ranking and quote selection. The [Gemini adapter](signalkept/adapters/gemini.py) asks fixed typed questions and returns probabilities and a line index. The [Agentboxd adapter](signalkept/adapters/agentboxd.py) provisions temporary inboxes and reads forwarded originals. The [Deployxa release job](.github/workflows/release.yml) gates a clean Git export with checks, then probes the live revision and event stream.

## Reproduce and inspect

| Check | Command or evidence |
| --- | --- |
| Python, architecture and TypeScript | `make test` |
| Browser journeys and axe | `npm --prefix frontend exec -- playwright install chromium`, then `make test-web` |
| Training and development results | `make train`, then `make eval` |
| Frozen test | [Manifest](eval/test-manifest.json), [first recorded run](eval/final-test.json), [misses](eval/final-test.md) |
| Local speed and memory  | `make measure`, [browser timing](eval/browser.json), [Docker load](eval/container.json) |
| Blind author set | `python -m scripts.evaluate_blind PATH/manifest.json` from the project environment, with independent fictional .eml files |
| Live model comparison | `make eval-model` with a free-tier Gemini key and synthetic mail |
| Product and security review | [Design](DESIGN.md), [three screenshot rounds](docs/design/REVIEW.md), [independent review](docs/review-findings.md) |

`make eval` rescores development and assembles the recorded evidence. To independently reproduce the frozen local test, run `.venv/bin/python -m scripts.evaluate --final --reproduction-reason 'Independent reproduction'`. It keeps the original result.

## Limits and privacy

Uploads and forwarded mail are analyzed locally to the instance running the reader. Public hosted uploads are disabled by default. The model receives fictional replay or challenge messages. Real mail copies, message text and account keys do not belong in the repository.

Result links expire after 24 hours. The app keeps displayed excerpts for that period. Uploaded or forwarded receiver headers are unconfirmed, and the verified sender badge in a replay is a simulation. The live inbox sources estimate flood timing from the supplied batch. Check critical accounts directly through their official app or website, including when the app finds nothing.

[Provider setup and release checks](docs/integration-checks.md) · [Decisions](DECISIONS.md) · [Credits](CREDITS.md)
