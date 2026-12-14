---
name: framelilt
description: Direct and render original vertical explainers for products, software, comparisons and concepts with kinetic typography, custom animated graphics, screen close-ups, verified terminal demos, narration, music and synchronized effects. Use for a storyboard, production-ready project, or finished vertical MP4.
---

# FrameLilt — Produce a kinetic software explainer

Deliver a playable MP4, captions, thumbnail, selection time and editable sources. Everything below resolves relative to this SKILL.md. Read [the production guide](references/studio.md) and [motion and sound direction](references/direction.md) and inspect the relevant examples before designing. A sample is a reference for craft. Change the art direction, subject and demonstrations to suit the brief.

|Study|What to carry into the new film|
|---|---|
|[Object proof](examples/object-cut/proof.jpg) · [rebuild guide](examples/object-cut/README.md) · [art](examples/object-cut/art.py)|Default visual direction. Carry one recognizable object through a demonstration, a comparison and a seamless loop.|
|[Codex proof](examples/commands/proof.jpg) · [story](examples/commands/story.json)|A typographic hook, product sticker, recurring corner motif, phone, precise crop, command entry, source highlight, fix, recap.|
|[Git proof](examples/git-switch/proof.jpg) · [story](examples/git-switch/story.json) · [art generator](examples/git-switch/design.py)|An orange branch badge becomes a two-position switch. Its position is driven by verified Git state. Use the same idea of an object doing the explanatory work.|
|[Resolution proof](examples/pixels/proof.jpg) · [story](examples/pixels/story.json) · [illustration](examples/pixels/design.py)|A product close-up, monochrome editorial question, branching diagram, animated comparison and a geometric payoff.|

## Before designing shots

1. Follow [brand sourcing and voice checks](references/identity.md). Identify the actual products and publishers. Find, inspect and stage official or permitted artwork yourself. Use --brand for a branded film. A logo from a different product or an invented badge is a failed check. Never present the illustrative marks in sample replays as official.
2. List hard-to-pronounce names, acronyms, commands and figures. Verify pronunciations. Build the dry voice first, check its transcript and fix uncertain lines before setting word marks. Preserve exact spelling on screen.
3. Choose the treatment from [the visual styles guide](references/styles.md). Use the subject to determine framing, scale, action and pace. Plan the proof before selecting transitions.

4. Design [three cover options](references/covers.md) and place the winner inside the film as a natural reveal. Make the claim concrete enough to prove in the opening. When the subject is the tool itself, use [a visible test, actual waveform or moving replay](references/styles.md#make-the-video-demonstrate-its-own-claim).

## Direct the film

Start with the [object example](examples/object-cut/README.md) unless the brief specifies another style. Give one subject a visible action, match its position across a cut, and bring it back for the payoff. Use clean negative space, mixed-weight type, contact shadows and synchronized accents. Use [arc](references/blocking.md#follow-one-object) for a moving cutout when the action fits. Check the [spacing guide](references/showcase.md). For a workflow that needs a full interface, use the [desktop example](examples/studio-cut/README.md) or a laptop shot.

Plan the [layout and shot handoff](references/blocking.md) before choosing camera motion. Use a hub to connect an idea to real tools, a stack to turn one prompt into several examples or a checklist to make results easy to scan. Make caption placement respond to the subject. Inspect four neighboring shots together. If the viewer could swap their graphics without changing the argument, redraw the evidence.

Read [camera and comparison techniques](references/camera.md) before blocking a new film. Identify a subject that deserves a close-up and a relationship that needs a wider view. Coordinate camera keys, caption entrances and sound. If relevant footage is available, compare the rendered film with clips of the same treatment using scripts/benchmark.py. Review any differences, correct the specific shots and inspect the new encode.

Use [the finishing guide](references/finishing.md) for the shot plan, type hierarchy, sound timing and final review. For a new film, storyboard the problem, action and proof before committing to the full script. Test the most demanding transition at phone size early. Reserve time to correct it before rendering the full film.

For sequence layers, choose flow to pass through intermediate positions, soft for a controlled landing and smooth for distinct stops. Study [the matched cut example](examples/motion.json). Match the position of the subject across a cut when the viewer needs to follow it.

## Build for the brief

1. Find the smallest surprising outcome and verify it. Save a screenshot, output file or original illustration. For software, run the example locally when possible. Remove personal data. Distinguish a reconstruction from a live capture.
2. Write the hook and the proof as a pair. Show the visual problem by about second two. Use a short line of regular type, a larger bold noun, and one reversed phrase when appropriate. The payoff returns to the same framing so viewers can compare.
3. Choose one object with a recognizable silhouette. Draw it with Pillow or SVG, or use an authorized cutout. Animate its parts, move it into the next scene, then show its changed state. Create the artwork even if the user only supplies a topic. For a new subject use [the shot recipes](references/recipes.md). Generic text cards alone rarely explain a process.
4. Make the composition change with the argument. Alternate words above and below evidence, zoom into one detail, draw a connector, then leave a quiet reading beat. Keep the product, filenames, options, units and actions consistent. End on a frame worth saving.
5. Time narration first. Enter marks for critical words and cue the click, landing or sweep to the object. Avoid a sound on every word. Use accurate subtitles for abbreviated captions. See [motion direction and no-cost asset sources](references/direction.md).

## Run locally

Use Python 3.12 and a recent FFmpeg with ffprobe. Set K to the absolute installed skill directory. In a project virtual environment install requirements.txt for new English Kokoro narration. The first synthesis downloads weights. For supplied voice clips and offline examples, only NumPy and Pillow are needed beyond FFmpeg. No paid renderer or hosted inference is required. Use a clean project outside the skill.

```sh
python "$K/scripts/produce.py" doctor
python "$K/scripts/produce.py" new my-film --name "Project name" --accent "#2465ee"
# For a branded project add --brand "Exact product name" to new above.
# Stage the assets, then write my-film/story.json.
python "$K/scripts/produce.py" voice my-film
# For spoken English with Moonshine installed
python "$K/scripts/listen.py" my-film
# For a designed thumbnail, create cover.json and stage the hero first.
python "$K/scripts/produce.py" cover my-film
python "$K/scripts/produce.py" check my-film
python "$K/scripts/produce.py" proof my-film
# Inspect proof.jpg, edit the story or assets, then render.
python "$K/scripts/produce.py" render my-film
```

The new project starts with an empty shot list. Fill it with the requested story. Use studio.json to set the mark, accent, terminal details and credit. Do not carry the sample's app name or UI into an unrelated project. If the user requests a sample replay, use the [offline commands](references/transfer.md) instead.

## Acceptance

Review opening.jpg, every review-*.jpg and cuts-*.jpg, and the encoded motion at important transitions. Inspect motion.json for flagged frames and mix levels. Use the [review procedure](references/finishing.md#read-the-encoded-review) to check each candidate. Inspect the paid-off visual, callout accuracy, last readable word, cursor, safe areas, glyphs, full command and timing against the audio. Speak the copy aloud or audition when possible. Fix defects and rerender. Inspect film.mp4, captions.srt, thumbnail.jpg and thumbnail-time.txt. Check the selected image at phone size. Report artwork sources, reconstructions, pronunciation exceptions, dependencies and checks you could not perform. A numeric comparison cannot prove visual quality.

For older projects with an art field and no stage, use [the legacy format](references/format.md). Use stage for new work.
