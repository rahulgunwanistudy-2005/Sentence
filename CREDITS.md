# Credits

- Product brief and entry by the project owner. Code and documentation written for this entry with OpenAI Codex. The night-theme interface restyle, demo captures and gallery cards were made with Claude Code. The demo video was assembled with Remotion; its narration is a synthetic text-to-speech voice (macOS `say`).
- Python 3.11 and the Python standard library, FastAPI, Uvicorn, Google Gen AI Python SDK, uv and Docker.
- Ruff, mypy, import-linter, pytest, Hypothesis, HTTPX and GitHub Actions for checks.
- [Swiss NCSC subscription-bombing guidance](https://www.bacs.admin.ch/en/26w6-en) provides the keyword baseline.
- [HHS HC3 sector alert](https://www.hhs.gov/sites/default/files/email-bombing-sector-alert-tlpclear.pdf) describes the attack and its risks.
- [Agentboxd](https://agentboxd.com/docs), [Gemini Decisions](https://aistudio.google.com/docs/decisions-api), and [Deployxa](https://deployxa.com/docs/quickstart) support inbox intake, ranking refinement, and hosting. Live verification is recorded in [the check log](docs/integration-checks.md).
- [Payer and Wüest, *Subscription Bombing: Email Under Attack*](https://hexhive.epfl.ch/publications/files/26CACM.pdf) informs synthetic volume and arrival-rate profiles. No corpus records were used.
- Agentboxd's Python SDK verifies webhook signatures. HTTPX calls its read, inbox and draft endpoints. Starlette and python-multipart bound and decode uploads. Python's SQLite module stores short-lived sessions.
- React, TypeScript and Vite build the UI. Manrope, Instrument Serif and JetBrains Mono are bundled via Fontsource under their open font licenses. Playwright and axe-core check interaction and accessibility.
- Anthropic's [frontend-design, theme-factory, canvas-design and webapp-testing skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070) at the requested commit informed the design process. Original licenses are preserved.
- Proton Mail's documentation and Monzo's account guidance informed hierarchy and action copy. SignalKept's visuals were designed for this project.
- The [Apache SpamAssassin hard-ham corpus](https://spamassassin.apache.org/old/publiccorpus/readme.html) was used offline for the out-of-distribution count. Copyright in the messages remains with their authors. The repository contains aggregate results only.
- The owner's hackathon-submission skill guided the submission draft, independent review and scripted Chrome capture. FFmpeg processed captures and generated the README GIF.
- [OpenMotion](https://github.com/nexu-io/openmotion) 0.2.1 imported the native demo timeline and applied the caption revision. Its local HyperFrames renderer and GSAP runtime were used for the export workflow. The footage comes from SignalKept running locally, and the authoring bundle contains no music or generated speech.
- The night-sky visual direction references [Qyverix Mail: Calm, fast, and yours](https://dribbble.com/shots/28001851-Qyverix-Mail-Calm-fast-and-yours) by Qyverix Software Solutions, and the before/after framing references [AI Inbox Triage](https://dribbble.com/shots/28003041-AI-Inbox-Triage-47-Unread-to-6-Decisions) by Muhammad Annas, both on Dribbble. No assets were copied.
