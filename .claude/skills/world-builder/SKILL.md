---
name: world-builder
description: Define topic-specific locations, era, weather, lighting, 3D layers, materials, camera, motion and sound for every shot of a new or revised episode.
argument-hint: "[project slug and optional visual brief]"
---

Follow [the camera guide](../../../docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Read docs/SERIES-LOOK.md, docs/08_SET_QUALITY_STUDY.md and docs/examples/episode.json. Work from the brief and the episode's actual narration.

$ARGUMENTS

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

1. Read projects/SLUG/episode.json, sources.md and the creative brief. If there is only a topic, use script-writer steps 1–5 first. Keep approved dialogue. Map each spoken event to a visible cause, actor, object and place. Decide where an establishing view, close-up, cutaway or change of scale makes the explanation clearer.
2. Define style and cast once. Preserve the approved illustrated faces, line work, palette relationships and caption style. Choose clothing, machinery, buildings, signs and props appropriate to the period. Mark any deliberate schematic simplification. Establish a consistent scale, travel direction and landmarks.
3. Declare reusable locations keyed by stable IDs. For each, write place, era, time, weather, light direction and color, palette, materials, foreground, midground, background, atmosphere and ambience. Describe what moves in each layer. Give bright or reflective surfaces a physical source. Use rain, bloom, fog and reflections only where motivated. Remove unneeded rails, rides, fairground crowds and wet pavement. A dry workshop may use task lighting and tool sounds. A biology cutaway needs a scale reference and clear silhouettes. A city scene needs depth, street activity and an era-specific skyline.
4. For every shot set location, action, camera, blocking, motion, sound and exit. Specify camera start, subject, path and end. Name moving parts, pivots, contact points, actor eyelines, background movement and the spoken cue that triggers the action. Match state, lighting and travel across cuts. Leave the caption area clear. For a time jump, stage a readable visual transition.
5. Run `python tools/plan_episode.py SLUG --write`. On a fresh studio.py new template review the placeholder story then append `--replace`. For existing episodes inspect differences first and preserve manual edits in episode.json. Run `python tools/plan_episode.py SLUG` again. Resolve errors at the source. Show a compact shot table and list the locations, lighting decisions and continuity risks.
6. world.json is a production specification. To create pictures, follow park-visuals and implement each scene ID in scene.js and render.py. Replace inherited camera tables, transforms, wet scene IDs, fog masks, prop and sound cues. Inspect the rendered sheet against world.json one shot at a time. A successful plan check alone cannot prove the scene was built or the facts are correct.
