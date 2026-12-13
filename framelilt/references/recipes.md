# Design from the evidence

Choose the sequence that makes the claim legible. Animate real changes. Keep artwork in assets/ and record any external source and license in a project note. The studio can generate the mark from a monogram, but a distinctive subject usually deserves a custom icon.

## A screenshot with one important control

Start with a tightly typeset question. Reveal the complete screenshot. Move the camera into the control, let the viewer read, then ring it. Return to the same framing with the changed state. spotlight uses a source image of any aspect ratio. target is [left, top, width, height] in **source pixels**. Capture the entire word or button. The crop, halo and pointer follow those coordinates. at and duration set when and how long the camera moves. Use point false to suppress the annotation.

```json
{"stage":"spotlight","file":"screen.png","target":[80,124,334,98],"at":0.44,"duration":0.77,"say":"Look at the export button.","caption":"Look at the/*export button.*","seconds":2.2,"cues":[[0.34,"swipe",0.12,-0.25],[1.26,"snap",0.11,0.3]]}
```

## A command with real output

Save the actual output in assets/branch.txt. For example run `git branch --show-current` in a repository with a named branch. Supply 1–7 lines of up to 56 characters each. Shorten by selecting relevant lines and disclose any omission. playback types the submitted command then reveals each line with a zero-based highlight. Keep the screen still long enough for the last line. Use terminal for a longer help excerpt.

```json
{"stage":"playback","file":"branch.txt","command":"git branch --show-current","highlight":0,"type_seconds":0.72,"chip":"Current branch","say":"Here's the branch you're on.","caption":"Your *current branch*","seconds":2.6,"cues":[[0.32,"key",0.12,0],[0.94,"snap",0.13,0.4]]}
```

## A process the screen cannot show

Use [the Git artwork source](../examples/git-switch/design.py) as a working model for generating assets. It draws an original badge, track and command frames with bundled fonts. Keep each independently moving piece on transparency. Create a sequence layer for each piece. For a toggle, give the badge two resting positions. Hold its current position until the word that changes the state. Travel for about 0.29 s, slightly overshoot, then settle over about 0.14 s. Align a click with the arrival. Repeat the action in reverse and return to the exact initial pose.

Set until on a layer to retire it when its successor appears. This avoids overlapping transparent shadows. Use proof_at on the beat to inspect a particular frame in the proof. These times are in local seconds. See [the full sequence schema](studio.md).

## Keep quality across topics

- Put the user's subject in the first two seconds. In a chapter break, use the same object cropped at the edge instead of introducing an unrelated background.
- Match the beginning of a new shot to the end of the previous one. Example: an attached screenshot lands beside the typed filename, then the same file fills the display.
- Check a frame with all words visible. If the main noun is tiny, cut copy or add another beat. If an illustration still reads with the labels hidden, the composition is working.
- Inspect both sides of a cut. A polished still can conceal a jump, overlong entrance or unreadable last word.
