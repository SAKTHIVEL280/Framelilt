# Design the thumbnail as a shot

Before the first render, decide what the viewer will recognize in a fraction of a second. Pick one object that actually appears in the film and a claim the video proves. Compress the claim to two lines and roughly three to six words. Use a strong noun or outcome on the second line. Avoid tiny code, a collage of unrelated logos or a new claim introduced only by the cover.

## Make three candidates

Place the hero cutout in assets/ and save cover.json beside story.json. Use the existing studio.json credit or supply a shorter channel name. The file path is relative to assets/. Supply a transparent PNG with clear margins around the object. A landscape hero around 1.2 times as wide as it is high works well. Preserve any required mark spacing. Use shadow false when the artwork already contains a shadow or has strict usage terms.

```json
{"file":"lake.png","line":"Half the size","punch":"25% left?","design":"focus","shadow":true}
```

Run `python "$K/scripts/produce.py" cover my-film`. Compare cover-options.jpg at its native small size. From left to right the options are focus (dark reversed payoff), type (headline above the object with an accent stroke) and press (dashed frame on graph paper). Choose by readability, clarity of subject, separation from the background and fidelity to the actual demonstration. Set design to the winner, run again and inspect cover.png. Remove a word before reducing the type. Keep the channel name subordinate. Do not copy another creator's icon, title, handle or watermark.

## Include it in the video

Use a natural reveal as a cover stage. Put this object inside the story array. The voice carries the story forward while the artwork settles in 0.38 seconds. Give the viewer time to absorb the result. Use a real sentence in subtitle. Let the cover stay sharp. Avoid a separate silent opening slate.

```json
{"stage":"cover","say":"Only a quarter of the pixels remain.","caption":"Half the size/25% left?","subtitle":"Only a quarter of the pixels remain.","seconds":2.1,"cues":[[0.14,"snap",0.08,0]]}
```

After render, check thumbnail.jpg and thumbnail-time.txt. The JPEG comes from the encoded movie. Inspect the surrounding frames and select the same moment in a publishing app that uses frames from the Short. Deliver the cover art, frame time, movie and captions together. Never publish without permission.

If a film has no cover stage, the renderer compares up to five existing frames for center contrast and saves frame-options.jpg and the selected thumbnail. Treat that choice as provisional. If the text is incomplete, the picture is unclear or the subject is off center, replace it with a designed cover. A standalone PNG is not automatically part of the film.
