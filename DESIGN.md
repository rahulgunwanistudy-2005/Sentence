# SignalKept design

## Current direction · Night watch

The flood reads as a night sky of dim marks. The one alert is the single lit window, warm against the dark. That idea comes from the Dribbble shot [Qyverix Mail: Calm, fast, and yours](https://dribbble.com/shots/28001851-Qyverix-Mail-Calm-fast-and-yours): deep navy, an editorial serif headline with an italic accent, small mono labels and one warm light in the scene. The before/after framing of the tray (600 marks, then one sheet) follows [AI Inbox Triage](https://dribbble.com/shots/28003041-AI-Inbox-Triage-47-Unread-to-6-Decisions).

- Palette. Night `#090D27`, panel navy `#151C52`, starlight ink `#EEF0FF`, lavender `#B8C0FF`, lamp `#FFC46B`, paper `#FBF8F1`.
- Type. Instrument Serif for the headline, counts, headings and the verbatim email line. JetBrains Mono for labels, senders and status. Manrope for body copy and actions.
- Layout. The sorting-tray structure below is unchanged. The alert lands on a warm paper sheet that glows against the dark tray. One mark in the opening field is lit to foreshadow it.
- Checks. Every journey passes axe WCAG 2.1 AA on desktop and at 360 px. [Round 4 screenshots](docs/design/round-4-after/)

## Earlier exploration

A subscription flood produces hundreds of documents that all demand the same amount of attention. The design has to make that competition visible, then make it stop. The quiet after the search belongs to the quoted email line and the action the reader can take.

## Directions

### Sorting tray

- Palette. Chalk blue `#F0F4FC`, paper white `#FFFFFF`, address ink `#17243E`, scanner blue `#264FCC`, postal mark `#F0BE62`.
- Type. Barlow Condensed for the flood headline and the count. Manrope for actions, sender details and explanations.
- Layout. The action sits next to a physical-feeling tray made of one small mail mark per input. The status strip reads like an inbox counter. On a phone the headline, action and tray stack in that order.
- Motion. A single compression moves the set-aside mail toward the tray's bottom edge when the server makes a decision. The original line takes its place on a stable white sheet. The review count remains in reach.
- Fit. The viewer sees the exact number of messages competing for attention and the area they leave when grouped. The disappearing surface is the inbox itself.

```text
SignalKept                Replay   Use my inbox   How well it works

600 emails.               ╭ Inbox                        600 ╮
One that matters.         │ small marks, one per message    │
One sentence.             │                                │
[ Find the alert ]        │ alert takes the tray's place    │
                          ╰ review count    set-aside pile  ╯
```

### Delivery receipt

- Palette. Dispatch blue `#23365F`, slip grey `#EDF0F6`, receipt white `#FFFFFF`, cancellation red `#9D3441`, lilac stamp `#DCD8F0`.
- Type. Archivo Narrow on compact routing headers, Atkinson Hyperlegible Next throughout the actual message.
- Layout. A tall, chronological strip of full-width arrival rows. The line is lifted onto a separate receipt below the fold, with an open route back to its time in the batch.
- Motion. Rows seal into intervals as a timestamp advances, then the selected receipt slides out below the strip.
- Fit. Arrival time is central to the detector. This direction reads as a delivery log on a phone, and hides the single message below the dense time strip.

```text
14:00  arrival row
14:01  arrival row
14:02  closed group (180)
╭ selected delivery receipt ╮
```

### Folded forwarding envelope

- Palette. Pale lavender `#F2F1FC`, ink purple `#302959`, uncoated white `#FFFDFE`, peach `#ECAA98`, deep violet `#524091`.
- Type. Bricolage Grotesque for the single verbatim quote, Instrument Sans for the forwarding instructions and controls.
- Layout. The first object is a folded packet of forwarded originals. Two flaps open to a single sheet with authentication details and a list of remaining attachments.
- Motion. The packet opens once, with attachment bands dropping to the bottom in arrival order.
- Fit. It explains Agentboxd's attachment workflow, but the opening looks like an upload product. It overweights intake before people have seen the problem.

```text
[ forwarded packet ]
    [ attached originals ]
         original alert
```

## Selected direction

Use the **sorting tray**. It gives the important transformation the largest surface and keeps the action visible before any motion starts. Use a blue background and offset alignment to make the mail marks feel like a crowded physical bin while leaving the surrounding controls legible. Keep the account instruction below the evidence, in plain text. A quiet single-sheet layout holds partial, empty and fallback results too.

The inbox count and outcome come from backend state. The opening tray is a visualization of the seeded queue. Replays keep their fictional label in the tray and on the result. The blue and yellow marks distinguish the crowded surface. They carry no sender or risk meaning. Full count, review state and sender confidence appear as text, and screen readers skip the marks. Under reduced motion, results replace the tray immediately. The code preserves every set-aside item, including group members, in search.

Reference reading covered Proton's sender and conversation hierarchy, and Monzo's short path from an unexpected transaction to checking the account directly. SignalKept uses its own visual layout and components. [Proton Mail layout](https://proton.me/support/change-inbox-layout) · [Monzo reporting guidance](https://monzo.com/help/payments-troubleshooting/unrecognised-payment-web)

The palette follows the custom-theme path in Anthropic's theme-factory. The static study uses repeated mail marks as its composition, following canvas-design. The four pinned skills are under `.claude/skills/`.
