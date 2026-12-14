# Watch this dot

This 51.8-second example for **merely a solo dev** uses the original voice and visual direction from Beta 7 with the Beta 8 renderer. The cover is visible at 8.37 seconds.

## Rebuild offline

Use Python 3.12 with NumPy 2, Pillow 11–13 and FFmpeg with ffprobe. From the directory containing SKILL.md, copy the project to an unused working directory.

```sh
export FRAMELILT="$PWD"
cp -R examples/object-cut ../dot-film
python ../dot-film/build.py --proof
python ../dot-film/build.py
```

For the standalone archive keep framelilt and solo-short-refined beside each other. Run python solo-short-refined/build.py from their parent. Only use --resume after an interrupted render with unchanged inputs.

Use build.py to run the custom scenes in art.py. The standard sequence entries in story.json are placeholders for the custom renderer. The timing and dry voice are supplied. For changed narration install the skill requirements and use --speak. Check timing and pronunciation again. Regenerate the original illustration with coverart.py when changing the cover. The prompt, code panel and timeline are illustrations. The displayed waveform uses the actual recording. The phone renders the opening again. The voice uses Kokoro af_heart through Moonshine Voice. Music and effects are synthesized locally.

## Adapt the direction

Open with a subject the viewer can follow. Give it a job within the first two seconds. Use an icon, tool or physical object tied to the new topic. Preserve a clean silhouette, one bright accent, a soft contact shadow and short captions with a single emphasized phrase. Keep a light neutral field. Use dots or crosses only when they help reveal movement.

Match the outgoing subject position, scale and direction to the next shot. Here the sphere shrinks to radius 70 at (202,492) before the first fall. The shadow softens as the ball rises. A trail records where it has been. The two timing demonstrations share the same camera and landing. Change only the click time and corresponding marker. The final frame returns to the opening. Inspect these joins in cuts-*.jpg and at normal speed. Replace the channel name, subject, art, prompt and repository path in a new film.
