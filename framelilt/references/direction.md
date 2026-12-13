# Direction and evidence

Six local 360×640 Shorts from [InsiderForce](https://www.youtube.com/@InsiderForce/shorts) were decoded end to end. The measurements below describe this sample. The ordinary videos tab and remaining Shorts were unavailable. Use the channel as a design reference and create original subjects, words, audio and branding.

|Short ID|Frames|Seconds|Median gray / 255|Median gap between large changes|Stereo peaks near changes / selected peaks|
|---|---:|---:|---:|---:|---:|
|GSYlkcNTIAo|2556|85.20|240|3.42 s|22 / 128|
|HMYQqZfFsBQ|2588|86.35|240|3.40 s|23 / 140|
|MBAwGQTOOe4|2635|87.92|243|3.10 s|17 / 120|
|gwdJ9EzNJDI|2804|93.47|240|3.00 s|21 / 125|
|jCPqOB9sZuE|2748|91.60|240|2.50 s|20 / 161|
|GVqRSnXPlqQ|2379|79.30|244|0.75 s|41 / 109|

## Choose the sequence

- Product demo (jCPqOB9sZuE). At 0.1 s a cutout fills most of the upper width. At 0.3–1.5 s words rise individually, with the noun in heavier type. At about 2.3 s the cutout becomes a node above a connected screen. Around 26 s a prompt card leads into an action diagram. Near 70 s the video returns to the physical device. Anchor the hook and payoff to the same object.
- Software explanation (HMYQqZfFsBQ, MBAwGQTOOe4). Use a single dark interface crop, then interrupt it with a centered phrase or numbered reset. Around 30 s in MBAwGQTOOe4 the interface gives way to a staggered list. At roughly 38 s a phone outline holds a short aside. When text in the crop is too small, re-typeset the relevant line.
- Comparison (gwdJ9EzNJDI, GSYlkcNTIAo). Converge small badges into a stack, draw a thin connector, then reveal the destination. Around 74–78 s in gwdJ9EzNJDI the evidence becomes repeated price rows with a colored column. Keep the comparison axis fixed.
- GVqRSnXPlqQ is a separate editorial treatment. Use monochrome cutouts, partial graph paper, dotted outlines and uppercase type. The denser camera moves inflate the change count. Avoid blending that pacing into the software examples by accident.

## Build and mix

On a 1080×1920 off-white canvas start with a 750–870 px wide hero centered near y=600. Set type near y=1320. In text-only beats move it to the center. Use a light source above left, with a short contact shadow plus a diffuse shadow down and right. Favor a single saturated object or semantic highlight. In the five tech samples the median share of pixels with channel spread above 45 was 0.07–1.11%. A dark interface can occupy a quarter of the canvas without adding much color.

Reserve about six frames for a word to rise and darken. Keep the full line centered throughout. Let important words settle before cutting. Tie movement to meaning, such as drawing a connector from the input before revealing the output. Use a short pre-cut sweep sparingly. In jCPqOB9sZuE a low stereo peak at 2.49 s follows the first major layout change by 190 ms. A bright 30 ms peak at 7.09 s follows another by 123 ms. Try a soft landing after a large scale change or a dry tick on a small selection. Let the voice lead.

For a new authorized reference run analyze.py and then accents.py with the same arguments, e.g. `python scripts/accents.py audit clip.mp4`. Each source needs a unique stem and an audio stream. The analyzer uses every frame timestamp, downsamples to 90×160 for motion and tone, and measures overlapping 20 ms FFT windows at 10 ms intervals. Large changes mean a mean absolute RGB step of at least 10 with 320 ms suppression. The flux peaks include speech. Stereo peaks use the strongest 15% of side RMS windows, a −54 dBFS floor and 200 ms suppression. Near means within 160 ms. Centered effects may disappear and stereo music can dominate. Inspect peaks alongside their pictures before assigning sounds. Neither detector identifies a sound library or isolates stems.

## Free assets

- The bundled Noto Sans and Noto Sans Mono files carry the [SIL Open Font License](../assets/OFL.txt). Keep the license with the font files. All illustrations, the plucked bed and the eight effects are generated locally by the scripts. No stock purchase or paid inference service is needed.
- [Kenney Interface Sounds](https://kenney.nl/assets/interface-sounds) offers 100 CC0 interface sounds. Audition a few for select, close and error. Convert a chosen clip to mono 24 kHz via read() in sound.py and add it to events. Trim leading silence.
- [Poly Haven](https://polyhaven.com/license) offers CC0 models, materials and HDRIs. For a physical device, light an original model in Blender with a studio HDRI and export a transparent PNG for image. For real software, use an authorized capture from a clean demo account. Record URLs, creators, license, crop and modifications for each added asset. Check marks and recognizable people separately.

## Delivery checks

Decode the whole export with `ffmpeg -v error -xerror -i film.mp4 -f null -`. Compare ffprobe frame count against the sum of timeline frames and stream durations within one frame. Check `ffmpeg -i film.mp4 -af ebur128=peak=true -f null -` for intelligible voice, roughly −14 to −16 LUFS integrated and true peak below −1 dBFS. Listen when available. Review each beat at entry, middle, and last readable frame, including the cut on either side. At phone size check that the bug, result and text remain obvious with sound off. Inspect glyphs, overlaps, shadow edges, narration timing and claims. Record any checks that could not be made.

## Distinguish likely background music from accents

After analyze.py and accents.py, run `python scripts/repeats.py audit references/*.mp4` on the same files. This optional pass compares 200 ms stereo side clips at 12 kHz across distinct sources. It suppresses frequencies below 59 Hz, partially whitens the spectrum, and searches ±40 ms for the best normalized cross-correlation. The CSV includes candidates scoring at least 0.53. Use small groups for a large library because pair counts grow quadratically.

Look first for several strong matches at one time difference across the same pair of films. In the six-file study, 45 pairs of peaks from GSYlkcNTIAo and HMYQqZfFsBQ reached 0.75 correlation or higher with a lag-adjusted time difference rounding to 0.00 seconds. Other pairs repeatedly matched at offsets of 5.90 or 9.21 seconds. This is consistent with a common backing track. Treat those peaks cautiously when counting effects.

Then look for matches at unrelated time differences that land at similar visual moments. The low event at 68.35 s in GSYlkcNTIAo matches ones at 18.19 and 33.52 s in gwdJ9EzNJDI with correlations of about 0.95. All three peaks occur 17–23 ms after large visual changes. A recurring impact is plausible. Recreate the timing with an original cue. Similar tones can also correlate by chance.

For a measured comparison run `python scripts/compare.py checks/film audit/clipA audit/clipB > compare.md` after analyzing both references and the render. Compare within a single style family. If near-still frames dominate, inspect the specific intervals before adding movement. If side energy is low, listen to the backing and effects on stereo speakers before raising their levels. Keep speech intelligible.

## Turn a reference moment into a draft cue

Run `python scripts/cue_map.py audit/clipA audit/clipB` after the frame and stereo passes. Each cue-map.json lists large picture changes, their nearest decoded frame, measured stereo events within −240 to +250 ms assigned to the closest change, and a draft cues array compatible with story.json. For an analogous transition, copy just the cues array into the incoming beat, retime to its action and audition. The suggested offset allows for a sweep's own rise time. Empty arrays mean no detected nearby side peak. Centered sounds may still be present. The tool proposes an original substitute from frequency and duration, so the cue name is an editorial choice. Check repeats.csv for likely backing music before using a candidate.
