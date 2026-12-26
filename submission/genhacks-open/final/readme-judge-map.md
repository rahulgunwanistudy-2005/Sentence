## For judges

**SignalKept** finds the bank or login alert hidden in a flood of sign-up emails and shows its original line. Code: this repository. Live demo: https://signalkept.deployxa.online. The hosted video is pending.

**Quick test after setup.** Run `make setup` and `make run`. Once the app opens, choose **Find the alert** and read the fictional transfer line. Open **Review 599 set aside** and search for "password". Replay needs no account or key. Select **How well it works** to compare alert recovery and review workload.

| Criterion | Where to see it |
| --- | --- |
| Impact | Replay shows the buried alert and points to official account channels. [HHS sector alert](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf) |
| Technical execution | [Bounded rescue workflow](signalkept/application/rescue.py), [ranking and outcomes](signalkept/engine/rank.py), [frozen result](eval/final-test.json) and [misses](eval/final-test.md). |
| Creativity | Open the set-aside pile and try a fictional alert. [Pile view](frontend/src/Pile.tsx#L5-L13) and [challenge request](signalkept/web/app.py#L278). |
| Presentation | Try the empty scenario and inspect the benchmark trade-off. [Design evidence](docs/design/REVIEW.md) and [browser journey](frontend/tests/journeys.spec.ts#L50-L80). |

**Optional providers (see the [integration check log](docs/integration-checks.md)):**

- [Gemini Decisions](signalkept/adapters/gemini.py#L105) asks fixed questions about fictional mail only. Live check passed on 27 December: 5 of 5 alerts on 5 synthetic floods ([results](eval/model-results.json)).
- Agentboxd (live Gmail forward passed on 27 December): [temporary inboxes and raw originals](signalkept/adapters/agentboxd.py#L70-L101), [webhook intake](signalkept/web/app.py#L378), [held-mail counting](signalkept/adapters/agentboxd.py#L122-L131) and the [tray notice](frontend/src/Tray.tsx#L127-L128). The [Agentboxd test](tests/test_backend.py#L117) uses a synthetic fixture.
- Deployxa: hosts the [live demo](https://signalkept.deployxa.online), built from the Dockerfile. The [release script](scripts/release.py#L61-L76), run on 27 December, packages a clean export, waits until the live commit matches, and rolls back on failure.
