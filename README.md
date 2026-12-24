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
