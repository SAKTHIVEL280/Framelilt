![FrameLilt — Motion graphics, written in code.](brand/banner.png)

# FrameLilt

An agent skill for making narrated vertical software explainers. FrameLilt combines animated typography, original illustration, close-ups of real output, music and timed effects. The local renderer produces an MP4, captions and editable source files.

![The object-led Short](framelilt/examples/object-cut/proof.jpg)

## Beta 8.1

[Rebuild the 51.8-second Short](framelilt/examples/object-cut/README.md). This update keeps the Beta 8 tools and makes the illustrated style of Beta 7 the starting point. Follow the purple dot across a cut, hear the difference between two click times and watch the closing frame return to the opening. The [arc stage](framelilt/references/blocking.md#follow-one-object) accepts your own cutout and contact times.

[Brand kit and logo files](brand/README.md)

## Beta 8

[Rebuild the 44.93-second Short](framelilt/examples/studio-cut/README.md) with its voice, custom graphics and timing test. The [laptop stage](framelilt/references/showcase.md) fits your screenshot into a device and positions captions using the visible edges of the letters.

![FrameLilt studio example](framelilt/examples/studio-cut/proof.jpg)

## Layouts

Connect icons, unfold stacked screens and reveal a checklist on the spoken beat. Move captions independently of the artwork. [Try the layout exercise](framelilt/references/blocking.md) with the included assets.

## Camera controls

Compose camera moves around a specific control, leave captions anchored and hand off between shots with a short directional transition. [The camera guide](framelilt/references/camera.md) includes a two-shot example and a local comparison tool for measuring pacing, contrast, audio and long holds.

## Covers and playback

Plan a [thumbnail inside the film](framelilt/references/covers.md), compare three designs and export the selected frame with its timestamp. Rendered projects without a cover receive a contrast-based candidate to inspect. Use [the motion recipes](framelilt/references/styles.md#make-the-video-demonstrate-its-own-claim) to demonstrate a sound cue, track the recorded waveform or replay an earlier shot on a phone.

## Artwork and narration

[Product, editorial, diagram and comparison layouts](framelilt/references/styles.md) · [Artwork sourcing and pronunciation checks](framelilt/references/identity.md)

![Five shots from the resolution example](framelilt/examples/pixels/proof.jpg)

For a new branded video, use --brand and register the reviewed logo before rendering. For speech, preview the dry recording and check its transcript. The three replay projects include local narration. The first English recognition run downloads an optional model. For SVG artwork install rsvg-convert or use a PNG.

## Motion review

Use continuous motion through waypoints or a softer stop for a close-up. The renderer also produces frame comparisons at each cut and a motion report for finding possible flashes, jumps and long holds.

[Finishing guide](framelilt/references/finishing.md) · [Two-shot example](framelilt/examples/motion.json)

## Install

```sh
npx skills add SAKTHIVEL280/Framelilt --skill framelilt
```

For manual installation, copy the entire [framelilt](framelilt) folder into your project's `.agents/skills/` or Claude Code's `.claude/skills/`. Restart your agent or point it directly at [SKILL.md](framelilt/SKILL.md). Choose only one installation method.

## Try it

> Use FrameLilt to make a 20-second vertical tutorial about recovering a closed browser tab. Show the loss, animate the shortcut, verify the recovery, and hold the shortcut on the final frame. Render and inspect the film. Include captions and editable files.

## Replay a sample from this repository

Install Python 3.12 and FFmpeg with ffprobe. In a Unix shell run

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install 'numpy>=2,<3' 'Pillow>=11,<14'
python framelilt/scripts/produce.py doctor
python framelilt/scripts/produce.py demo replay-git --example git-switch
```

Open `replay-git/film.mp4`. The samples include narration and run offline after setup. For new speech use local recordings or install `framelilt/requirements.txt` and download the Kokoro weights on first use. No paid rendering service is required.

[Longer Codex example](framelilt/examples/commands/proof.jpg) · [Setup and replay guide](framelilt/references/transfer.md) · [Production guide](framelilt/references/studio.md)

## Beta status and credits

Tested with Codex. The plugin passed Antigravity's strict package validation. Creative results vary by agent. In-app execution in Antigravity, OpenCode and Claude Code remains unverified.

The examples include Codex CLI help output, Git output and synthesized Kokoro narration via Moonshine Voice. Font notices accompany [Noto](framelilt/assets/OFL.txt) and [Adwaita](framelilt/assets/Adwaita-OFL.txt). No third-party reference videos or their soundtracks are bundled. No project-wide license has been selected.
