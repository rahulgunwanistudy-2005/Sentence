## What a muted judge understands
- 0:12: SignalKept finds an alert buried in an inbox flood. Now a text card says a fictional transfer alert is hidden in sign-up emails. No person and no product yet.
- 0:30: A real app shows a 600-tile grid. Find the alert turns it into one card: "Your bank transfer was approved." Clear. The frame then holds still for about 14 s, because s03 has 8.2 s of footage and a 22 s slot.
- 1:30: "Nothing found. We didn't find one. That isn't proof there wasn't one." It's honest, but this is the fourth tool view in a row and I still haven't seen a number.
- End: a dense table where I can just make out "21 of 32" next to "3 of 32". Below it, two rows say "Gemini … Awaiting model evaluation". Then a three-box diagram and the tagline, with no link.

## Five questions
| Question | Answered on screen? | When | How |
| --- | --- | --- | --- |
| What is it? | Yes | 0:00 | Title subtitle "Find the alert buried in an inbox flood" |
| Who is it for? | Weak | 0:00 | "For people caught in a sudden inbox flood". s02 has no person on screen, and Maya appears only in narration |
| Does it really work? | Yes | 0:17–0:39 | Real capture, one click, original line zoomed |
| What number proves it? | Barely | 1:34–2:05 | "21 of 32" vs "3 of 32" sits in small table text inside footage. No proof card |
| What sponsor tech does the work? | No, and it reads as a negative | 1:20, 1:50, 2:15 | Screen says "Gemini did not check this message" and "Awaiting model evaluation". The s08 caption says Agentboxd and Deployxa are separate. Built with: Python, FastAPI, React |

## Scores
V1 title card works alone: 2. Name, one line and audience are all on the card, and the app's own hero repeats the tagline at 0:17.
V2 person, moment, product in the first 30 s: 1. The moment and the product (0:17) are there, but no person is on screen. "Maya" lives only in the narration.
V3 visible payoff: 2. A real click, the auto-zoom "mark" at 4.4 s on the quoted line, readable at 960 px.
V4 proof card: 1. The storyboard has no `proof` scene, though the kit supports one. The number only shows up in small table text and in the captions.
V5 product share and clean footage: 1. Footage gets 108 of 155 s, but only 42.8 s of it is motion (s03 8.2, s04 9.6, s05 9.6, s06 6.7, s07 8.6), so about 65 s are frozen holds that look stalled with the sound off. No dock or tabs. In s07 the competitor paragraph ("Other ways to look") stays in frame.
V6 captions and labels carry the story muted: 1. Captions are the narration word for word, so numbers come out as "twenty-one of thirty-two" and "one hundred and twenty". Narration isn't recorded yet, so caption timing is untested. s04's Japanese reset rows have no label.

## Fixes (most important first)
1. New s07b after s07: add `{"type":"proof","kicker":"Frozen synthetic test, 30 floods","number":"21 of 32","caption":"alerts surfaced. Keyword search: 3 of 32. Cost: ~120 harmless messages to review per flood vs 39.","source":"<frozen result file path in repo>"}` and hold it for 8 s. Cut s07 to 18 s.
2. s03, s04, s05, s07: re-capture with slower pacing (waits and hovers) so each raw clip is at least 70% of its minSeconds. If you keep the current clips, drop minSeconds to raw length plus 3 s and remove the dead holds. That runs about 2:05 total, which is fine.
3. s07: zoom (crop) on the Swiss and SignalKept rows only, so the two "Awaiting model evaluation" Gemini rows and the "Other ways to look" paragraph stay out of frame. Otherwise, add a label: "Gemini rows: not yet run".
4. s05 and s08: the screen undercuts any sponsor claim. Pick one sponsor you can prove live. If OpenMotion really built the final cut, put "Video made with OpenMotion" on s09. If none is proven, cut the s08 line about Agentboxd and Deployxa so it doesn't advertise absence.
5. All captions: write numbers as digits and keep each caption to 2 lines at most (for example "21 of 32 alerts vs 3 of 32"). Split the s07 lines in two.
6. s02: set the kicker to "Maya (fictional)", and run the card over the s03 opening frame (600-tile grid) instead of a flat background, so a person and the flood show before 0:17.
7. s04: overlay the label "Set aside, not deleted: grouped password-reset emails (Japanese)", or search an English term that groups English rows.
8. s08: swap the 3-box diagram for gallery card `out/gallery/08-architecture.png`, which carries the real ingest, parse, rank and review-tray path and is labelled. Keep the title "Diagram".
9. s09: add the repo URL once it works signed out. An empty `links` leaves the judge nowhere to go.
