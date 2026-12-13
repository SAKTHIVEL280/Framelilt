# Story format

Each object is one beat. A minimal runnable story follows.

```json
[
  {"say":"One key can run the tests.","caption":"One *key* can/run the *tests.*","art":"hero","name":"Test runner","cues":[[0,"land",0.14,0]]},
  {"say":"Watch the result.","caption":"Watch the *result.*","art":"terminal","title":"Example","rows":["$ node test.mjs","3 tests passed"]},
  {"say":"All three passed.","caption":"*All three* passed.","art":"pass","hold":18,"cues":[[-0.14,"swipe",0.12,-0.35],[0.1,"bell",0.09,0.3]]}
]
```

- Use say for narration. Spell acronyms phonetically here. A relative voice audio path overrides synthesis. For silent beats omit both and set seconds. With narration, seconds sets a minimum and hold sets extra frames after speech (8 by default). speed defaults to 1.05. Use footer only for the project's own low-contrast credit.
- In caption, / breaks a line. Surround words with * for emphasis, closing each span within the same line. Prefer 1–3 lines and 3–5 words per line. Optional marks is a list of local onset seconds, one per space-separated word across all lines. Default timing estimates duration by word length.
- cues contains [seconds from beat start, name, gain, pan] arrays. Names are land, key, swipe, pop, bell, snap, drop and lift. Pan ranges from −1 to 1. Use negative offsets to lead a cut. Omit for a soft pop or set [] for none.
- art selects a composition. text centers the caption. image takes file, a local PNG or JPEG path, with a silhouette shadow. hero draws a terminal key and name. tree branches from a key to two filenames in rows. terminal and prompt take title and 1–5 short strings in rows. diff has two rows, removed then added. code uses three short strings such as ["0 ", "??", " 1"] and optional result. pass draws a check. cart has value "0", "1" or "fixed" for the quantity change, wrong total and corrected total.
- For a custom shot copy scripts into a project-local copy of the skill and extend make_art. add(image,x,y,at,shadow) uses a center position in 1080×1920 units and a delay in seconds. Keep the main object within y=150–1050. Use RGBA and draw separate pieces so that motion follows the explanation. For a long production render in sections if needed. Set JOBS=1 to reduce memory.
- sound.py writes build/timeline.json and 24 kHz WAV stems. The --remix flag reads the existing timeline and voice and replaces the mix. render.py reads the timeline beside the story, writes numbered shots in build and overwrites film.mp4 in that project. Use separate directories for variants.
- list takes 2–4 short rows with staggered four-point bullets. For a terminal or prompt match cut, keep the same row count and set continuous to true on the second shot. For a directional exit over the final five frames, set exit to true and allow extra hold frames.
- layers takes an items array of local transparent images. Stack in drawing order. Each item needs file, x and y. Width defaults to 360 px. at delays entry in seconds. duration sets seconds of travel. dx and dy are initial offsets, zoom is additive initial magnification, and shadow toggles the shadow. For example, use the following item to bring a product in from the left.

```json
{"file":"device.png","x":540,"y":580,"width":700,"at":0,"duration":0.38,"dx":-235,"dy":0,"zoom":0.15,"shadow":true}
```

## Camera and comparison shots

- steps takes three labels in rows. Each gets a numbered tile and the connector draws before the next tile arrives. Schedule pop sounds at 0.51 and 1.02 seconds.
- table takes one to five [label, value] pairs in rows and an optional title. At 410 ms intervals each row lands. The final value is highlighted green by default. Set error to true to highlight a wrong result in red.
- push sets the fractional change in subject size. Try 0.08 on a terminal and −0.08 on a return to the whole product. The zoom center stays at (540,600). Set push to zero on each side of a matched cut. lift sets the total caption travel in pixels, default 36. Use enter for a fast slide from the right following an exit. The moving subject must fit entirely above y=1200. paper sets the background color, e.g. "#f2f2f2".
- snap is a double mechanical click. drop is a short bass impact with texture. lift is a broadband sweep that peaks about 0.22 seconds after its start. Try a drop 20 ms after a major change and a lift 215 ms before the next one. Space them out and check in mono.
- For a tighter entrance, use punch to start with extra magnification that eases out over 0.47 seconds. Keep the subject within bounds at maximum combined push and punch. Set settle to the number of frames at the end where push and caption lift stop. Independent floating layers can still move.
- type_size sets a starting font size in pixels. It shrinks to fit line_width, which defaults to 904 px. Three-line captions paired with illustrations start at 98 px or smaller. Use lead in seconds to begin the rise before a word is spoken, e.g. 0.125. Check your final line against the footer.
- width scales the stereo side channel of the music. Use one value across the story to avoid abrupt changes in the sound field. The default is 1 and 0 collapses the music to mono. The extended example uses 1.34.
- ink adds a stroke in pixels to regular-weight caption words for phone readability. Start with 1 at 1080 px width. pan_in together with enter brings in the subject over 0.48 seconds with a soft horizontal trail. Keep the opening subject fully visible on frame one and save this transition for changes of location or viewpoint.
