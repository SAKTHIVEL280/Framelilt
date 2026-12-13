# Motion and sound direction

Start with a visible change the viewer can explain in one sentence. Choose a single object that can move between the opening, the demonstration and the payoff. For software tutorials, try a major composition change every 2.5–3.5 seconds. Keep the image steady for longer when a viewer needs to read a command. Use smaller movements inside the shot to guide attention.

## Choose the sequence

- **Product demo.** Show a large cutout by 0.1 s. From 0.3 to 1.5 s, bring words up individually and give the noun extra weight. At about 2.3 s, shrink the cutout into a node and draw a line to the screen below. Turn a prompt into an action diagram. Return to the physical device to show the outcome.
- **Software tutorial.** Isolate the relevant part of a dark interface. Break up longer demonstrations with a centered phrase or numbered step. Stagger a short list, then frame a side example inside a phone outline. Typeset the active line separately if the crop is hard to read.
- **Comparison.** Bring small badges into a stack, draw a thin connector and reveal the destination. Align repeated rows on one axis. Highlight the deciding column and keep it fixed while the values change.
- **Editorial aside.** Use monochrome cutouts, partial graph paper, dotted outlines and uppercase type. Reserve rapid camera changes for a short aside. Return to the slower pace before showing detailed evidence.

## Build and mix

On a 1080×1920 off-white canvas start with a 750–870 px wide hero centered near y=600. Set type near y=1320. In text-only beats move it to the center. Use a light source above left, with a short contact shadow plus a diffuse shadow down and right. Favor a single saturated object or semantic highlight. For a restrained palette, start with saturated accents covering about 1% of the canvas. A dark interface can occupy a quarter of the canvas without adding much color.

Reserve about six frames for a word to rise and darken. Keep the full line centered throughout. Let important words settle before cutting. Tie movement to meaning, such as drawing a connector from the input before revealing the output. Use a short pre-cut sweep sparingly. Try a low stereo accent 190 ms after a major layout change or a bright 30 ms tick about 120 ms after a selection. Try a soft landing after a large scale change or a dry tick on a small selection. Let the voice lead.

For a new authorized reference run analyze.py and then accents.py with the same arguments, e.g. `python scripts/accents.py audit clip.mp4`. Each source needs a unique stem and an audio stream. The analyzer uses every frame timestamp, downsamples to 90×160 for motion and tone, and measures overlapping 20 ms FFT windows at 10 ms intervals. Large changes mean a mean absolute RGB step of at least 10 with 320 ms suppression. The flux peaks include speech. Stereo peaks use the strongest 15% of side RMS windows, a −54 dBFS floor and 200 ms suppression. Near means within 160 ms. Centered effects may disappear and stereo music can dominate. Inspect peaks alongside their pictures before assigning sounds. Neither detector identifies a sound library or isolates stems.

## Free assets

- The bundled Noto Sans and Noto Sans Mono files carry the [SIL Open Font License](../assets/OFL.txt). Keep the license with the font files. All illustrations, the plucked bed and the eight effects are generated locally by the scripts. No stock purchase or paid inference service is needed.
- [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) offers 100 CC0 interface sounds. Audition a few for select, close and error. Convert a chosen clip to mono 24 kHz via read() in sound.py and add it to events. Trim leading silence.
- [Poly Haven](https://polyhaven.com/license) offers CC0 models, materials and HDRIs. For a physical device, light an original model in Blender with a studio HDRI and export a transparent PNG for image. For real software, use an authorized capture from a clean demo account. Record URLs, creators, license, crop and modifications for each added asset. Check marks and recognizable people separately.

## Delivery checks

Decode the whole export with `ffmpeg -v error -xerror -i film.mp4 -f null -`. Compare ffprobe frame count against the sum of timeline frames and stream durations within one frame. Check `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -` for intelligible voice, roughly −14 to −16 LUFS integrated and true peak below −1 dBFS. Listen when available. Review each beat at entry, middle, and last readable frame, including the cut on either side. At phone size check that the bug, result and text remain obvious with sound off. Inspect glyphs, overlaps, shadow edges, narration timing and claims. Record any checks that could not be made.

## Distinguish likely background music from accents

After analyze.py and accents.py, run `python scripts/repeats.py audit references/*.mp4` on the same files. This optional pass compares 200 ms stereo side clips at 12 kHz across distinct sources. It suppresses frequencies below 59 Hz, partially whitens the spectrum, and searches ±40 ms for the best normalized cross-correlation. The CSV includes candidates scoring at least 0.53. Use small groups for a large library because pair counts grow quadratically.

Look for repeated matches at a consistent time offset between two clips. A steady offset across many peaks may indicate shared backing music. Exclude those peaks when estimating how often to add effects.

For matches at unrelated offsets, check the picture. A low transient landing about 20 ms after several large changes suggests an impact cue. Test an original impact one frame after the change and compare it with a version on the cut. Similar tones can also correlate by chance.

For a measured comparison run `python scripts/compare.py checks/film audit/clipA audit/clipB > compare.md` after analyzing both references and the render. Compare within a single style family. If near-still frames dominate, inspect the specific intervals before adding movement. If side energy is low, listen to the backing and effects on stereo speakers before raising their levels. Keep speech intelligible.

## Turn a reference moment into a draft cue

Run `python scripts/cue_map.py audit/clipA audit/clipB` after the frame and stereo passes. Each cue-map.json lists large picture changes, their nearest decoded frame, measured stereo events within −240 to +250 ms assigned to the closest change, and a draft cues array compatible with story.json. For an analogous transition, copy just the cues array into the incoming beat, retime to its action and audition. The suggested offset allows for a sweep's own rise time. Empty arrays mean no detected nearby side peak. Centered sounds may still be present. The tool proposes an original substitute from frequency and duration, so the cue name is an editorial choice. Check repeats.csv for likely backing music before using a candidate.
