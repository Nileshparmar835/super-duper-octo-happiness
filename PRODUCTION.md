# Rebuild the Ryan short or make a new episode

For new human roles, use the original coaster lead painter with episode-specific designs. Follow the [portrait and 3D world review](docs/NEW-DESIGNS.md#preserve-the-coaster-portrait-style). Inspect the reference comparison, world sheet and three-view camera board before delivery. Correct style drift before rendering. Preserve the full Ryan voice and approved caption styling.

For every new series episode, follow the [original renderer lighting and effects rules](projects/coaster/EFFECTS.md). Plan the light, reflective surfaces and atmosphere with each scene. Keep the approved cast, camera direction, captions and Ryan narration intact. Review the actual rendered shots before delivery.

**[Let the script decide the cast and world](docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Automatic Ryan delivery and complete video workflow](docs/RYAN-DIRECTION.md)** · Use this for new series episodes. Leave tone unset for automatic expression, review the directions against the script and keep the approved Ryan voice, episode-specific cast and visual style through final export.

**[Voice and character workflow](docs/VOICE-AND-CAST.md)** takes precedence for this series. Use the selected Qwen3-TTS Ryan voice, audition connected phrases, then lock the reviewed take. Choose only the characters the script needs and keep their designs consistent within the episode. Check the actual shots before release.

**[Technical and educational videos](docs/TECHNICAL.md)** · [Example 3D sheet](docs/examples/perspective/sheet.jpg)

Use `/topic-scout` for research and ranked ideas. Use `/technical-explainer` for a puzzle, experiment, evidence and visual payoff in a custom 3D world. For technical briefs, follow these skills through short-director before building scenes.

The reference build is [This Shape Saved Roller Coasters](projects/coaster/release/Coaster-Qwen3-Ryan.mp4). Watch it alongside the [32-shot comparison](projects/coaster/release/world-M5.jpg), [cast](projects/coaster/release/characters.png) and [lighting study](projects/coaster/release/lighting-v7.jpg). The editable version uses illustrated actors on 3D sets. The original channel footage was unavailable. Use the included film as the production baseline.

## Install once

If using the two ZIP files, extract both into the same short parent folder such as C:\Studio. Merge their new-new folders. Open the folder containing studio.py, .claude and vendor in Claude Code. A Git clone already has both parts.

On Windows install 64-bit Python 3.12 with the py launcher, FFmpeg with ffprobe and libx264 on PATH, and Git for Windows for publishing. Use a current graphics driver with OpenGL 3.3. Open PowerShell here.

```powershell
.\SETUP.bat
.\COASTER.bat verify
```

Setup installs dependencies and Chromium, prepares the Ryan runtime and 1.57 GB voice model with checksum verification and checks graphics, speech and timeline. Internet is needed for package installation. Keep several GB free for the model cache, scenes and renders. On Linux install the same dependencies plus EGL, Chromium system libraries and Mesa or GPU drivers. Run `bash setup.sh`, then `source .venv-coaster/bin/activate`. Replace .\COASTER.bat with python studio.py. For a preinstalled Chromium set CHROMIUM to its executable path. Always use the virtual environment for direct Python commands.

## Reproduce the example

Use the existing MP4 for the exact encoded picture. The first command below remixes the clean score, effects and recorded Ryan take, copying the picture. The next three commands are the editable 3D path. Run each separately and review the sheet and proof before rendering.

```powershell
.\COASTER.bat voice coaster --voice projects/coaster/audio/Qwen3-Ryan.wav
.\COASTER.bat sheet coaster
.\COASTER.bat proof coaster --voice projects/coaster/audio/Qwen3-Ryan.wav
.\COASTER.bat render coaster --voice projects/coaster/audio/Qwen3-Ryan.wav
```

Look in projects/coaster/out. Review poses.png, characters.png and world.jpg. The proof produces a timestamped 180 × 320 narrated MP4. The final produces a timestamped 720 × 1280 MP4. Files named movie180 and movie720 are silent intermediates. Keep the approved WAV separate from generated out files. Rerendering on different hardware may change pixels. Regenerating speech can change phrasing.

## Give Claude Code this prompt

> /short-director Make a 55-second English short about [TOPIC]. Read CLAUDE.md and PRODUCTION.md. Use a fresh project slug. Match the included Ryan film's cast, proportions, 3D detailing, caption treatment and pacing. Write an original verified story. Build the sets and animate each action. Use the lighting and weather appropriate to each scene. Generate Ryan speech and prepare a clean sound bed. Show the character sheet, comparison sheet and narrated motion proof first. Wait for my corrections before the final render.

After approval use `/short-release SLUG`. Add a GitHub destination only if publication is wanted. For revisions use `/park-visuals SLUG shots 3–6` or `/ryan-narration SLUG`. If slash commands are unavailable, instruct the agent to read the corresponding .claude/skills/NAME/SKILL.md and follow it directly.

## Script and environment from a topic

In Claude Code run `/short-director Why do elevators have safety catches? 55 seconds. Show the script, locations and sheet before rendering.` This uses both skills below. For writing only, start with `/script-writer How a mechanical clock keeps time, 50 seconds`. For a setting revision try `/world-builder next-ride Move the demonstration to a dry indoor workshop at dusk. Preserve the narration.`

The agent authors projects/SLUG/episode.json following [this eight-second fictional example](docs/examples/episode.json). Keep sources.md for facts. Each shot names a location and defines action, camera, blocking, motion, sound and exit. Store recurring place details once. Choose the world to match the topic. Keep the visual language while changing the actors and setting.

Run these commands from the repository root with the studio environment active. The first replaces the reviewed template files. Preserve wanted edits before using it.

```bash
python tools/plan_episode.py SLUG --write --replace
python tools/plan_episode.py SLUG
```

This creates script.txt, story.json, narration.json and world.json. Doctor checks that they match episode.json. Change the plan and rebuild after revisions. The agent still needs to implement and inspect the scenes in 3D. The planner does not synthesize a 3D environment by itself. The manual steps below cover projects without episode.json. For planned projects keep the generated inputs in sync.

## Build another story

1. Create the folder once with `.\COASTER.bat new next-ride`. Replace the sample text, scenery, camera paths and props. The command copies a starting template. Claude or the artist must author the new episode. Preserve projects/coaster.
2. Save a shot plan with columns for start, spoken words, subject, action, camera, lighting, caption, sound cue and exit. Aim for one clear action per shot. See [the visual guide](docs/SERIES-LOOK.md).
3. Edit story.json. Each shot starts in seconds, beginning at zero. The next start or total duration ends it. Use at least ten frames per shot. Use distinct implemented scene IDs 0–31. For more, extend the validator, export list, camera table and scene logic together. Optional captions must join with spaces to exactly match text. caption_seconds controls how quickly the groups advance. The last group holds to the cut.
4. Write narration.json as rows like `[[0,"Why did he bend the loop?"],[2.6,"Look at the bottom."]]`. Combine neighboring shots into complete thoughts. Match all spoken words to the storyboard. Use [docs/QWEN-RYAN.md](docs/QWEN-RYAN.md) for retakes. The command narrate writes out/Qwen3-Ryan.wav. Review out/voice-review.html and use lock-voice to save both the accepted take and its receipt.
5. Add a new original or licensed stereo audio/bed.wav timed to the full episode. Keep separate stems and source credits. Mark cues at lift, impact, reveal and resolution. Leave space before the reveal. Listen for speech over the loudest hit. With no bed a new episode is voice only. The coaster example uses its own FLAC stems and mix.py.
6. Run the following in order, pausing at each review. Re-run narration and copy the new take if the words or timing change.

```powershell
.\COASTER.bat doctor next-ride
.\COASTER.bat verify next-ride
.\COASTER.bat narrate next-ride
.\COASTER.bat lock-voice next-ride
.\COASTER.bat sheet next-ride
.\COASTER.bat proof next-ride
.\COASTER.bat render next-ride
$film = Get-ChildItem projects/next-ride/out/next-ride-*.mp4 | Sort-Object LastWriteTime -Descending | Select-Object -First 1
.\.venv-coaster\Scripts\python.exe tools/check_release.py next-ride $film.FullName
```

Check the new file after a successful render. Watch it with sound and again muted. Inspect first and last frames, contacts, caption spelling, changes of direction and the final syllable. The checker decodes the streams, compares length and frame count, checks format and reports loudness and peak. Target −16 LUFS stereo or −19 mono. Preserve the validated film, sheet, shot plan, audio, credits and settings under the project before committing. Keep cache folders private.

## Publishing and recovery

For the packaged snapshot, double-click PUBLISH_TO_GITHUB.bat from an unmodified extraction. Sign in through Git for Windows with write access to Nileshparmar835/super-duper-octo-happiness. The launcher verifies all files and uses main for an empty repository or the existing default branch. It preserves an initial README.md and .gitignore under .previous if they differ. Other conflicting files stop publication. It pushes without force and verifies the remote commit. Wait for Verified or Already published. It only publishes the packaged version. If main has changed, fetch and review newer changes in a clone before integrating. Never force-push or put tokens in files or chat.

For later episodes use a normal clone. Inspect git status including ignored deliverables, stage the intended episode, source and licenses, review git diff --cached, commit, push to the authorized branch and compare git rev-parse HEAD with git ls-remote origin refs/heads/main for main. Keep each GitHub file under 100 MiB. Split larger assets with checksums or configure LFS before committing. To create another publisher ZIP from a clean tree run `python tools/package_studio.py origin/main ../studio.zip` after fetching and checking that origin/main is the intended base.

If setup fails, run doctor and resolve the first failure. Check FFmpeg, graphics drivers and the model folder. Keep TLS verification on. Run only one studio command per project. Remove out/studio.lock only after confirming a terminated process. On low-memory systems close other heavy programs and check the sheet before motion. A changed cast needs deliberate visual review before updating any pose baseline.
