# This Shape Saved Roller Coasters
See [the current Ryan instructions](../../docs/QWEN-RYAN.md) for the default narrated build. Earlier silent and music-only examples document the visual development process.

The working example contains 32 scene setups, 1,890 frames, a 63-second caption track, an original instrumental score and an effects reel. The camera movement and caption timing are reconstructed from the storyboard. The original MP4 and narration were unavailable.

## Windows

Install Python 3.12 and FFmpeg with FFprobe on PATH. From the repository root in PowerShell run

```powershell
.\SETUP.bat
.\COASTER.bat preview
.\COASTER.bat render
```

SETUP creates a local virtual environment, installs the pinned packages and Chromium, checks graphics support and draws the leads. Preview outputs go to projects/coaster/out. Review characters.png, comparison.jpg, movie180.mp4 and movie180.txt. The render command produces timestamped files there. The checked-in example is in release. Keep only one run active per project. If interrupted, check for active processes before removing a stale out/studio.lock directory.

## Linux

Install Python 3.12 with venv, FFmpeg, Mesa EGL and desktop OpenGL 3.3 or newer. Run from the repository root.

```bash
python3.12 -m venv .venv-coaster
source .venv-coaster/bin/activate
python -m pip install -r requirements-coaster.txt
python -m playwright install --with-deps chromium
python studio.py check
python studio.py cast
python studio.py preview
python studio.py render
```

## Adapt the project

```powershell
.\COASTER.bat new next-ride
.\COASTER.bat cast next-ride
.\COASTER.bat preview next-ride
.\COASTER.bat render next-ride --voice "D:\Audio\approved.wav"
```

Before previewing, replace the placeholder story and adapt the sets in the new folder. Ryan is the default. Use --no-voice to omit it. Its length must match the visual timeline within 40 milliseconds. A fresh project can use a pre-mixed audio/bed.wav. Keep it as long as the project. When a voice is supplied, the mixer ducks the bed during speech. If the new project has no bed or voice, its export is silent.

## How it works

| File | Responsibility |
| --- | --- |
| characters/park_leads.js | Shared owner and rival. The cap, bib, stitches and bent arms are drawn separately from the face. |
| coaster_cast.js | Role selection, costume choices and additional characters |
| story.json and timeline.py | Editable text, scene order, timing and validation. Shot numbers in the review sheet start at 1. Scene IDs start at 0. |
| scene.js | Three.js sets, props, cameras, world geometry and action pivots |
| export.py and export.html | Local Chromium export to compressed scene files. Run export.py 2 4 to regenerate selected scene IDs from this directory. |
| refresh_cast.py | Updates cached portrait textures after a drawing-only edit, once toon.js has been rebuilt |
| render.py | OpenGL materials, shadows, fog, camera orbit, card poses and animated props |
| movie.py | Caption grouping, 30 fps output and eight-frame transitions |
| mix.py | Coaster-specific timing of score.flac and effects.flac. Both are original generated audio for this project. |
| cast.html and compare.html | Reference comparisons. The JPEGs used here never become film frames. |

The root studio.py commands rebuild from source. For troubleshooting, run python tools/build_toon.py projects/coaster from the root, then run the following from projects/coaster using the active Python environment.

```powershell
python export.py
$env:WIDTH=180
python movie.py
python ../../tools/study/qa_motion.py out/movie180.mp4
python ../../tools/preview_sheet.py coaster out/comparison.jpg --compare
```

After the check passes and the preview is approved, run

```powershell
$env:WIDTH=720
python movie.py
python mix.py audio/score.flac audio/effects.flac
ffmpeg -n -i out/movie720.mp4 -i out/mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest out/finished.mp4
python ../../tools/study/qa_motion.py out/finished.mp4
```

## Scene map

| IDs | Purpose |
| --- | --- |
| 0–4 | Opening, scaffold, owner, cost and rival |
| 5–7 | Night station and crushed test dummy |
| 8–13 | Hammer, reshaping and sabotage |
| 14–17 | Opening day and boarding |
| 18–20 | First hill and aerial reveals |
| 21–22 | Hairpin road analogy |
| 23–25 | Circular loop demonstration |
| 26–31 | Climb, inversion, descent and payoff |

## Character review in v5

Run `COASTER.bat verify` on Windows or `python studio.py verify` on Linux. For a sequel append its project name. This rebuilds the JavaScript and renders twelve drawings from poses.html into out/poses.png. The checker measures the mean absolute RGB difference per pose against characters/park-poses.png, excluding captions. Differences above 1.25 levels on the 0–255 scale flag that pose. Check for browser rasterization differences before assuming a design change. This test checks consistency with the stored design. It cannot assess likeness to the original artist's files.

To reproduce the review, inspect shot 03 for the cap brim, eye spacing, teeth, waistband and legs. Compare shot 05 for the narrower jacket, hairline, eyes and arm. Next inspect the opening smirk, worried expression, inversion and final head tilt in motion. The film uses flat illustrated characters placed in 3D scenes. It does not contain fully modeled 3D character meshes.

