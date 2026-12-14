# Identify the subject and check the reading

Do this before designing a new film. Use the agent's search and browsing tools yourself. Keep the work local except for public source lookups. Do not upload the user's script, screen captures or private product names to asset sites.

For a film specifically about FrameLilt, use the bundled assets/framelilt.png as the local primary source. It matches the plugin icon. Keep this mark out of unrelated films unless the creator requests a tool credit.

## Find the real artwork

1. List products, organizations and versions in the brief. For each, establish the exact spelling, publisher, product page, icon variant, pronunciation and any UI needed for the demonstration. Verify the product icon separately from its parent company. For a private project inspect the supplied repository for its icon, manifest and design files.
2. Start with the product's current press kit, brand page, official download page or publisher-maintained source repository. Search for the exact product name with “brand assets”, “press kit” or “logo SVG”. Find the full-size downloadable file. A search thumbnail, favicon or a similarly named app is weak evidence. Compare the result with the current product. Prefer a clean transparent PNG or static SVG. Obtain the actual screen for a UI claim, ideally with a fresh local capture.
3. If the official artwork is unavailable, check [Simple Icons](https://github.com/simple-icons/simple-icons) for an exact product match. Its monochrome artwork can differ from a full-color app icon. Read the [usage notes](https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md) and the owner's terms. Free access does not establish permission for every use. Never claim affiliation. Keep attribution and variant restrictions in the project. For other artwork use the [free asset guide](direction.md#free-assets).
4. Stage each candidate, view the light and dark preview, compare the silhouette, colors, proportions and padding, then register the best permitted asset. The agent performs this check. A title or checksum alone does not establish authenticity. Never save credentials or signed URLs in project metadata. Use a public, stable URL or a local file with a public origin page.
5. If no appropriate asset is available, use verified product footage or the exact product name in plain type. State what was unavailable. Never draw a lookalike, use another product's logo, or silently reuse an example badge.

### Stage, inspect and use

Set K to the installed skill directory. The commands below assume a shell. Replace subject, stem and sources as needed. Use a bare filename stem with letters, digits, hyphens or underscores. Each stage command saves a candidate under build/candidates and a light and dark preview. Select one source per candidate. PNG, JPEG and WebP work with Pillow. SVG needs rsvg-convert from librsvg. For unsupported SVG features prefer an official PNG export.

```sh
python "$K/scripts/produce.py" new my-film --name "Python tools" --brand Python
# Primary route. Set IMAGE_URL to the verified direct public image link.
python "$K/scripts/assets.py" my-film python --subject Python --source "$IMAGE_URL"
# Alternative route when the exact monochrome variant is appropriate.
python "$K/scripts/assets.py" my-film python --subject Python --simple python
# A local capture or an asset obtained through an agent connector.
python "$K/scripts/assets.py" my-film editor --subject "Editor screen" --source ./screen.png --origin "$SOURCE_PAGE"
```

Open build/candidates/python.preview.png. Check the source page, intended use and clear space. Set TERMS to the actual relevant usage note or terms URL. Register the reviewed primary mark and any secondary assets separately.

```sh
python "$K/scripts/assets.py" my-film python --subject Python --use mark --terms "$TERMS"
python "$K/scripts/assets.py" my-film editor --subject "Editor screen" --use asset --terms "$SCREEN_TERMS"
```

Registration stores assets/NAME.png and assets/NAME.png.json with source, dimensions, hashes and usage notes. Only mark updates studio.json. A project with a brand checks that its primary mark matches the registered subject and hash. For a comparison use a neutral project, register each logo as an asset and place it in a branch or sequence layer. Use shadow false and keep the logo upright. For a wide wordmark, use product with the original file and shadow false. Inspect the result at phone size.

If shell downloads are blocked, use a browser or repository connector to obtain the actual source and pass its local path. If neither route works, remove the unavailable mark field and set brand_text_only to true in studio.json. This keeps the brand name as plain text. Avoid using this as a shortcut. Do not ship private captures or third-party artwork in the skill package.

## Pronunciation pass

Write the natural narration in say, a faithful transcript in subtitle, and short display copy in caption. Verify names in an official product introduction, recorded talk or pronunciation guide where possible. Listen to the speaker's stress, vowel and letter names. Capitalization alone is unreliable. Confirm whether a word is spoken as a word or as individual letters. When no reliable reading is available, prefer unambiguous phrasing and flag unresolved names.

For English synthesis the built-in dictionary in scripts/diction.py expands common technical terms including CLI, CSS, OpenAI, GitHub and npm. Project rules are literal, case-sensitive and longest-first. Make a pronunciation.json beside story.json for project-specific words. Plain strings are respellings. An ipa object supplies the exact sounds to the installed US English voice. A null value disables a built-in rule. Entries below illustrate alternatives, not a universal reading.

```json
{
  "SQL": "sequel",
  "CLI": {"ipa":"sˈi ˈɛl ˈaɪ"},
  "v2.1": "version two point one",
  "PNG": null
}
```

For a command, flag, path, currency, date, version or ambiguous word, write spoken for that beat. This replaces only the voice input. The dictionary still applies. Use ipa for the whole line if precise phonemes are available. Choose one override per line. A supplied voice file takes precedence. For non-English narration or a reading the synthesizer cannot produce, supply a checked recording.

```json
{"stage":"title","say":"Run git switch -","spoken":"Run git switch dash.","subtitle":"Run git switch -","caption":"git *switch -*","seconds":2.3}
```

### Check the actual audio

```sh
python "$K/scripts/produce.py" voice my-film
python "$K/scripts/listen.py" my-film
```

The voice pass works with the narration beats before visual assets exist. It rebuilds build/voice.wav, build/timeline.json and build/pronunciation-report.json. The report shows the applied rules, remaining technical tokens and the text or phonemes sent to synthesis. Listen to the dry voice around each reported time. Include unusual names even if the report did not flag them.

The optional second command uses Moonshine's local English speech recognizer. Its first run downloads a separate model. Review build/speech-check.json for differences. This check ignores punctuation and spacing and can miss homophones, stress and pronunciation errors. Check commands and names by ear if supported. Never rewrite correct on-screen spelling just to satisfy recognition.

When a line sounds rushed, slow only that beat from 1.05 toward 0.95. Try shorter phrasing, verified phonemes or a supplied clip. Run both checks again. Retime marks, cue times and motion to the final recording. Run a full render after changes, then repeat listen.py on the final voice track. If listening or transcription is unavailable, report that explicitly. Avoid promising flawless diction.
