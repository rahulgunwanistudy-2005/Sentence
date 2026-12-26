# SignalKept demo script

## The five lines

1. **Person and moment.** Maya (fictional) has a bank transfer alert buried in a sudden wave of sign-up emails.
2. **Flip.** Treat the flood as a search for the one message that needs attention.
3. **Payoff.** One click moves the original transfer line into the review tray.
4. **Proof.** On the frozen synthetic test the local reader surfaced 21 of 32 buried alerts. Keyword search surfaced 3 of 32. The cost, about 120 harmless messages to review per flood against 39, is on the same card.
5. **Tagline.** 600 emails. One that matters.

## Storyboard

Planned length about 2:00 (estimated at 2.75 words per second, the owner's likely pace; the TTS placeholder runs a little faster). The limit is 3:00. Footage is the working local product, captured with Playwright. Captions on, no music. Owner narration is pending; the current rough cut uses a TTS placeholder voice.

Footage clips are 6.7 to 9.6 s long. Scenes were shortened so each clip holds its last frame for about 3 to 6 s instead of 10 to 14 s.

| Time | Scene | On screen | Narration |
| --- | --- | --- | --- |
| 0:00–0:06 | s01 title | SignalKept. "Find the alert buried in an inbox flood." "For people caught in a sudden inbox flood." | SignalKept helps you find the alert buried in a sudden inbox flood. |
| 0:06–0:18 | s02 statement | Kicker "Maya (fictional)". "Her bank transfer alert is buried in a wave of sign-up emails." The real 600-tile inbox shot on the right. Source line: HHS HC3. | Maya’s inbox fills with sign-up emails. Somewhere in the flood is an alert about a bank transfer. The thing she needs is the line that tells her what happened. |
| 0:18–0:33 | s03 footage | Label "Find the alert". 600-tile inbox, click, zoom on "Your bank transfer was approved." with the simulated-verification badge. | This is the running app with 600 fictional emails. I click Find the alert. One message rises into the review tray. Your bank transfer was approved. Sender verification is simulated. The advice is to check the account directly. |
| 0:33–0:45 | s04 footage | Label "Set aside, not deleted: “password” finds resets in 5 languages". Pile, search "password", open a reset request. | The other 599 are set aside, not deleted. I search for password. Reset requests come back in 5 languages. Each row shows why it landed here. |
| 0:45–1:00 | s05 footage | Label "Hide your own alert". Type an imaginary sign-in notice, submit, zoom on the result and the Gemini status. | In Hide your own alert, I bury an imaginary sign-in notice in a fresh flood. The screen tells me whether this exact message surfaced or stayed in the pile. It also says Gemini did not check this message. |
| 1:00–1:10 | s06 footage | Label "An empty replay". Nothing-hidden result and the direct-check advice. | With nothing hidden, it says it found nothing, and that this is not proof. The next step is to check critical accounts directly. |
| 1:10–1:22 | s07 footage | Label "Frozen synthetic test · Gemini rows not yet run". The app's results table, workload expanded. | This is the frozen synthetic test. 30 floods, with 32 alerts buried in them. Neither reader cleared any of the 5 empty floods. Every miss is listed in the repo. |
| 1:22–1:32 | s07b proof | Kicker "Frozen synthetic test · 30 floods". Big "21 of 32". "buried alerts surfaced. Keyword search: 3 of 32." Source: "Cost: about 120 harmless messages to review per flood, vs 39 · eval/final-test.json". | SignalKept surfaced 21 of 32 buried alerts. Swiss keyword search surfaced 3. The cost is about 120 harmless messages to review per flood, against 39. |
| 1:32–1:51 | s08 image | The gallery diagram card `out/gallery/08-architecture.png`, kicker "Diagram · How it works", dashed optional providers. | The same reader handles the seeded replay and locally uploaded originals. It groups repeated mail and ranks the batch. The browser gets a review tray and a pile you can search. Gemini and Agentboxd forwarding are optional steps on the same path. Their live checks are pending. |
| 1:51–2:00 | s09 closing | SignalKept, "600 emails. One that matters.", "Built with Python · FastAPI · React", github.com/rahulgunwanistudy-2005/Sentence | Start with the replay, then try a fictional alert of your own. 600 emails. One that matters. |

## Muted-view checks

- Numbers are written as digits in every line, so captions read "21 of 32", not "twenty-one of thirty-two". Read them aloud as words.
- Keep "Fictional replay", "Synthetic mail" or "Local checks only" readable in each footage shot.
- s07 still shows the two Gemini rows reading "Awaiting model evaluation"; the label says they are not yet run. A tighter crop needs a re-capture.
- s08 has no scene label, because the card's own kicker already says "Diagram" and a label would cover it. Captions sit over the card's dashed-box legend, so the s08-2 line says the providers are optional and pending.

## Narration takes

### s01

- SignalKept helps you find the alert buried in a sudden inbox flood.

### s02

- Maya’s inbox fills with sign-up emails. Somewhere in the flood is an alert about a bank transfer.
- The thing she needs is the line that tells her what happened.

### s03

- This is the running app with 600 fictional emails. I click Find the alert.
- One message rises into the review tray. Your bank transfer was approved.
- Sender verification is simulated. The advice is to check the account directly.

### s04

- The other 599 are set aside, not deleted. I search for password.
- Reset requests come back in 5 languages. Each row shows why it landed here.

### s05

- In Hide your own alert, I bury an imaginary sign-in notice in a fresh flood.
- The screen tells me whether this exact message surfaced or stayed in the pile.
- It also says Gemini did not check this message.

### s06

- With nothing hidden, it says it found nothing, and that this is not proof.
- The next step is to check critical accounts directly.

### s07

- This is the frozen synthetic test. 30 floods, with 32 alerts buried in them.
- Neither reader cleared any of the 5 empty floods. Every miss is listed in the repo.

### s07b

- SignalKept surfaced 21 of 32 buried alerts. Swiss keyword search surfaced 3.
- The cost is about 120 harmless messages to review per flood, against 39.

### s08

- The same reader handles the seeded replay and locally uploaded originals. It groups repeated mail and ranks the batch.
- The browser gets a review tray and a pile you can search.
- Gemini and Agentboxd forwarding are optional steps on the same path. Their live checks are pending.

### s09

- Start with the replay, then try a fictional alert of your own.
- 600 emails. One that matters.