## 3D set review, version 6

The editable source now renders the v6 preview. See release/coaster-3d-v6.jpg for shot pairs and release/world-preview-v6.mp4 for the 360 × 640 motion preview. The v5 MP4 remains the previous full-resolution render. The v6 preview awaits visual feedback. The characters remain illustrated cards in 3D space.

From the repository root, use the activated environment to regenerate the full review sheet before rendering.

```sh
python tools/build_toon.py projects/coaster
cd projects/coaster
python export.py
python preview_world.py
```

Check out/world.jpg and compare the left image of each pair with the reference at right. Use WIDTH=540 for higher resolution source frames. For a motion preview in this directory, use the following commands with WIDTH=360 set in the environment. In PowerShell use `$env:WIDTH=360`.

```sh
python movie.py
python mix.py audio/score.flac audio/effects.flac
ffmpeg -n -i out/movie360.mp4 -i out/mix.wav -c:v copy -c:a aac -b:a 160k -t 63 -movflags +faststart out/world-preview-v6.mp4
python ../../tools/study/qa_motion.py out/world-preview-v6.mp4
```

Review the elevated truss and horizon in shot 01, loading platform and cart path in 06–08, then the camera-mounted cart rim and valley in 19–21. Use the existing render command after review. The original frames are comparison material only.

## Version 7 lighting and weather

This review retains the illustrated cast, the daytime fairground and the story timing. Rain and reflections are an artistic variation for the night sequence. Start with release/lighting-v7.jpg and the silent release/lighting-reel.mp4. For the full timeline use release/wet-park-v7.mp4. This is a motion proof at 270 × 480. The previous full-resolution film uses the earlier look.

| Feature | Implementation and controls |
| --- | --- |
| Geometry | surfaces.dress selects medium-sized box instances for rounded edge rings and smooth corner normals. It adds fixture housings, footings and platform hardware before the shadow pass. |
| Materials | surfaces.maps uses a fixed seed. Five 256-square tile sets supply base tint, roughness, tangent normals and metallic fraction. The renderer combines them with the underlying paint and wood textures. atmosphere.py chooses layers using color, orientation, height and scene ID. Review those rules for new assets. Glossy glass uses a sky approximation. |
| Reflections | render.py repeats the draw list for a mirrored camera, clipping objects below the active plane. Platform height is 0.50 in scenes 5–7 and ground height is −0.01 in 8–13. A world-space wetness field, viewing angle and ripples modulate the result. Only one horizontal plane is reflected in each shot. |
| Emission | The floating-point color buffer holds overbright lamps, LEDs, headlights and sign ink. Two blur radii add halos before highlight compression. |
| Atmosphere | Night rays take ten density samples toward the visible surface. Sun shadow visibility, height, moving noise and warm lamp cones shape the scattering. Daylight keeps distance haze. |
| Finish | The color transform uses per-channel balance, contrast and a soft highlight curve. Rain streaks use three speeds in screen space. Splash rings are projected from the floor into the animated camera. The station uses a central shelter mask. |

### Rebuild from source

Run setup at the repository root. Activate the environment. Rebuild the toon bundle and export the scenes as described above before rendering from projects/coaster. The material images in maps are exports for inspection and reuse. Edit the procedural source in surfaces.py to change what the shader renders. Run python export_maps.py to refresh all 20 PNGs. The setup needs desktop OpenGL 3.3 with floating point framebuffer support.

For the detail study use Python 3.12, FFmpeg and Chromium. In PowerShell, run these commands from projects/coaster after scene export.

```powershell
$env:WIDTH=540
python render.py 5 13 22 0 8 19
python ../../tools/preview_sheet.py coaster out/lighting-v7.jpg --lighting
python lighting_reel.py
python preview_world.py
$env:WIDTH=270
python movie.py
python mix.py audio/score.flac audio/effects.flac
ffmpeg -n -i out/movie270.mp4 -i out/mix.wav -c:v copy -c:a aac -b:a 160k -t 63 -movflags +faststart out/wet-park-v7.mp4
python ../../tools/study/qa_motion.py out/wet-park-v7.mp4
```

On Linux replace each PowerShell width assignment with export WIDTH=540 or export WIDTH=270. Return to the root and use the normal studio render command for a full render after visual review. The wider shots are deliberately dry in daylight. The lighting reel omits captions and audio for inspection.

After export, run `python test_surfaces.py` inside projects/coaster to verify the bevel geometry, compare each exported map against the GPU texture and check motion and repeatability at four cameras. For a new project, generate its maps with export_maps.py first and adapt the test camera list to the new timeline. Keep the cached scene data in out local. The gloss response is stylized for this series. Lens flares, glass refraction and fluid simulation are outside this preset.
