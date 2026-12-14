# Match the style to the story

Decide what the viewer must see to believe the claim. Sketch the opening, proof and last frame. Pick one main treatment, bring in another where the argument changes and return to the first object for the payoff. Do not cycle through layouts mechanically. The [resolution film](../examples/pixels/story.json) and [storyboard](../examples/pixels/proof.jpg) show four treatments in a single example.

|Story|Opening and development|Payoff|
|---|---|---|
|Hardware or app|Use product with a real, large isolated subject. Let the noun arrive below it. Cut to a hand, verified UI or detail. Show the connection with branch.|Return to the same object with the new state visible.|
|Software trick|Start on the problem in a tight crop. Use spotlight to isolate the control, then playback or a supplied capture to show the action.|Use a locked before and after, then hold the exact command.|
|Cost, time or performance|Place alternatives on a common baseline, reveal a ledger with matching units, then highlight the one row that changes the decision.|Show the arithmetic and one limitation. Date prices and verify the source.|
|Concept or psychology|Use editorial with a monochrome object, uppercase question, partial graph grid and a dashed frame. Alternate the object above and below. Leave the key example visible through the answer.|Replace the question with the conclusion, keeping the same silhouette as a visual callback.|
|Several services working together|Use branch with a source above verified destinations. Let the lines arrive before the labels. Follow one destination into a real capture.|Show the resulting artifact. A connection alone does not prove an integration.|

## Stage settings

Each stage takes caption and one timing or voice source. The following filenames include their extensions and resolve inside assets/. The renderer preserves image aspect ratio. Use caption_y only after checking the full reveal.

- **product** fits file inside 880 × 705 px with a gentle push. Supply optional tag and at for a short measurement or product detail. Set shadow false for assets that already have one. Keep the caption to two lines.
- **branch** fits file in a 413 × 340 px area. Supply two or three nodes. Each has either file or text and an optional label. Aim for a 2–3 second hold. If four or more destinations matter, split the explanation. Leave enough time to follow one path.
- **ledger** accepts heading, two to four rows of [label, value], a zero-based highlight and optional at in local seconds. Keep units consistent, include the denominator and align the same metric across rows. Use the accent for a single result. Leave at least a second after the highlight lands.
- **editorial** places file in monochrome. Use original illustration or an authorized photograph. Keep brand marks in their approved treatment elsewhere. Set reverse true to move the picture above the phrase. Use one or two uppercase lines, sizes 60–125, no pill, and optionally tag. Use hard cuts at an idea change. If the entire story is editorial, alternate close and wide silhouettes with short type-only pauses.
- **sequence** is for ideas that need their own motion. Use original foreground, midground and backdrop layers. A character, graph or device should change state as the explanation advances. Reuse the same coordinates for the outgoing and incoming poses when following an object across a cut.

For a short film prioritize a single clear demonstration. For a longer storyboard, check every 10 seconds for a new fact, action, or change of scale. Remove redundant title cards. When two adjacent shots share a composition, use that continuity for a deliberate comparison. Keep accent color, light direction and type hierarchy stable across treatments.

## Review the hard parts

Inspect the first two seconds muted. The subject and problem should already be clear. Inspect the exact frame where information changes, then the last settled frame. Check each logo, connector endpoint, screen crop, spoken number, unit, arrow glyph and comparison total. Look for unintended labels from a previous project. Use [the finishing guide](finishing.md) for a second pass on actual encoded frames.

## Make the video demonstrate its own claim

Choose a visible event, show it first, and use it again as evidence. If timing is the subject, use the same framing in both trials. Move the sound independently while keeping contact at the same moment. Leave a quiet gap before the explanation. For a narration feature, show amplitude from the actual take. For a rendering feature, replay the first shot on a phone inside the end shot. Use the strongest reveal as a [cover](covers.md).

These examples are objects inside the story array. Supply assets/token.png as a tightly cropped transparent illustration, ideally circular. Use the following pair only if a timing demonstration helps the story.

```json
[
  {"stage":"impact","file":"token.png","at":0.78,"lead":0.98,"say":"Too early.","caption":"Too *early.*","seconds":2.3,"cues":[[0.17,"snap",0.18,0]]},
  {"stage":"impact","file":"token.png","at":0.78,"lead":0.98,"say":"Right on time.","caption":"Right *on time.*","seconds":2.4,"cues":[[0.78,"snap",0.18,0]]},
  {"stage":"waveform","say":"Hear the difference?","caption":"Hear the/*difference?*","heading":"voice.wav","cues":[]},
  {"stage":"replay","shot":2,"rate":1,"offset":0,"caption":"Watch it *again.*","seconds":2.3,"cues":[[0.78,"snap",0.18,0]]}
]
```

- impact uses downward acceleration and smaller rebounds. Set at between 0.25 and 2 seconds. The cue is separate. Check transparent padding and the contact frame. Keep the same landing surface for the comparison.
- lead adds 0–10 seconds of silence ahead of a spoken beat. Default word timing and SRT follow the delay. Explicit marks and sound cue offsets remain absolute seconds from beat start. Do not add the delay twice.
- waveform follows the actual isolated voice. Avoid a music-only beat. Listen before adding any foreground effect.
- replay takes a previous one-based shot number and rerenders that moving picture, without its original audio, inside a phone. Offset is in source seconds, rate is a speed multiplier, and the last frame holds after the source ends. Do not nest replays. Choose a source that is simple enough to read at a smaller scale.

For a looping end, track one returning object into its opening pose. Match center, scale, velocity, light and background at the join. Check the last and first six frames consecutively. Avoid crossfading two offset copies of the subject.
