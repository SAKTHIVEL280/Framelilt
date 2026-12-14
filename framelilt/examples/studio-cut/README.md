# This Short Is Code

A 44.93-second vertical film for **merely a solo dev**. The master is film.mp4. Use captions.srt for closed captions. The selected cover is held at 11.50 seconds. The artwork, original FrameLilt icon and narration are included.

## Rebuild

Use Python 3.12, NumPy 2, Pillow 11–13 and FFmpeg with ffprobe. In the skill directory, copy the example to a fresh folder for editing.

```sh
export FRAMELILT="$PWD"
cp -R examples/studio-cut ../my-cut
python ../my-cut/build.py --proof
python ../my-cut/build.py
```

In the standalone project, leave solo-short and framelilt side by side and run python solo-short/build.py instead. The standard sequence layers in story.json stand in for art.py, which supplies this project's custom scenes. Use build.py to render them. Use --resume only after an interrupted render with unchanged inputs. Use coverart.py to regenerate the hero art. For new speech, install the skill requirements and run build.py --speak. Check timing and pronunciation again.

The before and after shots use click_at to trigger both the marker and the sound. The shared ball lands at 0.78 seconds. The prompt is condensed. Desktop, cursor, code excerpts, file list and timeline are illustrative reconstructions. The voice waveform comes from the actual dry recording. The phone replays the opening animation. The narration uses the Kokoro af_heart preset via Moonshine Voice. Music and effects are synthesized locally. Font notices are in the skill assets. Replace the channel credit, paths, artwork, prompt and demonstration before adapting this to another subject.
