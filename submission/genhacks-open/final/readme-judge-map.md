## For judges

**SignalKept** surfaces the original line worth checking when a subscription flood buries an alert. The hosted video and verified public demo link are pending.

**Quick test after setup.** Run `make setup` and `make run`. Once the app opens, choose **Find the alert**, read the fictional transfer line, then open **Review 599 set aside** and search for a password message. Replay needs no account. Select **How well it works** to compare alert recovery and review workload.

| Criterion | Where to see it |
| --- | --- |
| Impact | Replay shows the buried alert and points to official account channels. [HHS account-alert examples](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf) |
| Technical execution | [Bounded rescue workflow](signalkept/application/rescue.py), [ranking and outcomes](signalkept/engine/rank.py), [frozen result](eval/final-test.json) and [misses](eval/final-test.md). |
| Creativity | Open the set-aside pile and try a fictional alert. [Pile view](frontend/src/Pile.tsx#L7-L13) and [challenge request](signalkept/web/app.py#L278). |
| Presentation | Try the empty scenario and inspect the benchmark trade-off. [Design evidence](docs/design/REVIEW.md) and [browser journey](frontend/tests/journeys.spec.ts#L50-L80). |

[Gemini Decisions](signalkept/adapters/gemini.py#L105) provides optional refinement for fictional mail. Agentboxd handles [temporary inboxes and raw originals](signalkept/adapters/agentboxd.py#L70-L101) and [webhook intake](signalkept/web/app.py#L385). The [Agentboxd test](tests/test_backend.py#L117) uses a synthetic fixture. The Deployxa workflow packages a clean export and [checks the release](scripts/release.py#L54-L68). Live provider and deployment checks are pending. [Integration check log](docs/integration-checks.md)
