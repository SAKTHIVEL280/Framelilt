# FrameLilt

![FrameLilt identity](identity.png)

**Motion graphics, written in code.**

The two lime strokes form a forward-leaning F. The dot carries motion between scenes. In the film, it starts as a bouncing object and returns at the loop point.

## Artwork

Use [icon.png](icon.png) for a plugin or avatar. Use [wordmark.svg](wordmark.svg) on a light surface or [wordmark-inverse.svg](wordmark-inverse.svg) on a dark surface. The [freestanding symbol](symbol.svg) is for light backgrounds. The [one-color mark](mono.svg) works for print. Keep clear space equal to at least one dot diameter. Keep the dot and the F together in static artwork.

Use the short name **FrameLilt** in prose and the lowercase **framelilt** for folders and commands. The heading face is Adwaita Sans at 735 weight with optical size 32. Use regular weight for body copy. The wordmark exports contain vector outlines.

|Color|Hex|Role|
|---|---|---|
|Ink|`#17132D`|Text and dark surfaces|
|Iris|`#7142F5`|Motion and active controls|
|Lilac|`#A48AFF`|Fold and motion trails|
|Lime|`#C1FB70`|Foreground on ink|
|Paper|`#F8F6FF`|Light surfaces and reversed type|

In motion, bring the dot into position on the beat, then hold the complete mark. Animate its position as a unit when the audience needs to read it. Keep the artwork clear of other channel branding.

## Regenerate

Use Python with fontTools, the bundled Adwaita Sans and rsvg-convert. Run `python brand/draw.py` from the repository root. The build script writes the public exports and refreshes the skill's icon. Run `python package.py` to rebuild the two ZIPs. The plugin reads the same PNG used by the skill.

[Adwaita license](../framelilt/assets/Adwaita-OFL.txt)
