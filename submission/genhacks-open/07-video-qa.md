## Verdict

FIX FIRST. The native captioned draft needs owner narration and a clear view of the expanded set-aside pile before submission.

## Problems

| # | Time | Scene | Problem | Fix (exact: scenes.json edit, re-capture with what change, or user task) | Severity (blocker/major/minor) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0:00–2:35 | All scenes | The draft has no audio track. The owner’s narration and its timing against captions and clicks are pending. | Record the approved takes under `video/voice/`, render them with the corrected footage, then check the entire voiced export with sound on and off. | Blocker |
| 2 | 0:46–0:59 | s04, Inspect the set-aside pile | The heading and `password` search are visible, but the caption covers the group and its rows during the hold. The viewer misses the evidence for the narrated action. | Re-capture after scrolling the pile heading and search into the upper part of the browser viewport. Expand a password-reset group and one message, then hold on the subject and reason above the caption. | Major |
| 3 | 2:25–2:35 | s09, Closing | The closing card says “Try the fictional replay” and has no verified destination. | Once the public replay and code URLs pass a signed-out check, add the verified destinations to s09 `links` and check the rendered card. | Minor |

Reviewed all four contact sheets and the marked frames from the [captioned draft](video/out/signalkept-captioned-draft.mp4). The title is readable at frame zero. The actual local app is visible at 0:18 and the original fictional transfer line is readable at 0:23, with simulated sender verification and official-account advice. The challenge identifies the local check, and the empty replay shows its warning. The proof card shows 21/32 vs 3/32, 119.8 vs 39.4 harmless messages per flood, and 0/5 empty floods correctly cleared for each reader, sourced to `eval/final-test.json`. The diagram is labelled and the closing tagline is legible. The sampled frames show no personal data, secrets, browser chrome, hazards, placeholder slates, or watermark. The [automatic report](video/out/qa/report.md) confirms 2:35 at 1920×1080 and 30 fps, with no black frames and a pass on its approximate flash check. [Technical QA](video/out/technical-qa.json) confirms full decode.

## scenes.json edits to apply

- s09. Set `links` to the approved public replay and code URLs once both work signed out. Keep the tagline and scene IDs.

## Re-captures needed

- s04. After opening `[data-demo="pile"]`, scroll it to the top of the capture viewport, search `password`, and wait for the results to settle. Open `.pile-group > summary` and one `.pile-message > summary` inside it. Verify that the search term, group, subject, and reason fit above the caption, whose top is at y=923 in the 1080p composition. End the clip on that view so the native hold inherits it. Review the fresh frame around 0:48 at 1080p and at the intended embed size.

## User tasks

- Record the approved narration takes in `video/voice/`. Use the scene IDs and lines in [the script](final/video-script.md).
- Review the voiced cut for caption sync, pace on the held proof card and diagram, legibility, and a runtime under 3:00. After approval, verify playback and sound in the final embed signed out.
