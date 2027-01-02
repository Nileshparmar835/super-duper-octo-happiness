# Produce a short from this repository

**[3D rules](docs/3D-RULES.md)** apply to every 3D episode. A Short may be any length up to 60 seconds.

For new human roles, use the original coaster lead painter with episode-specific designs. Follow the [portrait and 3D world review](docs/NEW-DESIGNS.md#preserve-the-coaster-portrait-style). Inspect the reference comparison, world sheet and three-view camera board before delivery. Correct style drift before rendering. Preserve the full Ryan voice and approved caption styling.

For every new series episode, follow the [original renderer lighting and effects rules](projects/coaster/EFFECTS.md). Plan the light, reflective surfaces and atmosphere with each scene. Keep the approved cast, camera direction, captions and Ryan narration intact. Review the actual rendered shots before delivery.

For new Ricks Clips series scripts, apply [/ricks-story](.claude/skills/ricks-story/SKILL.md) before drafting. Pair each line with an intentional angle and reveal. Preserve approved scripts for camera-only edits.

Follow [the camera guide](docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

**[Let the script decide the cast and world](docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Automatic Ryan delivery and complete video workflow](docs/RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, episode-specific cast and visual style through final export.

**[Use the included Qwen3 Ryan model](docs/BUNDLED-RYAN.md)** · For new episodes with the full 1.7B weights, set `RYAN_BUNDLED=1` before setup and narration. Keep that setting in new terminals. With it unset, the original Q5_K workflow remains available.

**[Qwen3-TTS Ryan film](projects/coaster/release/Coaster-Qwen3-Ryan.mp4)** · [Clean Ryan narration](projects/coaster/audio/Qwen3-Ryan.wav) · [Rebuild instructions](docs/QWEN-RYAN.md)

Use Qwen3-TTS Ryan for every new episode, including technical explainers. Keep the same warm, energetic English delivery as the approved coaster film. Only switch narrators on explicit request.

**[Voice and character workflow](docs/VOICE-AND-CAST.md)** takes precedence for this series. Use the selected Qwen3-TTS Ryan voice, audition connected phrases, then lock the reviewed take. Choose only the characters the script needs and keep their designs consistent within the episode. Check the actual shots before release.

**[Technical and educational videos](docs/TECHNICAL.md)** · [Example 3D sheet](docs/examples/perspective/sheet.jpg)

Use `/topic-scout` for research and ranked ideas. Use `/technical-explainer` for a puzzle, experiment, evidence and visual payoff in a custom 3D world. For technical briefs, follow these skills through short-director before building scenes.

**[Start with the production guide](PRODUCTION.md)** · [Visual recipe](docs/SERIES-LOOK.md) · [32-shot Ryan sheet](projects/coaster/release/world-M5.jpg)

For this series use PRODUCTION.md and docs/QWEN-RYAN.md wherever legacy examples differ. The current baseline is projects/coaster/release/Coaster-Qwen3-Ryan.mp4. Use its saved Qwen3-Ryan.wav for exact narration. Keep earlier releases for comparison.

Project workflows live under .claude/skills. Read short-director/SKILL.md for a new brief, script-writer/SKILL.md for dialogue and timing, world-builder/SKILL.md for the setting and each shot, park-visuals/SKILL.md for staging, ryan-narration/SKILL.md for sound and short-release/SKILL.md for delivery. Run the project virtual environment from the repo root. Show the sheet and narrated proof before final rendering when review is requested.

Read docs/QWEN-RYAN.md first. Ryan is the selected narrator for this series. Use python studio.py narrate to check the voice before the final. Use python studio.py voice for the existing film. Do not layer narration on a previously voiced soundtrack.
Start with the version 7 lighting and weather section of projects/coaster/README.md. Check release/lighting-v7.jpg and release/lighting-reel.mp4 before the full motion preview. Keep the illustrated cast. For new scenes adapt the material rules, weather shot IDs, lamp positions, wet plane height and timing to the actual new set. Review reflections and avoid covering the cast with rain. The source runs these effects at render time.
For the underlying 3D sets start with projects/coaster/release/coaster-3d-v6.jpg and world-preview-v6.mp4. Read the version 6 review section in projects/coaster/README.md. Preserve the opening truss, station curve, side terrain and camera-mounted car. The v5 film is historical.

Read AGENTS.md, RULEBOOK.md and docs/NEW-DESIGNS.md. Use a new cast and 3D setting for each video.

## First look

Open projects/coaster/release/characters.png, coaster-comparison-v5.jpg and coaster-v5.mp4. The left panel in the character study is a reference crop. The right panel is drawn in code. The comparison sheet labels the film on the left. Treat the reference JPEGs as comparison material. Do not paste them into the animation or animate the sheet itself.

## Rebuild the example

1. Use Python 3.12, FFmpeg with libx264 and FFprobe on PATH. Windows users can run SETUP.bat. For Linux use a virtual environment, install requirements-coaster.txt with pip, run python -m playwright install chromium and make sure EGL and desktop OpenGL 3.3 are available. CHROMIUM may point to an existing compatible executable.
2. Run python studio.py check and python studio.py cast. Inspect projects/coaster/out/characters.png. When the user asks for a preview first, show it and wait for their requested feedback before the final render.
3. Run python studio.py preview. Inspect the full 180 × 320 proxy, its motion report and out/comparison.jpg. Look at the beginning, midpoint and end of every camera move. Inspect pupils, eyebrows, hands, contact with props, track alignment, readable captions, daylight and nighttime colors. A motion pass alone cannot confirm a visual match.
4. After approval run python studio.py render for the 720 × 1280 film. This runs the preview check again, renders all frames, mixes the bundled coaster audio, checks the final and produces a timestamped film and comparison. Use the selected Ryan preset unless the user supplies another approved voice. Never claim exact audio timing from stills.
5. Preserve completed outputs in release/ under new names if requested. Keep caches and credentials out of version control. When the user requests a push, check the remote, stage the intended changes including deliverables, review, commit and push normally. Verify the remote SHA. If access fails, report it accurately.

## Produce another episode

Run python studio.py new my-story. This creates a separate editable copy with an empty cast and a placeholder shot library. Read projects/coaster/README.md. The clone starts as the example. It does not invent or stage another story automatically. Work inside projects/my-story.

- Rewrite story.json with the title, duration and ordered shots. Each shot has start in seconds, a numeric scene ID and spoken text. Use the approved narration to set times. Do not leave the example captions behind. Keep an action and a camera move for every clause. Use small caption groups and check their spoken alignment.
- Build the new setting in technical.js and its motion in render.py. Replace every sample shot.
- Use cast.json and the project portrait function. Inspect cast and run lock-cast before verification.
- For new projects provide a fresh original or authorized timed audio bed at audio/bed.wav. Pass a separate voice with --voice only when approved. Without a bed the new copy renders with Ryan narration alone. The original sample's audio belongs to this coaster story.
- Run python studio.py preview my-story, review, then python studio.py render my-story. Test the final file with FFprobe and inspect every shot for artifacts. Report remaining discrepancies. Do not call an approximate recreation identical.

## Keep each episode consistent

Follow docs/NEW-DESIGNS.md. Use approved-poses.png from this project and keep set-signatures.json with the editable release. Use the coaster pose reference only for the original project.

## Deliver a requested GitHub update

When the owner supplies a destination repository for publishing, inspect its branch and existing changes, work from the current remote tip and keep unrelated edits intact. Include the editable project, shared drawing changes, setup, source audio, timeline, preview, final and QA report. Review the staged file list. Add intended release MP4s explicitly with git add -f on their individual paths. Exclude local caches, tokens and credentials. Run git diff --cached --check and commit. Push to the requested branch without force and compare git rev-parse HEAD against git ls-remote for that branch. Report the verified SHA or the actual failure. Use the signed-in Git client. Never ask for credentials in chat.

For an offline handoff use `python tools/package_studio.py origin/main ../studio.zip` from a clean commit with a verified upstream tracking ref. The archive contains a Windows publisher for that specific release. It will refuse an unexpected base. Check the owner and target in the generated manifest before distributing it.

## Starter prompt for another episode

> Create a new 9:16 episode about [TOPIC] using this repository. Read CLAUDE.md and the coaster setup guide first. Choose the cast from the script, including no characters when appropriate. Build a unique world. Create a new project, review its cast, lock it and verify six poses per portrait when applicable. Write an original timed script, stage its actions in 3D and build a camera path for each scene. Replace the sample's sets and captions wherever the story changes. Use only my approved narration if supplied and make a fresh audio bed for this episode. Show the character sheet and a contact sheet of every new shot first. Wait for my feedback before rendering the final. Then check the finished video, preserve the editable project and publish the requested changes to [REPOSITORY URL] using signed-in Git. Verify the remote commit and list anything that differs from the brief.

**Before modelling anything, research it (RULEBOOK 52).** Record it in `projects/<slug>/references.json`; renders are blocked without it.
