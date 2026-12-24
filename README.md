# SignalKept

**600 emails. One that matters.**

SignalKept finds important alerts in a subscription flood. The build uses fictional mail.

```sh
make setup
make test
make run
```

[Phase 0 checks](docs/integration-checks.md) · [Decisions](DECISIONS.md) · [Credits](CREDITS.md)

## Evaluation

Run `make eval` for the synthetic development benchmark. The script writes [results](eval/results.json) and the [miss log](eval/MISSES.md). The test split is [frozen by SHA-256](eval/test-manifest.json).

Run `make train` to rebuild the portable local classifier. Gemini uses a fixed [typed question set](signalkept/adapters/gemini.py). Model-only and full-engine evaluation need live API calls.

## Run SignalKept

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) after `make run`. The demo reads seeded originals. Try the empty and several-alert replays, search the set-aside pile, or write an invented alert for a fresh flood. Add credentials through `.env` using the placeholder names in `.env.example`.

`make test` checks the engine and TypeScript. Install Chromium with `npm --prefix frontend exec -- playwright install chromium` and run `make test-web` for the browser journeys and axe checks.

[Design choices](DESIGN.md) · [Three screenshot review rounds](docs/design/REVIEW.md) · [Deployment and integrations](docs/integration-checks.md)
