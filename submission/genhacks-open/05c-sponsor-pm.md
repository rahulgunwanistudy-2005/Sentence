## Our product's job here

Agentboxd supplies a temporary inbox for forwarded originals. Deployxa is the intended public host for the Docker release. OpenMotion is the intended editor and exporter of the demo video. The optional Gemini Decisions API can refine the ranking of fictional mail.

## Answers

1. Agentboxd has the strongest product role. It gives a user without local files a place to forward originals, then the adapter fetches the original MIME for the same reader. Deployxa serves the public app if released. OpenMotion does production work on the demo. The local reader and all recorded results run independently.
2. The 2:05–2:25 diagram names Agentboxd and Deployxa after the replay. The challenge explicitly says Gemini did not check the message. The storyboard shows no live sponsor interaction. OpenMotion production evidence could be provided in the credits and by an editable project artifact after verification.
3. The page names all three implemented paths. For Agentboxd, link signed webhooks and name the original MIME download, `GET /v1/messages/:id/raw`. The provider may hold an email forwarded as an attachment, which makes a controlled round trip and any required provider-side release important. Deployxa documents Docker hosting, health checks and rollback. The Gemini Decisions API supports typed answers with probabilities and a choice from fixed options, which fits the adapter’s line-selection design. [Agentboxd API reference](https://agentboxd.com/docs/api) · [Agentboxd webhooks](https://agentboxd.com/docs/webhooks) · [Deployxa Docker guide](https://deployxa.com/deploy/docker) · [Gemini Decisions API](https://aistudio.google.com/docs/decisions-api)
4. I can find the code in under a minute from the map. Add the evidence file’s exact line references and link the Agentboxd contract test at `tests/test_backend.py:117`. This lets a judge see immediately what that test proves.
5. The event specifically calls for an OpenMotion demo made from a prompt or reference video. A smoke export is evidence of tool operation. The qualifying workflow for the actual demo still needs its own record. I found no substantiated claim that the entry uses a recently launched Agentboxd or Deployxa feature. [GenHacks sponsor prizes](https://genhacks-open.devpost.com/)
6. I would feature the demo as an example of local email triage and honest evaluation. A sponsor case study needs a verified forwarded original, public deployment or qualifying video workflow, depending on the prize.
7. The draft is candid about pending checks. Keep the local results attributable to the local reader. Credit OpenMotion with the observed production role after verification. Use of Gemini Decisions does not correspond to a listed GenHacks sponsor prize.

## Scores

P7 sponsor tech central and named precisely: 1 — The Agentboxd intake path is concrete. The judged replay exercises local processing independently of every sponsor.

P8 sponsor tech visible in the video and verifiable in code: 1 — The adapters are easy to find. The diagram names planned paths and the captures prove local operation.

## Fixes (most important first)

1. `fields.md` and closing credits: Retain conditional prize selections. Add OpenMotion only after recording how the actual demo was made and verifying its output. Keep any unverified prize unselected.
2. `readme-judge-map.md`: Add `agentboxd.py:70` and `:81`, `web/app.py:385`, and `scripts/release.py:54` and `:103` as direct code links. Label the test and release evidence by environment.
3. `page.md`: Name the original MIME endpoint and clearly state the live forwarding and Deployxa verification status beside the relevant claims.
