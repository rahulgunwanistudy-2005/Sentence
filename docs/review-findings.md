# Independent review

Two fresh Codex reviewers examined the local Phase 4 build. The engineering reviewer inspected the code and checked the development benchmark. The nontechnical reviewer used the local app in Chrome, opened the pile, ran the three outcomes and tried a fictional sign-in alert.

| Finding | Change |
| --- | --- |
| Shared greetings leaked a synthetic positive-class signal. | Balanced greeting and subject patterns during training, tuned the review threshold on development, and published removal and greeting-only sensitivity checks. Kept the committed test fixtures intact. |
| A stale private result could survive navigation to another rescue. | Clear private display state and check the active session on stream and fallback events. |
| An acknowledged webhook could lose work on restart. | Persist signed event receipts before responding, retry with backoff, and consume receipts in the same transaction that saves the completed result. Parse hold and incomplete coverage separately. |
| A slow configuration response could misstate what goes to Gemini. | Wait for configuration before a challenge and send the confirmed consent mode with it. Show a configuration error if the request fails. |
| The early inbox count briefly showed zero. | Show a loading count while the real preview count is unavailable and cache the seed count on the server. |
| A possible callback number could become tappable on mobile. | Disable HTML telephone detection and keep quote content as text. Failed sender checks get restrained styling and advice to use independently obtained contact details. |
| The next action assumed the alert was about banking. | Tell the reader to check the relevant account directly. Give the number-on-card instruction for banking. |
| The release flow trusted orderly CLI exits and an arbitrary branch. | Restrict release to main, check the live commit even after a failed or timed-out watch, and verify the previous commit after rollback. |

The judge review used a loopback address. Agentboxd forwarding, live Gemini calibration, Deployxa rollout and rollback, and the Moto G85 still need their own checks.
