# Decisions

## Phase 0 · 24 December 2026

- Use SignalKept. Exact-name searches in public indexes did not surface a product with that name. Last Alight was the fallback. MailShoal had an email product match, StillCue had a wellness match, and Hushmark had software and App Store matches. The search covered the web, GitHub, App Store, Google Play and Devpost indexes.
- Start in the user-provided empty checkout at `~/Sentence`, on its unborn `main`. The requested `~/SignalKept` path sits outside the writable workspace. Preserve history when preparing that checkout.
- Keep engine, application, adapters and web as import-checked Python packages. Use one process, one HTTP origin and SSE. Put account integrations behind adapters, with replay and local analysis available without accounts.
- Pin Python and dependencies with uv. Keep dependency caches in the workspace and remove inherited virtual environments from project commands.
- Deployxa builds a clean checkout. Use a release branch advanced by CI after evaluation, and check the live commit and streaming before declaring a release healthy.
- Use only fictional mail for hosted model calls. Treat arbitrary upload authentication headers as untrusted. The trust boundary for any future verification is the provenance of the receiver's result as well as the result itself.

## Phase 1 · Synthetic evaluation

- Reopen the ACM article through the [authors' copy](https://hexhive.epfl.ch/publications/files/26CACM.pdf). No public attack corpus download surfaced in the paper or index search. The generator matches the study's rounded average and endpoints using five invented profiles.
- Assign separate text families and sender domains to train, calibration, development and test. Keep test labels and raw bytes in a committed hash manifest before tuning. The default evaluation runs on development data.
- Compare the four Swiss English search terms as case-insensitive whole words across subject and body. Count a result when the alert is shown as found or remains in the review list. Report workload separately as harmless messages kept per flood.
- Report keyword baseline compute time separately from browser arrival time. Public corpus and blind-set results require separate provenance and reporting.

## Phase 2 · Ranking and provenance

- Train sparse logistic regression on character 3-grams and 4-grams, list headers, and coarse event and invitation signals. Fit a Platt calibration and a recall-first review threshold on the separate calibration families. Retain a readable JSON model and a reproducible training command.
- Treat receiver authentication as unknown for arbitrary uploads and forwarded originals. An authserv-id string can be forged. For trusted fixtures, require DMARC pass and a passing, exactly aligned SPF or DKIM identity. Strict alignment can leave legitimate forwarded mail unconfirmed.
- In model mode ask a fixed set of typed questions and select a quote by index from supplied visible lines. A fixed code path owns the displayed reason, state and sender verdict. The model can never call anything on a user's behalf.
- Report the remaining local miss and incomplete model measurements in the artifacts. The in-repo Gemini adapter shape test uses a constructed response. A recorded service response and calibrated second-pass thresholds still require live calls.
