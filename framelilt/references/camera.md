# Direct motion around the evidence

Plan the action first. A shot needs a reason to move and a moment when the result becomes easy to read. Decide which feature the viewer should follow, where it lands in the next shot and which word names it. Use the measured comparison at the end of this guide to reconsider long holds. Do not use constant zoom to chase a number.

## Camera keys

Every regular stage can take a camera array. Each key is [local seconds, zoom, pivot x, pivot y]. Coordinates are in the 1080 × 1920 frame. At 1× the entire image is visible. At 2× the visible width is 540 px and the height is 960 px. The pivot stays fixed under zoom. Moving the pivot reframes the artwork, while the caption and channel credit stay outside the zoom. The first and last poses hold. Keys in the same direction continue through their intermediate positions. Opposite directions ease through a stop.

Use at least two increasing keys, zoom from 1 to 3 and a pivot inside the canvas. Inspect the actual decoded frames at both ends and in between. A cover keeps its own framing. When using a camera on a screenshot, check that the pointer, target and any units stay visible together. Keep the edge of the subject clear of the words.

### Try these moves

- **Follow an input.** Start the wide view close to 1.0. After the cursor moves, take 12–18 frames to push toward the actionable line. Let it settle as the corresponding word is spoken. Reframe before revealing the result.
- **Show a relationship.** Start close on the source, then pull out as the branches connect. Use three keys to carry speed across the middle. Keep the final endpoints legible. Two devices at opposite edges rarely benefit from a second zoom.
- **Compare two timings.** Use the same camera and floor for both trials. Move only the sound. Preserve the gap around the click. Review the exact frame of impact.
- **Change sections.** Set exit_move true on the outgoing shot and enter_move true on the incoming shot for a leftward handoff. The last 0.20 s and first 0.27 s use sampled directional blur. Allow those frames in the reading budget. Keep these moves away from the thumbnail and any comparison requiring pixel alignment. Use a clean cut when two subjects already line up.

For a project with a transparent image named device.png, try this first pass. Swap the placeholder asset for a verified image.

```json
[
  {"stage":"product","file":"device.png","caption":"One *device.*","seconds":2,"span":0.65,
   "camera":[[0,1.2,540,640],[0.58,1.05,540,640],[1.9,1.12,540,650]],
   "entrance":"soft","exit_move":true,"cues":[[1.86,"swipe",0.07,0.3]]},
  {"stage":"branch","file":"device.png","nodes":[{"text":"Input"},{"text":"Output"}],
   "caption":"Two *signals.*","seconds":2.6,"span":0.9,"enter_move":true,
   "camera":[[0,1.32,540,450],[0.75,1.13,540,540],[1.36,1,540,680]],
   "entrance":"slide","cues":[[0.64,"pop",0.08,-0.4],[0.78,"pop",0.08,0.4]]}
]
```

## Type in motion

Set entrance on a beat. Choose rise for a normal sentence, soft for a restrained close-up, slide for an action moving sideways, and stamp for a short emphatic result. These share the original word marks. An entrance is a way to direct attention. If a full line is still animating when the evidence arrives, trim the line or advance the marks. Keep the frame quiet when reading a number, price or command.

## Check against actual footage

Use local clips you are authorized to study. Group by visual treatment. Mixing a dense editorial collage with a restrained screen tutorial can hide differences. Compare film.mp4 and build/timeline.json from the same completed render. Point the command at a folder of clips with both picture and audio, or list individual files.

```sh
python "$K/scripts/benchmark.py" my-film ./reference-clips
```

The first run decodes each clip and scans stereo events. Later runs reuse measurements under build/measurements by file hash. Keep that cache private. Read comparison.md and inspect every reported hold at phone size. Differences in resolution, compression, frame rate and subject influence the comparison. Median motion describes routine movement. The 90th percentile describes more energetic moments. Large-change spacing includes internal layout changes and cuts. Dark area can come from product artwork or shadows as well as type.

When both motion measures are low, start with the first shot where the image becomes static before the spoken idea ends. Add a purposeful reveal or a follow-through there, then check again. If routine movement matches but the faster changes remain weak, try a sharper handoff at a section boundary. If motion looks distracting, roll it back. Never treat measurements as proof of a visual match or as a substitute for hearing the voice and checking the pictures.
