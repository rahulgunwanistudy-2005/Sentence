# Decisions

## Phase 0 · 24 December 2026

- Use SignalKept. Exact-name searches in public indexes did not surface a product with that name. Last Alight was the fallback. MailShoal had an email product match, StillCue had a wellness match, and Hushmark had software and App Store matches. The search covered the web, GitHub, App Store, Google Play and Devpost indexes.
- Start in the user-provided empty checkout at `~/Sentence`, on its unborn `main`. The requested `~/SignalKept` path sits outside the writable workspace. Preserve history when preparing that checkout.
- Keep engine, application, adapters and web as import-checked Python packages. Use one process, one HTTP origin and SSE. Put account integrations behind adapters, with replay and local analysis available without accounts.
- Pin Python and dependencies with uv. Keep dependency caches in the workspace and remove inherited virtual environments from project commands.
- Deployxa builds a clean checkout. Use a release branch advanced by CI after evaluation, and check the live commit and streaming before declaring a release healthy.
- Use only fictional mail for hosted model calls. Treat arbitrary upload authentication headers as untrusted. The trust boundary for any future verification is the provenance of the receiver's result as well as the result itself.
