# Studio production guide

The [sample project](../examples/commands/story.json) includes all the inputs for a full render. Copy its directory to a writable project, then replace the examples with the subject's own material. Use original graphics, recordings and copy. Keep branding specific to the project.

## Project

Put images and captured text in assets/. Add a studio.json alongside story.json. For a new product set these explicitly to avoid inheriting the Codex demonstration.

```json
{"mark":"mark.png","credit":"Offset","folder":"~/shows","status":"main","tab":"shows"}
```

Use a transparent square mark, ideally 1000 px wide. Set credit to an empty string for an unbranded canvas. The other fields set the rendered terminal environment. Fonts are bundled under the SIL Open Font License. The studio uses the variable optical size and weight of Adwaita Sans with tight line spacing.

## Time

story.json is a JSON array in playback order. Every object has stage and caption. Use say for English narration, voice for a supplied project-relative clip, or seconds alone for music-only shots. seconds can also set a minimum shot duration. hold gives extra frames after speech. speed defaults to 1.05. One shot is usually 1.5–3.5 seconds. Combine shots into a spoken thought. Write subtitle for an accurate transcript when the kinetic caption is condensed.

Break caption lines with / and enclose emphasized spans in asterisks within a line. Use sizes for per-line starting sizes in 1080 px units. The renderer fits long lines down. Split the sentence if a key word gets too small. pill and italic each select a zero-based line. marks supplies a local time in seconds for each visible word, in reading order. Otherwise span controls the total reveal interval and the renderer estimates word timing. Use the voice waveform to correct important words. cut can be blur or whip. Reserve it for a change in viewpoint or section.

Each cues entry is [local seconds, effect, linear gain, pan]. Negative seconds lead into a beat. Try lift at −0.20, swipe at −0.13, a quiet key or snap at a click, land or drop on a large arrival, pop at a badge and bell at the payoff. A starting gain of 0.1 is usually audible. Pan ranges from −1 to 1. An empty array leaves voice and music. width scales music stereo width, default 1. Keep it consistent across shots.

## Follow the action

Use [camera keys and type entrances](camera.md) for a deliberate push, pullback or change in viewpoint. Test shot pairs together before applying exit_move and enter_move. Keep the selectable cover sharp.

## Choose the action

|Stage|Inputs and direction|
|---|---|
|hook, title, bridge, question, outro|Typeset the spoken thought. hook adds an entering sticker. question clears the background. Use 2–3 lines with one dominant word.|
|number|Set num and give the actual feature name in caption. The recurring mark rises from the bottom.|
|phone, inspect, save|Set asset to a PNG stem without extension. A 1080×2040 mobile composition fits the device. phone can circle a target using ellipse. inspect shows the whole interface. save adds filename.|
|detail, ruler, reveal|Use the same mobile format. These crop y=1422–1992 for the demo checkout. Use ellipse for a custom target, chip for the measurement, and other for the earlier state of a reveal. Use sequence for different regions.|
|compare|Set other and asset to the before and after stems. Keep their framing identical.|
|attach, type, interrupt, last|Set command. attach also uses a mobile asset. interrupt closes the window. last uses chip to annotate a flag.|
|terminal|Set file to a UTF-8 help capture stem, focus to the option to highlight, header to the window title and query to the displayed command with prompt. Add chip or up to three short items. The capture must have an option line beginning with a dash and containing focus.|
|prompt|Use two short rows and hint. Keep rows under about 36 characters.|
|diff, repair|Set before and after to one short line each. Supply file_title, chip and source, a five-line array with the changed line at index 2.|
|promise, timeline|Use three short items for the screenshot, history and review icons. timeline pulls the diagram into a phone. For unrelated subjects replace the artwork through sequence.|
|recap|Provide three short commands in items. Allow at least 3.5 seconds.|
|product, branch, ledger, editorial|Use [the visual styles guide](styles.md) for a close-up, animated diagram, comparison or monochrome cutout.|
|cover|Build a [selectable thumbnail](covers.md) from cover.json. Hold it for at least a second.|
|impact, waveform, replay|Use [timed contact, the actual recording or a miniature earlier scene](styles.md#make-the-video-demonstrate-its-own-claim).|
|hub, stack, checklist|See [blocking and shot handoffs](blocking.md) for connected icons, unfolding surfaces, timed results and upper captions.|
|sequence|Animate custom cutouts, screenshots, labels, drawn paths and rings. See below.|

## Build new shots

Use custom layers to move one object through a change of scale, connect it to the next object and reveal the relevant detail. The following example needs assets/screen.png. A key is [seconds, center x, center y, scale, counterclockwise degrees, opacity]. Times increase. The optional layer field curve accepts smooth (default), soft or flow. See [curve selection and matched cuts](finishing.md#choreograph-one-movement-at-a-time). Each layer appears at its first key and holds its final pose. Order the layers from back to front. Set shadow to false for pre-shadowed artwork. grid 1 uses crosses and 2 adds dotted lines. Paths take four Bézier points. Ellipses take center and two radii.

```json
[
  {
    "stage":"sequence","seconds":2,"grid":1,"caption":"*Pick a date*","caption_y":1320,
    "layers":[
      {"file":"screen.png","curve":"flow","width":354,"keys":[[0,200,490,0.3,-12,0],[0.45,400,520,1,0,1],[2,410,510,1.03,0,1]]},
      {"text":"May 24","keys":[[0.8,650,490,0.5,0,0],[1.18,777,687,1,0,1]]}
    ],
    "paths":[{"at":0.37,"duration":0.7,"points":[[590,210],[700,210],[920,440],[780,602]]}],
    "rings":[{"at":1.2,"duration":0.4,"ellipse":[777,680,172,92]}],
    "cues":[[0.85,"pop",0.11,0.3]]
  }
]
```

## Render

Run sound.py again after editing story.json. Both visual modes use build/timeline.json. For mix-only changes to an existing timeline use sound.py with --remix. Set JOBS=2 on lower-memory machines. After an interruption only, studio.py --resume can reuse complete segments by frame count. It cannot detect content changes. Use a normal render for revisions. If you know exactly which beats changed, set REDO to comma-separated zero-based indices with --resume.

review.py checks stream timing, writes captions and exports three poses per shot. Review the first eight seconds separately with `ffmpeg -i film.mp4 -vf 'fps=4,scale=155:276,tile=8x4' -frames:v 1 opening.jpg`. Check the entry and exit of the black strip, sticker, phone and callout. Read the commands exactly as typed. Check that viewers can see the cause and effect even when muted.

## Portable project controls

Use produce.py new to create a project. The accent is a six-digit hex color. New projects default to plain title_text. For real brands use [reviewed assets](identity.md). For a fictional badge remove title_text and set monogram to one or two letters. Set credit to an empty string to omit it. The special theme codex is for the Codex sample. Other projects use neutral defaults. Supply three filenames in icons to use your own graphics in promise or timeline, otherwise new projects use numbered nodes.

For detail, ruler and reveal outside the sample, supply crop as [left, top, right, bottom] in source pixels. Keep its width about 1.89 times the height. For ruler supply chip with the correct measurement. To highlight an action in phone, attach or a cropped detail set ellipse to [center x, center y, radius x, radius y] on the final 1080×1920 canvas. Specify caption_y to change the caption center and proof_at to select a proof time. For a sequence layer, until removes it at that local second. Use [these recipes](recipes.md) for the spotlight and playback stages.
