# Credits

- Product brief and entry by the project owner. Code and documentation written for this entry with OpenAI Codex.
- Python 3.11 and the Python standard library, FastAPI, Uvicorn, Google Gen AI Python SDK, uv and Docker.
- Ruff, mypy, import-linter, pytest, Hypothesis, HTTPX and GitHub Actions for checks.
- [Swiss NCSC subscription-bombing guidance](https://www.bacs.admin.ch/en/26w6-en) provides the keyword baseline.
- [HHS HC3 sector alert](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf) describes the attack and its risks.
- [Agentboxd](https://agentboxd.com/docs), [Gemini Decisions](https://aistudio.google.com/docs/decisions-api), [Deployxa](https://deployxa.com/docs/quickstart), and [OpenMotion](https://github.com/nexu-io/openmotion) are the planned service and video integrations. Integration evidence lives in [the check log](docs/integration-checks.md).
- [Payer and Wüest, *Subscription Bombing: Email Under Attack*](https://hexhive.epfl.ch/publications/files/26CACM.pdf) informs synthetic volume and arrival-rate profiles. No corpus records were used.
- Agentboxd's Python SDK verifies webhook signatures. HTTPX calls its read, inbox and draft endpoints. Starlette and python-multipart bound and decode uploads. Python's SQLite module stores short-lived sessions.
