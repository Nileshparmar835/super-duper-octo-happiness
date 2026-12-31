---
name: park-visuals
description: Stage or revise 3D scenes, camera movement, illustrated actors, materials, weather, lighting, motion and captions for a studio episode.
argument-hint: "[episode slug and shot numbers]"
---

Follow [the camera guide](../../../docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Use PRODUCTION.md and the requested episode. Work from this brief.

$ARGUMENTS

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

Read world.json if present. Implement every location and shot with the corresponding scene ID. Document visual departures before approval.

- Compare characters/park-poses.png, projects/coaster/release/characters.png and lighting-v7.jpg. Create distinct silhouettes in cast.json. Change actor placement and pose in scene.js. Avoid independent horizontal and vertical scale changes.
- Build real foreground, middle and distant meshes. Add trim, hardware, tactile surfaces and scale cues. Use the cast cards for illustrated people. The reference sheet belongs in compare.html only. Check the front, side and overhead views for gaps beyond the set.
- Stage motion in scene.js with moving groups and named pivots. Implement each corresponding transform in render.py. Reuse the same geometry and timing for the reflection pass. Check contact with rails and floors throughout travel. Use a deliberate camera move that reveals information.
- Retain the lighting treatment in surfaces.py, atmosphere.py and render.py. For new locations remap the scene IDs, ground heights, lamp cones, material assignments and shelter mask. Read docs/SERIES-LOOK.md. Do not automatically put rain in every shot.
- Run `python studio.py verify SLUG` for the episode leads. Run `python studio.py sheet SLUG` and inspect all midpoints. From the project folder run `python test_surfaces.py` after full export when the same test scenes exist. For new sets update the test sample IDs first.
- Watch camera starts, ends and transitions in the proof. Compare the actual rendered picture with the brief. Fix clipping, unreadable text, wrong colors, dead time and geometry gaps. Never weaken thresholds to make a report green.
