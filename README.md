# Ricks Clips Style Kit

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

**Archived M5 recording and optional external voice** · [Supertonic instructions](M5.md)


**Version 7 lighting study** · [Six cameras](projects/coaster/release/lighting-v7.jpg) · [Detail reel](projects/coaster/release/lighting-reel.mp4) · [Full motion preview](projects/coaster/release/wet-park-v7.mp4) · [Material maps](projects/coaster/maps)

**Previous 3D preview** — [32 shot comparisons](projects/coaster/release/coaster-3d-v6.jpg) · [Motion preview](projects/coaster/release/world-preview-v6.mp4). The v7 source builds on these sets. The full v5 film below predates the latest 3D revisions.
## Start here for the coaster film and future Claude projects

Open [the Claude workflow](CLAUDE.md) and [setup guide](projects/coaster/README.md). The [redrawn leads](projects/coaster/release/characters.png), [32-shot comparison](projects/coaster/release/coaster-comparison-v5.jpg) and [finished film](projects/coaster/release/coaster-v5.mp4) are included. On Windows run SETUP.bat, then COASTER.bat preview. After review use COASTER.bat render.

For a new episode, ask Claude to read CLAUDE.md, create a separate project with python studio.py new my-story, choose roles from the script and stage the new script in 3D. Ask it to show the character and shot comparisons first.

## Original style kit


Everything needed to make YouTube Shorts in the Ricks Clips (@RicksClips3000) style with an AI agent: 2D bean-head characters
acting inside a detailed, inked 3D world, one continuous camera flight, narrated, captioned and rendered on a home PC.

It's built from a measured, frame-by-frame study of 19 Ricks Clips videos (~33,000 frames) and every lesson learned making
videos with it. Copy the *style*; write your own stories, scripts, characters and shots.

## Read first
| Doc | What |
|---|---|
| **[RULEBOOK.md](RULEBOOK.md)** | **The mandatory rules + pre-delivery checklist.** |
| [AGENTS.md](AGENTS.md) | Instructions for agent sessions working in this repo |
| [docs/01_STYLE_BIBLE.md](docs/01_STYLE_BIBLE.md) | Locked character style, motion rules, camera, sets, glow, captions, audio |
| [docs/02_SCRIPT_WRITING.md](docs/02_SCRIPT_WRITING.md) | The Ricks script formula |
| [docs/03_HOOK_WRITING.md](docs/03_HOOK_WRITING.md) | Triple hook: context, lean, contrarian snapback |
| [docs/04_PIPELINE.md](docs/04_PIPELINE.md) | Script → voice → timing → captions → cast → world → stills → mix → PC render |
| [docs/05_LESSONS_AND_FEEDBACK.md](docs/05_LESSONS_AND_FEEDBACK.md) | Mistakes already made once, so they never happen twice |
| [docs/07_RICKS_DEEP_STUDY.md](docs/07_RICKS_DEEP_STUDY.md) | **Measured frame-by-frame study of 19 Ricks videos**: motion layers, camera, transitions, hooks, scripts, sound, targets |
| [docs/08_SET_QUALITY_STUDY.md](docs/08_SET_QUALITY_STUDY.md) | The set-quality bar: why detailed sets read as expensive |

QA: `python3 tools/study/qa_motion.py preview.mp4` checks a render against Ricks's measured motion targets. Study tools and raw data: `tools/study/`, `reference/ricks-study/data/`.

## Layout
```
characters/   rick.js (LOCKED renderer), rick_ext.js (extra outfits/hats/props), sheets/ (roster + reference sheets)
engine/web/   three.js world, ink/DOF/grade passes, motion helpers, toonbase; main_template.js
tools/        tighten_voice.py, timing.py, captions.py, build_toon.py, new_project.py,
              render.mjs (cloud stills), render_pc.mjs + RENDER.bat (PC GPU render), sheet.py, fonts/
tools/study/  the measurement tools (motion, audio, transcripts) + the qa_motion gate
reference/    Ricks style study sheets and data, set reference set references, look-match reports, triple-hook transcript
kit/          the original cartoon-short-kit this grew out of
```

## Quick start
```bash
python3 tools/new_project.py my-video        # scaffold
# write projects/my-video/script.txt and place the approved voice file at voice.mp3
python3 tools/tighten_voice.py voice.mp3 voice_tight.wav            # silence-only trimming
python3 tools/timing.py voice_tight.wav projects/my-video/script.txt --out projects/my-video/work
python3 tools/captions.py projects/my-video/work/words.json projects/my-video/captions.ass
python3 tools/build_toon.py projects/my-video
```
Then the world, story, stills check, mix and the PC render: see docs/04_PIPELINE.md.


The study files in `reference/` are editable. For an owner-requested remake, use the supplied material to match the original shots and cast. Keep third-party attribution intact.
Built on the included cartoon-short-kit. Third-party notices: see THIRD_PARTY_NOTICES.md.

## How a video is made
1. **Script**: pick the story and write it (docs/02, docs/03).
2. **Voice**: use the approved supplied voice file, then ffmpeg tightens pauses (`tools/tighten_voice.py`) without clipping words.
3. **Word timing**: Whisper (`tools/timing.py`) records when every word is said; everything is timed to it.
4. **Characters**: drawn with code on an HTML canvas (circles, lines, colours), not an AI image generator. Every pose is a flat cutout card.
5. **Frame plan**: three.js plans the camera path and where each character stands.
6. **3D world**: Python builds every set in Blender from simple shapes with cartoon light and an ink outline (`blender/`).
7. **Render**: EEVEE on your GPU, frame by frame, with the character cards placed in the 3D world.
8. **Sound**: real sound effects from free-licence sound libraries on the exact frames where things happen.
9. **Captions**: `tools/captions.py` turns the word times into 1-2 word captions.
10. **Finish**: ffmpeg joins the frames, adds a soft glow, burns in captions and mixes the sound.
11. **One click**: the heavy steps run on your PC from a .bat file, not in the cloud

## Roller coaster preview

Use Python 3.9+ with Playwright and its Chromium browser installed. Set CHROMIUM to use a different Chromium executable. From the repository root run

```sh
python -m pip install playwright
python -m playwright install chromium
python tools/build_toon.py projects/coaster
python tools/preview_sheet.py coaster out/coaster-preview.png
```

The ten stills use the project cast, Three.js scenery and the bundled caption font. Sheet indices are zero-based in reading order from reference/ricks-study/coaster_sheet.jpg. Only the right-hand comparisons use the reference image. Edit projects/coaster/scene.js for the sets and cameras. Rebuild toon.js after changing coaster_cast.js. This test covers stills only. For motion and audio review, use the complete render below.

For the complete 32-shot animated version see [the film render instructions](projects/coaster/README.md).

## Repeat the character check

Run `COASTER.bat verify` after setup. Compare [the 12 expressions and poses](characters/park-poses.png) with the rendered film. The check measures visual consistency with this repository's v5 artwork. Use the original reference alongside the test for judging likeness.

## Publish a downloaded release

In the prepared ZIP, extract the whole folder. Install Git for Windows and Python 3.12 with the Python launcher. Run PUBLISH_TO_GITHUB.bat from the extracted folder and sign in using Git's normal prompt. Check the destination printed in the console. The script publishes the packaged files only, so run it before editing the extracted source. It verifies the remote commit and stops if the branch has changed. A regular GitHub checkout uses normal Git commands instead.
