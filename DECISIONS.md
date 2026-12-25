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

## Phase 3 · Sessions and integrations

- Use two bounded async workers, with a priority queue for incoming rescues and separate ordering by local suspicion for model requests. Publish a local result before second-pass work, then update it as answers arrive. Use a shared request and token budget, a run deadline, and a circuit breaker. Model work is currently limited to ten prioritized emails per run.
- Keep SQLite session data for 24 hours. Session URLs contain 192 bits of random capability material. Disable access logs, omit session identifiers from stage logs, and keep API responses out of browser and proxy caches. Raw uploads live in bounded memory for processing. Persist the plain-text result fields needed by the review pile.
- Opt-in public challenge text is treated as fictional and is never cached. Synthetic canned replay caches only validated probabilities and candidate indices. Uploaded and forwarded originals use the local engine.
- Use an inbox-provisioning Agentboxd key separately from the read key. Outbound notices require a separate configured sender and an allowlisted trusted recipient. Explicit approval is tied to the draft content hash.
- Use signed webhook envelopes and reread current inbox state. A blocked or held attachment remains visible as missing coverage. The test suite uses constructed API fixtures. Live Gmail-forward and proxy checks require the account and approved deployment.

## Phase 4 · Product and release

- Use one tiny inbox mark per message in the 600-message replay. Animate a single layer as server results replace the inbox with the messages that remain. Keep the marks decorative to assistive technology and announce the count and result separately.
- Use a condensed display face and a readable body face, with one blue tray and an amber treatment for failed sender authentication. The result includes actionable account guidance and a route back to the searchable pile. Record the three desktop and mobile review rounds in `docs/design/`.
- Use a Vite production bundle served by FastAPI. The release job runs the checks again and uploads a clean, allowlisted archive of the checked Git revision. The clean export holds a commit stamp, and the smoke test checks both readiness and separate SSE delivery. Production auto-release is opt-in and the first public deploy requires the owner's approval.

## Phase 5 · Review and validation

- Address the independent reviewers' findings before the frozen test. Train with generic subjects and greetings shared across labels, fit probability calibration on held training families, and select the review cutoff on development to balance recall and the number of harmless messages retained.
- Measure sensitivity with the greeting stripped and the greeting alone. Both are development diagnostics. Score the committed test once and keep its miss log separate. Record a later reproduction separately and include the reason.
- Add an offline hard-ham check. Its spam labels cannot establish alert recall or confirm that every retained message was harmless.
- Store signed Agentboxd event receipts before acknowledging delivery. A successful rescue write consumes the receipts for fully ingested messages. Retry an unread receipt within bounded backoff and retain the explicit manual refresh action.
- Enable an opt-in live comparison on a fixed synthetic cohort. Until real API calls and calibration are recorded, publish the missing model metrics as pending.

## Phase 6 · Submission assets

- Use the owner's submission skill for source checking, draft, capture, independent review and editor revisions. Keep the narrated version and event filing separate from the captioned local draft.
- Use the pinned OpenMotion application in an isolated workspace. Import the actual capture timeline, apply the reviewed edit inside OpenMotion, and export the resulting revision. Keep the editable archive and exported video local.
- Present the frozen test with its misses and review workload. The evidence screen and proof card use the recorded JSON. Keep live sponsor claims conditional until their individual checks run.
- Create the requested `~/SignalKept` checkout from the committed local history. Leave the original working directory available and keep all credentials out of the clone.
