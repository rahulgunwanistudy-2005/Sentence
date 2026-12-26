# Desktop and phone review

Captured from the production Vite bundle running on the FastAPI process. The phone browser has a 360 by 800 viewport. Device hardware verification is separate.

## Round 1 · Hierarchy and reveal

[Desktop opening](round-1-before/desktop-opening.png) and [phone result](round-1-before/phone-360-found.png) showed a bright, readable entry point. The count and its unit looked joined. A partially faded grid sat behind the account instructions during reveal. The start button's disabled state could also release keyboard focus.

Add separation between the count and unit, keep focus on the start control, and reveal an opaque result sheet over the falling marks. Remove the repeated synthetic tag in the opening tray footer and the repeated brand in the page footer.

[Desktop result after](round-1-after/desktop-found.png) · [Phone result after](round-1-after/phone-360-found.png)

## Round 2 · Evidence and sender treatment

[Phone evidence before](round-1-after/phone-360-evidence.png) clipped the most important comparison behind horizontal scrolling. [Several-alert replay before](round-1-before/desktop-several.png) gave a failed-authentication message the same visual emphasis as an authenticated alert. It also exposed a German account greeting where the transaction line belonged.

Keep the three headline comparison columns visible at 360 px and place workload and empty outcomes in an expandable table. Use a quieter amber treatment and explicit independent-contact advice for failed authentication. Improve the quote selector's treatment of card purchases. Preserve the reduced-motion media query's specificity after the reveal change.

[Phone evidence after](round-2-after/phone-360-evidence.png) · [Desktop several alerts after](round-2-after/desktop-several.png)

## Round 3 · Give the result room

[Phone result before](round-2-after/phone-360-found.png) still gave the replay button primary prominence after the answer arrived. The timing caveat repeated the window and took three lines below the recommended action. The private rescue page linked to itself without helping someone save the URL.

On phones after a result arrives, compact the introduction and give the original email line more space above the fold. Change replay to a secondary button, move timing and confidence into disclosure, and add an action that copies the private rescue link. Keep the full opening treatment for a new replay. Keyboard and reduced-motion checks run on the final layout.

[Desktop opening after](round-3-after/desktop-opening.png) · [Phone result after](round-3-after/phone-360-found.png)

## Round 4 · Night watch restyle

[Desktop opening before](round-3-after/desktop-opening.png) was legible but read as a generic blue dashboard. The flood and the answer used the same cool palette, so the alert didn't feel different from the mail it was rescued from.

Move to a dark night-sky theme after the Qyverix Mail reference on Dribbble. Set the headline and the verbatim line in Instrument Serif, put labels in JetBrains Mono, and give the alert a warm paper sheet with a lamp glow so it is the only warm object on screen. Keep every interaction, test hook and reduced-motion rule.

[Desktop opening after](round-4-after/desktop-opening.png) · [Desktop result after](round-4-after/desktop-found.png) · [Phone result after](round-4-after/phone-360-found.png)
