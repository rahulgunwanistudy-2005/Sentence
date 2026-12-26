# 05c Sponsor PM review (draft, post-restyle pack)

## Our product's job here
Agentboxd gives a flooded user a temporary rescue address. It verifies signed webhooks and fetches the original MIME so SignalKept can read it. Deployxa is the planned host. OpenMotion (OpenDesign) edits the video. None of the three is the hardest part. The local reader carries the demo, and every sponsor path is optional, with its live check pending.

## Answers
1. Agentboxd's job is intake of forwarded originals. Deployxa's job is release and hosting. OpenMotion's job is the video edit. The hard part is the local ranking, so we are side paths, not decoration. The code is real and the page says honestly that the live paths are pending.

2. No sponsor product is shown working on screen. Agentboxd appears only as a dashed "optional" node on the s08 diagram (2:05–2:25), and the narration calls it "separate from the local run shown here." Deployxa never appears. OpenMotion is invisible by nature. The finished video is the proof, but nothing on the page says which qualifying route was used.

3. The Agentboxd names are correct and current. `GET /v1/messages/:id/raw`, temporary inboxes and signed webhooks all match agentboxd.com/docs/api, and so do the code's `X-Mailroom-*` headers and the `ttl_seconds: 86_400` limit. The page leaves out the most interesting fit: our Screening feature. Mail forwarded as an attachment is held (`partially_screened`) and `/raw` answers 409. The adapter counts held messages (`agentboxd.py:122-131`), and the tray says "N forwarded batches are held by Agentboxd" (`Tray.tsx:127-128`). Deployxa is named only as a "release workflow." "OpenDesign," the brand that runs the prize, appears nowhere.

4. Yes, in under a minute. The `agentboxd.py#L70-L101` and `release.py#L54-L68` anchors are accurate. `app.py#L385` lands mid-function, and the route decorator is on line 378. `test_backend.py#L117` is the synthetic contract test, as labelled.

5. Screening and temporary inboxes are current Agentboxd features, but the page doesn't say so. For OpenDesign, the event's software route asks for a video made with OpenMotion "from a prompt or reference video." The evidence says an editable timeline was imported, then edited natively and exported. Whether that qualifies is UNVERIFIED.

6. Not yet. With one live round trip (a synthetic Gmail forward, held, released by the user, original line surfaced) I would feature it. "A rescue tool that respects our screening hold" is a story we would tell. Without that round trip it is a well-written adapter with mocked HTTP.

7. Nothing false or annoying. The names are spelled right, and no competitor sits in the main flow. Gemini Decisions is optional and labelled. The one drift is the 08-architecture subtitle: "forwarded mail all go through the same reader" states as fact a path whose live check is pending. The dashed-box legend softens this, but a skimmer reads the subtitle first.

## Scores
P7 sponsor tech central and named precisely: 1. Agentboxd is named precisely, but all sponsor tech is optional. Screening goes unmentioned, Deployxa is named vaguely and OpenDesign not at all.
P8 sponsor tech visible in the video and verifiable in code: 1. The code links are fast and accurate, but no sponsor product is ever shown working on screen.

## Fixes (most important first)
1. Agentboxd live check, before opting in: run `make probe-agentboxd` with the synthetic forward. If it passes, add a 10 s scene after s04 showing the rescue address, the "held by Agentboxd" notice, the release, and the original line surfaced. If it does not pass by the deadline, do not opt into Best Use of Agentboxd or Best Use of Deployxa (H8). Leave the text unchanged.
2. page.md, Technical execution: after "signed webhooks", add: "Forwarded mail arrives held by Agentboxd screening. SignalKept reads nothing held, counts it, and tells the user how many batches wait for their release."
3. page.md, Credits: replace "assembled in OpenMotion" with the exact route, for example "edited and exported in OpenDesign's OpenMotion studio". Opt into Best Use of OpenDesign only after the owner confirms that the import-and-edit route meets "from a prompt or reference video."
4. page.md, Deployxa sentence: name the steps. "`deployxa deploy --watch`, a `/readyz` commit match, an SSE probe, and `deployxa rollback previous` on failure."
5. readme-judge-map.md: change `app.py#L385` to `#L378`. Add links to `signalkept/adapters/agentboxd.py#L122-L131` and `frontend/src/Tray.tsx#L127-L128` for held-mail handling.
6. 08-architecture.png: change the subtitle to "Replay and uploaded originals go through the same reader. Forwarded mail takes the same path once live." Add "Diagram" to the HOW IT WORKS eyebrow.
