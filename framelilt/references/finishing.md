# Direct and finish a vertical explainer

Use these starting points at 1080 × 1920 and 30 fps. Adjust after seeing the actual subject and hearing the narration. Preserve any explicit delivery requirements.

## Plan the visual argument

Before writing the full script, sketch three frames in the project directory. The first shows a specific frustration, the middle shows the action that changes it, and the last proves the result. Check that a viewer could distinguish the three without reading a title. If the last frame merely repeats a claim, capture stronger evidence first.

For each beat, record the spoken thought, what the eye should follow, the changed state, the frame where it changes and the handoff to the next beat. Use the following 18-second outline as a starting point for an undo demonstration. Test the shortcut in the target editor and operating system first.

|Time|Picture and timing|Sound and exit|
|---|---|---|
|0–1.8 s|Show the document with a distinctive selected line. Delete it while the viewer can still see the gap. Set “Gone?” below the gap.|Dry key on deletion. Hold the empty baseline.|
|1.8–4.2 s|Keep the document fixed. Bring in separate keycaps, staggered by three frames. Depress both together.|Let the voice name the shortcut. Use one quiet contact sound.|
|4.2–7.2 s|Return the exact missing text with the same line breaks, baseline and scroll position.|Let the line settle before highlighting it. Leave the recovery audible without a sweep.|
|7.2–12.5 s|Pull back to reveal a short illustrated history. Step one entry back and connect it to the restored line.|Give the explanation space. Label the illustration if it could be mistaken for the editor UI.|
|12.5–18 s|Repeat the before and after at matching scale. Hold the tested shortcut beside the result for the last two seconds.|Resolve the music under the last phrase. Keep the shortcut legible to the final frame.|

For longer films, give each section its own question and result. Avoid introducing a new visual language for each section. Bring back the same object in a new state.

## Art direction at phone size

- Start with the neutral paper background, dark text and one accent that means something, such as the active selection. Reserve a second color for a different state that also has a shape or label. Set the project accent in studio.json. Sample the palette in custom assets.
- Place essential details roughly inside x=80–950 and y=180–1590. Treat these as working margins. Preview against the intended platform controls. Decorative shapes can cross the edges.
- Start supporting lines at 80–96 px and the main noun at 120–150 px. Keep articles attached to their nouns and commands intact. Limit a reversed strip to one phrase. If a fitted line falls below 60 px, rewrite, split or zoom before shrinking further.
- Draw solid silhouettes at twice their maximum display width when practical. Trim transparent padding, check edges against both light and dark backgrounds, and keep corner radii and light direction consistent. Disable layer shadow on artwork with its own contact shadow.
- For a screen close-up, show context first, then crop to the active control and one recognizable neighbor. Match before and after captures by scale, scroll position and cursor. If small text cannot survive a 360 px wide preview, isolate the relevant line and preserve its exact wording.
- Inspect the opening, proof and end frame at thumbnail size. If the eye goes to a decorative badge before the changed detail, dim or remove the badge. Leave empty space around the active object.

## Choreograph one movement at a time

Use [the two-shot timing exercise](../examples/motion.json) as a working example. It uses text layers, a moving label, a connector and a matched cut. It needs no external artwork or speech model. To try it, create a fresh project, copy the JSON over its empty story.json and render. This exercise has quiet effects and a music bed only. The dialogue loudness check may flag it.

|Layer curve|Behavior|Use|
|---|---|---|
|smooth|Cubic ease with a full stop at each key. Default for existing projects.|Distinct selections, discrete steps, a cursor waiting for input.|
|soft|Quintic easing with zero speed and acceleration at each end.|A single controlled push into detail or a gentle title landing. Give a large move room to decelerate.|
|flow|Continuous speed through intermediate keys on each axis while it keeps direction. Stops on that axis at reversals or equal adjacent values.|Moving an object along a route, reframing through a waypoint, or continuing an entrance into a slow drift.|

Set curve on each sequence layer. A two-key flow move behaves like smooth. Add a third key when passing through a waypoint. To hold deliberately, repeat the pose at a later time. For rotation across zero, use 350 to 370 for a short forward turn. Keep key times strictly increasing.

- At 30 fps try 6–9 frames for a small press, 10–15 for a label, 16–24 for a large camera move. Set timing from the distance and read it back at full speed. Avoid fast spins on readable text.
- Start the main object first. Trail secondary labels by 2–4 frames. Let the end of a connector reach its target before a ring draws. Hold the settled result for at least 12 frames, longer for commands and numbers.
- On a matched cut, copy the outgoing layer's final center, scale, angle, opacity, width and shadow into the incoming first key. Match the backdrop as well. Keep the last outgoing pose stable for at least one full frame. A key exactly at shot duration falls beyond the last displayed frame.
- If a change is too busy, remove a competing move first. A static camera and one moving pointer often explain more. Use blur and whip only at a change of viewpoint. Keep the final evidence sharp.
- If motion feels mechanical, check for unnecessary stops. If it floats, shorten the approach and hold the end. For a small tactile settle, try 1.02 scale followed by 1.00 over four frames on an icon. Avoid bouncing entire interfaces.

## Sound and legibility pass

Time narration before final animation. Use marks for the spoken noun or number. Review the last word after the reveal completes, allowing about 0.26 seconds after its mark for the built-in rise. Give a viewer time to read it at rest. Keep exact expanded speech in subtitle.

Use one sound to explain a physical interaction. Start a sweep about 0.10–0.18 seconds before a large move. Place a key or snap at contact, or a low landing within one or two frames after impact. Avoid stacking all three by default. Check speech on a small speaker and in mono if available. Lower competing cues before raising narration. Aim for −16 to −14 LUFS integrated and true peak at or below −1 dBFS for a narrated film.

## Read the encoded review

1. Watch the first eight seconds muted. Identify the problem and the first visible change. Review opening.jpg and the numbered review sheets for hierarchy, spelling, clipped edges and the final payoff.
2. Read cuts-*.jpg in rows from left to right. Each row shows frames −6, −2, −1, 0, +2 and +6 around a shot boundary. The green frame number marks the first incoming frame. Empty cells at film edges have no available frame. Inspect changes in object position, ghosted elements, stray one-frame captions and accidental double cuts.
3. Open motion.json. Each inspect entry gives a zero-based frame number and a reason. Divide by 30 for seconds. The mean_rgb_steps array measures average absolute RGB change on 162 × 288 decoded frames. The check flags long near-stills, isolated jumps and possible flashes. Deliberate holds and sharp reveals can trigger it. Small local defects can escape it. A blank list does not establish smoothness.
4. Review flagged intervals at normal speed and frame by frame. For example, inspect frames 84–95 with the command below. If a change is intentional, leave it. If it is a defect, correct the layer or cue, regenerate the timeline and render again. Check both sides of the repaired cut.
5. Check the actual MP4 with sound when available. Verify the last readable frame, spoken claims, subtitles, loudness and true peak. Report any unperformed listening or device checks. Deliver the film, captions, editable project and a short note on reconstructed visuals.

```sh
ffmpeg -v error -i film.mp4 -vf "select='between(n,84,95)',scale=270:480,tile=4x3" -frames:v 1 inspect-84.jpg
```
