# Integration checks

Checked 24 December 2026.

| Link | Probe | Current evidence | Fallback |
|---|---|---|---|
| Agentboxd forwarded original | `make probe-agentboxd` using a synthetic-only message id | API docs confirm raw MIME and the screening hold for forwards. Live check requires a read key and the Gmail forward. | Show holds to the user. Offer original files for local analysis. |
| Decisions API | `make probe-gemini` | Docs confirm Gemini Decision 2, SDK 3.2+ and v1beta. Free quota is account-dependent. Requires a key. | Run the local engine and report mode explicitly. |
| Deployxa SSE | `make probe-sse URL=https://<project>.deployxa.online` | Deployxa documents support for SSE. First hosted check requires approval and an account. | Probe local Uvicorn first. Keep terminal results retrievable independent of streaming. |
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

`make test` covers the local stream, upload retries, archive rejection, a synthetic attached original, held-mail handling, the Agentboxd signature verifier, and fallback after a simulated model disconnect. The Agentboxd HTTP contract test uses constructed fixtures. A Gmail-to-Agentboxd round trip is still pending.

For a local rescue address, add a separate `AGENTBOXD_INBOX_KEY` with inbox provisioning scope and a workspace-scoped `AGENTBOXD_READ_KEY` limited to reading the temporary inboxes and mail. Use **Refresh rescue** for local operation. For deployed automatic updates, register an envelope webhook at `/api/hooks/agentboxd` for `message.received`, `message.enriched`, and `message.released`. Set its secret in the host vault.

Optional trusted-person notices need a separate send and draft key, `AGENTBOXD_NOTIFY_INBOX_ID` for a sending inbox, and `AGENTBOXD_NOTIFY_TO` with the approved recipient addresses. Temporary rescue inboxes receive only.
