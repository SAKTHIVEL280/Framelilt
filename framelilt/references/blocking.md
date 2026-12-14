# Block the shot before moving the camera

Sketch where the subject enters, where the viewer must read and where the next subject will appear. Begin with one dominant silhouette. Reserve one opposite region for the words. Check four consecutive frames from the storyboard at phone size. If every shot has the same visual weight above the same two caption lines, change the composition where the idea changes.

## Choose a relationship

|Question|Stage|Direction|
|---|---|---|
|What connects to this tool?|hub|Put the central product in file and two to four PNG filenames in icons. The connections trace from the center as the nodes separate. Keep the original marks upright and matched in optical size.|
|What came out of one prompt?|stack|Give files in front-to-back order. Use two to five comparable screenshots. Set at to the local second to start spreading. The viewer sees one surface before the others emerge. For small details follow with a single close-up.|
|What did I get?|checklist|Place one verified result in file. Use two to four items with a matching times array of local seconds. Start each line near its spoken verb. Use short parallel wording. Keep every item on one line.|

Set above to true to reserve the upper part for type. With the default layout the subject occupies the upper frame. Keep the first and final poses legible before adding the camera. Use assets without excess transparent margins. Keep branded icons in their permitted form. See [a working shot list](../examples/layouts.json).

## Hand off a shape

Use arrive and depart for vertical movement in output pixels. Positive offsets move down and negative offsets move up. Arrivals ease into place over 0.44 seconds. Departures accelerate over the final 0.31 seconds. These fields move the artwork and its screen annotations before the caption and credit are drawn. Use a plain backdrop. When the subject occupies the top half, a negative departure can clear it away from the caption. For a lower subject, check the credit before using a positive offset. Test the last six frames and the next six. If the subject would pass through text, shorten the move or use a cut.

Caption placement can change independently. Use caption_keys as [local seconds, center y, scale]. They replace caption_y and the stage's default caption zoom. Start with a modest size and let the phrase settle in the negative space. Individual word marks still control the reveal. Use at most two short lines until the proof confirms more will fit. Inspect the widest fully revealed line at its largest scale.

## Rehearse an example

Start in an empty project. In a Unix shell, set K to the skill directory and run

```sh
python "$K/scripts/produce.py" new layout-study --name Study
cp "$K/examples/pixels/assets/"*.png layout-study/assets/
cp "$K/examples/layouts.json" layout-study/story.json
python "$K/scripts/produce.py" render layout-study
```

This quiet exercise uses only music and effects. The dialogue loudness check may flag it. For a film, write original narration, replace the artwork, change the timing and check the resulting caption positions.

## Timing and sound

A local study of 16 product and software clips gave median large-change spacing of 2.78 seconds. Median routine frame change was 0.79 and the median 90th percentile was 5.16 using the 90 × 160 RGB measurement in analyze.py. That difference is a reason to alternate restrained follow-through with brief decisive movement. It is not a speed target for each shot. Three editorial examples had different rhythms and were kept separate.

Of 2,137 detected stereo peaks, 367 fell within 160 ms of a major picture change. The middle half of those offsets ranged from 37 ms before to 61 ms after the event. As a starting point, land a click within one frame of contact and let a sweep build before the cut. Stereo peaks include speech and music. Do not assign an effect to every detected peak. Always keep the demonstration audible. In a timing comparison, use identical motion and move one cue. Inspect visual and audio timing in the encoded film.

## Follow one object

Use the [object example](../examples/object-cut/README.md) for a full custom production. To use its path treatment in the standard renderer, stage a square transparent cutout with the visible object touching the bottom edge. A horizontal arc is useful for explaining a bounce, a skipped step or a signal crossing checkpoints. Choose a different action if the subject calls for it.

```json
{"stage":"arc","file":"ball.png","size":150,"contacts":[0.3,0.9,1.5],"seconds":1.9,"caption":"every *bounce*/you see","span":1.1,"cues":[[0.3,"land",0.14,-0.4],[0.9,"pop",0.11,0],[1.5,"land",0.14,0.4]]}
```

Use two to four contact times in seconds separated by 0.32 to 1.5 seconds. Leave over 0.1 seconds after the last contact. Keep the click times aligned unless demonstrating a deliberate mismatch. The first position is x=210, the last is x=870. Set size from 96 to 205 pixels. Use above=true to move captions above the arc. Check the accent against your cutout. The path, shadow and contact rings use the same clock.
