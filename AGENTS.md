# Working in this repo (instructions for the agent)

For new human roles, use the original coaster lead painter with episode-specific designs. Follow the [portrait and 3D world review](docs/NEW-DESIGNS.md#preserve-the-coaster-portrait-style). Inspect the reference comparison, world sheet and three-view camera board before delivery. Correct style drift before rendering. Preserve the full Ryan voice and approved caption styling.

For every new series episode, follow the [original renderer lighting and effects rules](projects/coaster/EFFECTS.md). Plan the light, reflective surfaces and atmosphere with each scene. Keep the approved cast, camera direction, captions and Ryan narration intact. Review the actual rendered shots before delivery.

For new Ricks Clips series scripts, apply [/ricks-story](.claude/skills/ricks-story/SKILL.md) before drafting. Pair each line with an intentional angle and reveal. Preserve approved scripts for camera-only edits.

Follow [the camera guide](docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

**[Let the script decide the cast and world](docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Automatic Ryan delivery and complete video workflow](docs/RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, episode-specific cast and visual style through final export.

**[Use the included Qwen3 Ryan model](docs/BUNDLED-RYAN.md)** · For new episodes with the full 1.7B weights, set `RYAN_BUNDLED=1` before setup and narration. Keep that setting in new terminals. With it unset, the original Q5_K workflow remains available.

**[Voice and character workflow](docs/VOICE-AND-CAST.md)** takes precedence for this series. Use the selected Qwen3-TTS Ryan voice, audition connected phrases, then lock the reviewed take. Choose only the characters the script needs and keep their designs consistent within the episode. Check the actual shots before release.

## Coaster series workflow

For the editable coaster example and its sequels use CLAUDE.md and projects/coaster/README.md for setup, cast verification, captions, audio and delivery. Use COASTER.bat on Windows or studio.py with Python 3.12 on a compatible host. The example uses illustrated leads on 3D sets, the selected Ryan narrator, a score and effects. PRODUCTION.md governs this series, including voice generation and licensed audio. Preserve each release in Git. Use fresh audio for new stories. Where earlier instructions specify RENDER.bat, local-only rendering, new characters or the legacy folder layout, follow the series workflow instead for these projects. Continue to show the requested previews and disclose any unmet checklist items.


For owner-requested remakes, match the supplied cast, script and shots. Show the preview sheet for review before rendering. New-story and new-cast rules apply to original projects.
**RULEBOOK.md is mandatory: follow it 100% of the time unless the user explicitly says otherwise, and tick its PRE-DELIVERY CHECKLIST before anything ships.**

Read RULEBOOK.md, then docs/01, docs/05 and docs/07 (the measured 19-video Ricks study) before doing anything.
**Before any full render, run `python3 tools/study/qa_motion.py <preview.mp4>` and fix it until it passes.** Then:

1. **Style is locked.** Every character uses the characters/rick.js bundle with episode-specific portraits in the approved Ricks-style look. Compare against
   reference/ricks-study/ before showing anything. Never fall back to the kit's default characters.
2. **Cast continuity.** Choose any script-appropriate cast, including none. Build a fresh world. Preserve them throughout that episode.
3. **Something moves every frame.** Plan a word-by-word action timeline: every clause gets a story action and a camera move. Stack ≥ 4 of the
   7 motion layers per shot (docs/07 §3). Transitions are camera moves, and the composition changes every ≤ 2.2 s.
   No empty shots, no parked or slow straight-line camera, no hat-only or cropped-face frames, no over-zoom, no camera through walls.
4. **Check a still from the middle of every shot** before handing over a render package.
5. **For the coaster series use Ryan or the requested recording. For other projects preserve the supplied voice.**
6. **Render on the user's PC** (RENDER.bat). Cloud rendering is for stills and previews only.
7. **Real music/SFX** from the user's local sound folder, kept quiet under the voice, new music every video. Never clip words when trimming.
8. Visible-but-slight face glow (screen blend 0.4). Captions via tools/captions.py.
9. Keep working files per project in `<Projects>\<Project>\{Raw,Work,Rendered}`; never overwrite a previous render.
10. Scripts are original. Use the triple hook (docs/03) and the Ricks formula (docs/02). Check the topic isn't already saturated with copycat videos.
11. Never commit API keys.
12. After each upload, add any new corrections to docs/05.

**Before modelling anything, research it (RULEBOOK 52).** Record it in `projects/<slug>/references.json`; renders are blocked without it.
