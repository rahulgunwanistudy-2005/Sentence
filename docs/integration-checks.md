# Integration checks

Checked 24 to 27 December 2026.

| Link | Probe | Current evidence | Fallback |
|---|---|---|---|
| Agentboxd forwarded original | `make probe-agentboxd` using a synthetic-only message id | Passed on 2026-12-27. A fictional original forwarded from Gmail as an attachment was held by screening (`partially_screened`); the probe got HTTP 409 and reported it as withheld. After release in the dashboard, the probe found the attached original in the raw MIME. An inline Gmail forward was correctly rejected, because it carries no attached original. | Show holds to the user. Offer original files for local analysis. |
| Decisions API | `make probe-gemini` | Passed on 2026-12-27: the probe returned a validated probability. `make eval-model` on 5 synthetic development floods (405 messages) found 5 of 5 alerts with 50 model calls in full mode and kept 0 harmless messages, matching the local reader ([results](../eval/model-results.json)). | Run the local engine and report mode explicitly. |
| Deployxa SSE | `curl -N https://signalkept.deployxa.online/api/probe/events` | Passed on 2026-12-26: both probe events arrived about 0.94 s apart through the proxy. The probes now send a named user agent, because Cloudflare rejects the default Python one with error 1010. | Probe local Uvicorn first. Keep terminal results retrievable independent of streaming. |
| OpenMotion | Export a short clip from the browser studio or local install and inspect it | Studio documented. Export pending access and an actual render. | Use the owner's standard assembly kit if the export fails and omit the prize claim. |

For the Agentboxd probe, use an original with subject `SignalKept test original` and body `Your fictional transfer was approved.`, forward it as an attachment from Gmail, and set `AGENTBOXD_PROBE_MESSAGE_ID` to the ID on the forwarded message's Agentboxd page. Release a held test message in the dashboard. The probe checks the MIME attachment in memory and reports only whether the marker was found.

- [GenHacks rules](https://genhacks-open.devpost.com/rules)
- [Agentboxd API and screening](https://agentboxd.com/docs/api#screening)
- [Gemini Decisions documentation](https://aistudio.google.com/docs/decisions-api)
- [Deployxa Git deployment and CLI upload caveat](https://deployxa.com/docs/quickstart)
- [Deployxa API hosting claims](https://deployxa.com/use-cases/apis)
- [OpenMotion browser studio](https://open-design.ai/studio/agent?mode=motion)

The local Docker daemon started successfully. The first build stalled pulling `python:3.11-slim` at the Docker Hub TLS handshake. The fallback for this machine is the same FastAPI process under uv. A successful local stream does not establish behavior at the Deployxa proxy.

A loopback probe received both events with a 0.652 second gap. The expected gap is set by `probe_events` in `signalkept/web/app.py`. This measured transport check uses `scripts.probes.sse`.

## Backend check

`make test` covers the local stream, upload retries, archive rejection, a synthetic attached original, held-mail handling, the Agentboxd signature verifier, and fallback after a simulated model disconnect. The Agentboxd HTTP contract test uses constructed fixtures. A live Gmail-to-Agentboxd round trip passed on 2026-12-27 (see the table); signed webhooks and temporary-address creation have not been exercised live.

For a local rescue address, add a separate `AGENTBOXD_INBOX_KEY` with inbox provisioning scope and a workspace-scoped `AGENTBOXD_READ_KEY` limited to reading the temporary inboxes and mail. Use **Refresh rescue** for local operation. For deployed automatic updates, register an envelope webhook at `/api/hooks/agentboxd` for `message.received`, `message.enriched`, and `message.released`. Set its secret in the host vault.

Optional trusted-person notices need a separate send and draft key, `AGENTBOXD_NOTIFY_INBOX_ID` for a sending inbox, and `AGENTBOXD_NOTIFY_TO` with the approved recipient addresses. Temporary rescue inboxes receive only.

## First deployment

The public demo has run at https://signalkept.deployxa.online since 2026-12-26. It was created in the Deployxa dashboard from the public Git URL; Deployxa detected the Dockerfile, picked port 8000 from `EXPOSE`, and health-checked the container before switching traffic. A signed-out browser check passed the replay, the pile search and the event stream. The scripted release below has shipped it since 2026-12-27. A push to `main` also starts a Deployxa build through the Git webhook.

Configure the Deployxa project for Dockerfile builds on port 8000 with `/readyz` as the health endpoint. Add the provider keys in the project vault. In GitHub's production environment, set the scoped `DEPLOYXA_TOKEN` secret and the `DEPLOYXA_PROJECT_ID` and `DEPLOYXA_URL` variables. Run the release workflow after the owner's approval. After the first healthy deployment, enable `DEPLOYXA_AUTO_RELEASE=1` if subsequent passing commits should release automatically.

The job rebuilds and tests the project, exports an allowlisted set of committed files to a fresh directory, deploys that directory, and checks the live commit, HTML response and SSE first-byte spacing. On smoke failure with a previous healthy release, it attempts rollback and rechecks the prior commit. A scripted rollout passed on 2026-12-27 (Deployxa v4): `/readyz` reported the released commit and the stream events arrived 0.685 s apart. Rollback was not triggered because the release passed. The run found three quirks in Deployxa CLI 1.0.8, now handled in `scripts/release.py`: `deploy --watch` only watches files and never uploads; a `DEPLOYXA_TOKEN` read from the environment is sent without its `Bearer` prefix; and rollback aliases need a linked folder.

## Local container evidence

The final local load trial ran the hardening commit in an ARM64 Docker container with a 512 MiB limit. The recorded peak, admission counts and SSE spacing are in [the load result](../eval/container.json). The Docker import, readiness, frontend, and production-style event stream passed locally. Deployxa proxy and rollback remain live-account checks.

## Blind authors

Keep independent fictional originals in an ignored local folder. The manifest is a JSON array of relative `.eml` paths in that folder. Run `.venv/bin/python -m scripts.evaluate_blind PATH/manifest.json` from the project directory. The script inserts each alert at a different seeded location in a fictional batch and records counts in `.cache/blind-report.json`. Keep these results separate from the generator's frozen benchmark. A single in-repo dry run checked the command path with an invented input. No independent author originals have been supplied yet.
