# Devpost fields

| Field | Value |
| --- | --- |
| Project name | SignalKept |
| Tagline (elevator pitch, shows on the gallery tile) | Finds the bank or login alert hidden in a flood of sign-up emails. |
| Project story | Paste [page.md](page.md) as is. Its images load from `raw.githubusercontent.com/rahulgunwanistudy-2005/Sentence/main/docs/...`. Check the preview: if an image does not render, upload the same file from `docs/` at that spot. |
| Built with | Python, FastAPI, Uvicorn, SQLite, React, TypeScript, Vite, Docker, Playwright, axe-core, Remotion, OpenAI Codex, Claude Code |
| Code link | https://github.com/rahulgunwanistudy-2005/Sentence |
| Try it out / live URL | https://signalkept.deployxa.online (Deployxa; verified on 2026-12-26: page, replay, pile search and event stream). Also add the code link. |
| Demo video | Pending the owner's upload. YouTube or Vimeo, public, embedding on, at most 3:00. Check the submission preview signed out. |
| Track | AI, Agentic Systems, Cybersecurity, and Dev Tools. Select it in **Additional Info**, under **Sponsor / Special Prizes**. |
| Team | Attach and verify the solo entrant through Manage Team. Confirm eligibility and registration. |
| Cover and gallery | Use the real frames and captions in [gallery.md](gallery.md). Cover: `01-cover.png`. |
| Custom questions and uploads | Unverified. Inspect the signed-in form. |

Character counts: name 10, tagline 66.

The cover keeps the short line "600 emails. One that matters." The tagline field says what it does and for whom, because that is the text a judge reads on the tile.

## Bonus decisions

- **Agentboxd.** Eligible to opt in: a Gmail forward-as-attachment round trip passed live on 27 December (held, reported, released, original found). Webhooks and temporary addresses are covered by contract tests only. Check the prize terms first.
- **Deployxa (Best Use of Deployxa).** Eligible to opt in: the project is deployed and verified at https://signalkept.deployxa.online. Check the prize terms in the form before selecting it. The scripted release passed on 27 December; rollback is wired but has not been triggered.
- **OpenDesign.** Leave unchecked. The submitted video is assembled with Remotion, not OpenMotion. Opt in only if the final cut is made in OpenMotion by a route that meets "from a prompt or reference video", and then name that route in the credits.
- **Extra forms.** Check the actual form for any additional requirements.

## Disclosure check before submitting

- If the uploaded video uses the synthetic placeholder voice instead of the owner's narration, add one sentence to the page credits: "The narration is a synthetic text-to-speech voice." The rules ask the story to list every AI tool used.

## Testing instructions

Clone https://github.com/rahulgunwanistudy-2005/Sentence. Run `make setup` and `make run`. Open the local URL in the README and choose **Find the alert**. Open the set-aside pile and search for "password". Open **How well it works** to see the frozen benchmark and its misses. Replay needs no sign-in or provider key.

Check for green **Submitted** status before **December 26, 2026 at 5:00 PM EST**, or **December 27 at 3:30 AM IST**. [Requirements audit](../01-requirements.md) [GenHacks](https://genhacks-open.devpost.com/)
