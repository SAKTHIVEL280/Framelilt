# Run on another machine

Copy the whole framelilt folder. Keep the fonts, licenses, scripts and examples together. For project installation use .agents/skills/framelilt for Codex, Antigravity and OpenCode or .claude/skills/framelilt for Claude Code. A shell-enabled agent can also open SKILL.md by path.

Use a Python 3.12 virtual environment with FFmpeg and ffprobe on PATH. K is the directory containing SKILL.md. The following examples assume a Unix shell. On Windows call the same scripts with the full path to the Python executable and script.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'numpy>=2,<3' 'Pillow>=11,<14'
python "$K/scripts/produce.py" doctor
python "$K/scripts/produce.py" demo replay-codex
python "$K/scripts/produce.py" demo replay-git --example git-switch
python "$K/scripts/produce.py" demo replay-pixels --example pixels
```

Choose unused destination directories. Each demo copies the editable shot list and assets, decodes the supplied lossless narration, regenerates the score and effects, renders the frames, then checks the MP4. No sample video is embedded. The CLI compares the new file with a reference SHA-256 from the clean rebuild. Encoder and font library versions can affect file hashes. Compare the proof and motion if a different encoder creates a different file. The three examples run 76.8 s, 17.9 s and 14.03 s.

For new spoken material install `python -m pip install -r "$K/requirements.txt"`. The first Kokoro synthesis fetches model weights. An offline machine without those weights can use an existing audio clip per beat in voice instead of say. The bundled recordings cover the included examples only. Use no third-party voice, music or artwork without the appropriate rights.

The doctor command checks the local fonts, basic Python modules and FFmpeg features. It reports package presence, not model availability. The checker catches many invalid inputs but cannot judge a visual idea. Set JOBS=2 for lower concurrency. If the host can only chat and cannot run Python or FFmpeg, it can write the storyboard but cannot render on that host.

Suggested test prompt for a new agent

> Use framelilt to make a finished 20-second video about a useful terminal shortcut. Verify the shortcut locally. Create a custom graphic that shows the before and after state. Use the Git example to understand how to animate state changes. Include narration, original effects and a clean freeze frame with the exact shortcut. Render and inspect the MP4, then deliver the film and editable sources.
