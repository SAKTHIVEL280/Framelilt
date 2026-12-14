# Close the gap between the claim and the picture

Study the [18-shot proof](../examples/studio-cut/proof.jpg) and [renderer](../examples/studio-cut/art.py). This example is a custom composition. Run its build.py for the full treatment. The standard renderer also accepts the laptop stage below.

## Stage the evidence

Start the first shot with the actual object in view. Write the first spoken question around what the viewer can see or hear. Show a specific failure before naming the tool. Demonstrate a single change. Replay the identical action with the corrected setting. Put the product name after the audience has a reason to care. For another topic use its own visible action, such as a search result changing when a filter is enabled.

For a software shot use a sanitized local capture. Keep enough surrounding context to recognize the real application. A working scene needs one detail someone can read at phone size. If a cursor overlaps that detail, move the cursor into the margin. Use an enlarged cut-in for small values. Match the exact characters, unit and state in the underlying image, cut-in, speech and output. Label any reconstruction in delivery notes.

```json
{"stage":"laptop","file":"result.png","seconds":2.4,"caption":"the *result*/on my laptop","sizes":[88,84],"span":1.4,"above":false,"gap":105,"width":920,"entrance":"soft"}
```

Use a landscape capture in assets. The full image is contained inside a 1000 × 600 display. Allow room for the small camera notch. The metal base spans the requested width at the end of a five percent push. Width accepts 520–1050. The default center is y=704 with captions below or 1010 with captions above. Use center to override. The timed check rejects compositions outside y=135–1520. Keep camera, caption keys and vertical travel on separate shots. For custom frames pass the current Pillow image to showcase.laptop and position the returned layer at scale width/1200.

## Measure before adding motion

Use showcase.ink_bounds on the typeset words and showcase.anchor on the visible object height. Leave transparent padding and cast shadows out of the measurement. Begin at 85–120 pixels between the object edge and the closest solid letter. This becomes 17–24 pixels in a 216-wide proof. The stage accepts 40–300. Use the extra distance for an annotation or moving cursor. Allow the subject to travel without pushing the line into the credit. Check both extremes and the halfway point.

* If a detail needs context, start wide, move into the real setting, then show the consequence. Avoid shrinking a full desktop until a single setting becomes illegible.
* If successive shots feel disconnected, carry one item across the cut. The opening preview, timing strip, cover and phone should all depict the same output.
* If every shot looks alike, change what the viewer is doing. Read a prompt, hear a mismatch, trace a diagram, compare the two states, then inspect the exported artifact. Alternate above and below when the subject changes height.
* If the effect feels early, calculate both the animation and the audio from the same time. In the example, click_at controls the cue and visual marker. The ball lands 0.78 seconds after the start. Give the listener silence from narration until 0.97 seconds. Check both versions on headphones and in mono.
* If an agent revises the wording, render the dry narration again, check the transcript and inspect name pronunciations. Match the original spelling in captions. Check for missing glyphs in monospaced text at native resolution.

At 216 pixels wide, hide the captions and identify the action. If only the brand is recognizable, add evidence. At full resolution check the cursor, letterforms, timing ruler and numeric fields. Inspect several frames around every edit. Use benchmark.py with relevant local clips to identify specific differences. Report what remains different without converting motion statistics into a creative similarity score.

## Keep the text with the picture

For standard shots add `"track":[[0.92,65],[1.03,-55]]` to move the artwork and captions together before the credit is drawn. Each pair gives scale around y=850 and vertical offset in pixels. The renderer blends a smooth curve with linear progress. Use scale 0.6–1.4 and offsets within 240 pixels. Check the outer edges when shrinking full-bleed artwork. Do not apply to laptop or cover. Alternate a push into a detail with a pullback to context. Preserve the same poses for direct comparisons. The studio example uses this function in its own renderer.

For a longer cover, set `"approach":1.2` in cover.json to let the art ease into its final position. End the move at least eight frames before the cut. Leave the final frame still for selection. The default entrance takes 0.38 seconds.
