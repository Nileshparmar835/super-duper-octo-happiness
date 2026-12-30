# Produce a short from this repository

**[Automatic Ryan delivery and complete video workflow](docs/RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, recurring cast and visual style through final export.

**[Use the included Qwen3 Ryan model](docs/BUNDLED-RYAN.md)** · For new episodes with the full 1.7B weights, set `RYAN_BUNDLED=1` before setup and narration. Keep that setting in new terminals. With it unset, the original Q5_K workflow remains available.

**[Qwen3-TTS Ryan film](projects/coaster/release/Coaster-Qwen3-Ryan.mp4)** · [Clean Ryan narration](projects/coaster/audio/Qwen3-Ryan.wav) · [Rebuild instructions](docs/QWEN-RYAN.md)

Use Qwen3-TTS Ryan for every new episode, including technical explainers. Keep the same warm, energetic English delivery as the approved coaster film. Only switch narrators on explicit request.

**[Voice and character workflow](docs/VOICE-AND-CAST.md)** takes precedence for this series. Use the selected Qwen3-TTS Ryan voice, audition connected phrases, then lock the reviewed take. Keep the same owner and rival designs across new worlds. Check the actual shots before release.

**[Technical and educational videos](docs/TECHNICAL.md)** · [Example 3D sheet](docs/examples/perspective/sheet.jpg)

Use `/topic-scout` for research and ranked ideas. Use `/technical-explainer` for a puzzle, experiment, evidence and visual payoff in a custom 3D world. For technical briefs, follow these skills through short-director before building scenes.

**[Start with the production guide](PRODUCTION.md)** · [Visual recipe](docs/SERIES-LOOK.md) · [32-shot Ryan sheet](projects/coaster/release/world-M5.jpg)

For this series use PRODUCTION.md and docs/QWEN-RYAN.md wherever legacy examples differ. The current baseline is projects/coaster/release/Coaster-Qwen3-Ryan.mp4. Use its saved Qwen3-Ryan.wav for exact narration. Keep earlier releases for comparison.

Project workflows live under .claude/skills. Read short-director/SKILL.md for a new brief, script-writer/SKILL.md for dialogue and timing, world-builder/SKILL.md for the setting and each shot, park-visuals/SKILL.md for staging, ryan-narration/SKILL.md for sound and short-release/SKILL.md for delivery. Run the project virtual environment from the repo root. Show the sheet and narrated proof before final rendering when review is requested.

Read docs/QWEN-RYAN.md first. Ryan is the selected narrator for this series. Use python studio.py narrate to check the voice before the final. Use python studio.py voice for the existing film. Do not layer narration on a previously voiced soundtrack.
Start with the version 7 lighting and weather section of projects/coaster/README.md. Check release/lighting-v7.jpg and release/lighting-reel.mp4 before the full motion preview. Keep the illustrated cast. For new scenes adapt the material rules, weather shot IDs, lamp positions, wet plane height and timing to the actual new set. Review reflections and avoid covering the cast with rain. The source runs these effects at render time.
For the underlying 3D sets start with projects/coaster/release/coaster-3d-v6.jpg and world-preview-v6.mp4. Read the version 6 review section in projects/coaster/README.md. Preserve the opening truss, station curve, side terrain and camera-mounted car. The v5 film is historical.

Read AGENTS.md, RULEBOOK.md and the relevant visual and sound guides. The owner requested the same two leads and visual style for this series. Preserve those leads in sequels whenever requested. Keep the owner as the default presenter even when the world changes. Follow the user's current brief if it differs.

## First look

Open projects/coaster/release/characters.png, coaster-comparison-v5.jpg and coaster-v5.mp4. The left panel in the character study is a reference crop. The right panel is drawn in code. The comparison sheet labels the film on the left. Treat the reference JPEGs as comparison material. Do not paste them into the animation or animate the sheet itself.

## Rebuild the example

1. Use Python 3.12, FFmpeg with libx264 and FFprobe on PATH. Windows users can run SETUP.bat. For Linux use a virtual environment, install requirements-coaster.txt with pip, run python -m playwright install chromium and make sure EGL and desktop OpenGL 3.3 are available. CHROMIUM may point to an existing compatible executable.
2. Run python studio.py check and python studio.py cast. Inspect projects/coaster/out/characters.png. When the user asks for a preview first, show it and wait for their requested feedback before the final render.
3. Run python studio.py preview. Inspect the full 180 × 320 proxy, its motion report and out/comparison.jpg. Look at the beginning, midpoint and end of every camera move. Inspect pupils, eyebrows, hands, contact with props, track alignment, readable captions, daylight and nighttime colors. A motion pass alone cannot confirm a visual match.
4. After approval run python studio.py render for the 720 × 1280 film. This runs the preview check again, renders all frames, mixes the bundled coaster audio, checks the final and produces a timestamped film and comparison. Use the selected Ryan preset unless the user supplies another approved voice. Never claim exact audio timing from stills.
5. Preserve completed outputs in release/ under new names if requested. Keep caches and credentials out of version control. When the user requests a push, check the remote, stage the intended changes including deliverables, review, commit and push normally. Verify the remote SHA. If access fails, report it accurately.

## Produce another episode

Run python studio.py new my-story. This creates a separate editable copy with the same cast and shot library. Read projects/coaster/README.md. The clone starts as the example. It does not invent or stage another story automatically. Work inside projects/my-story.

- Rewrite story.json with the title, duration and ordered shots. Each shot has start in seconds, a numeric scene ID and spoken text. Use the approved narration to set times. Do not leave the example captions behind. Keep an action and a camera move for every clause. Use small caption groups and check their spoken alignment.
- For a new location, implement its geometry in scene.js and its movement in render.py. Reassign unused scene IDs or extend timeline.py and the camera-distance table. The example's 32 scenes include a workshop, looping track, crane, fairground, station, road and explosion. Replace those elements if a different story calls for it. Update compare.html and cast.html if a different reference is supplied.
- For the same leads, import the shared parkLead through the toon bundle. Keep head dimensions, cap, hair, clothing and coloring in characters/park_leads.js. Write additional roles in the project's *_cast.js. Keep named poses consistent across shots. Rebuild with python studio.py cast my-story whenever the cast changes.
- For new projects provide a fresh original or authorized timed audio bed at audio/bed.wav. Pass a separate voice with --voice only when approved. Without a bed the new copy renders with Ryan narration alone. The original sample's audio belongs to this coaster story.
- Run python studio.py preview my-story, review, then python studio.py render my-story. Test the final file with FFprobe and inspect every shot for artifacts. Report remaining discrepancies. Do not call an approximate recreation identical.

## Preserve the recurring cast

Before changing a sequel, run `python studio.py verify my-story` on the new copy and inspect `characters/park-poses.png`. Repeat after staging. This checks twelve separate drawings against the v5 baseline. It detects drift from the stored artwork, not fidelity to an unseen source. For an unrelated story replace the roles and make its own baseline separately.

The shared drawing lives in `characters/park_leads.js`. The project portrait function places the origin at the feet. Change the actor's world position and uniform scale to adjust framing. Never stretch one axis to fill the frame. In `scene.js`, castFrames selects the expression variants. Maintain the owner's toothy grin through turns, with the right hand on the hip in shot 03. For shot 05 use the rival's left pointing hand, raised jacket collar, swept hair and angled brow. Check the shadows against the set in the rendered comparison. For an intentional redesign, keep the previous baseline for review and show both versions first.

## Deliver a requested GitHub update

When the owner supplies a destination repository for publishing, inspect its branch and existing changes, work from the current remote tip and keep unrelated edits intact. Include the editable project, shared drawing changes, setup, source audio, timeline, preview, final and QA report. Review the staged file list. Add intended release MP4s explicitly with git add -f on their individual paths. Exclude local caches, tokens and credentials. Run git diff --cached --check and commit. Push to the requested branch without force and compare git rev-parse HEAD against git ls-remote for that branch. Report the verified SHA or the actual failure. Use the signed-in Git client. Never ask for credentials in chat.

For an offline handoff use `python tools/package_studio.py origin/main ../studio.zip` from a clean commit with a verified upstream tracking ref. The archive contains a Windows publisher for that specific release. It will refuse an unexpected base. Check the owner and target in the generated manifest before distributing it.

## Starter prompt for another episode

> Create a new 9:16 episode about [TOPIC] using this repository. Read CLAUDE.md and the coaster setup guide first. Use the recurring owner and rival, preserving their faces, clothing, proportions and linework. Create a new project and verify the 12 poses. Write an original timed script, stage its actions in 3D and build a camera path for each scene. Replace the sample's sets and captions wherever the story changes. Use only my approved narration if supplied and make a fresh audio bed for this episode. Show the character sheet and a contact sheet of every new shot first. Wait for my feedback before rendering the final. Then check the finished video, preserve the editable project and publish the requested changes to [REPOSITORY URL] using signed-in Git. Verify the remote commit and list anything that differs from the brief.
