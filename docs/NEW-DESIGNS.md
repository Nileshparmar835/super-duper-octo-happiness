# Let the script decide who appears

Follow [the camera guide](../docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

Write the script first. Identify the actions the viewer needs to see. Choose the smallest cast that serves them. No owner, rival, presenter, human, pair or fixed number of actors is required. Keep Ryan as the off-screen narrator. Give each new video its own setting and any new characters their own silhouettes. Keep those designs consistent inside the video.

## Plan and draw the cast

1. Run `python studio.py new SLUG`. It starts with an empty cast. In episode.json describe the subjects in `cast` and list the exact portrait role names in `lead_roles`. Use a unique name per distinct drawing. A solo mystery might use `["appraiser"]`. A rescue might use `["pilot","mechanic","dog"]`. For a turbine cutaway, a moving 3D robot or a landscape, use `[]` and build the subject directly in technical.js. No portrait actors are required when the list is omitted.
2. Run `python tools/plan_episode.py SLUG --write --replace` after checking the placeholder outputs. It creates editable human starting designs for listed roles and retains edits to continuing roles. When you remove a role its configuration leaves cast.json on recompilation. Back up designs before replacing them. Keep cast.json as a JSON object keyed by role.
3. Give each character details that serve its action. For a nonhuman or other custom portrait, replace that role's options in cast.json with a unique design, for example `{"design":"redFox"}`. In SLUG_cast.js add a function `function redFox(g, pose, options) { /* draw the fox */ }` and register it with `const drawings = {redFox}`. Draw on the provided canvas with feet at (0,0), extending upward to about y = -720 and within x = ±190. Adapt the eyes and movement to pose.expr, pose.blink and pose.headTilt. The studio rejects missing drawing functions. For full 3D subjects animate actual meshes in technical.js and review the world sheet.
4. Run `python studio.py cast SLUG`. Review six poses per portrait in out/poses.png. Run `python studio.py lock-cast SLUG` after review, then `python studio.py verify SLUG`. When the cast is empty, check the subjects in the world preview instead. For very large crowds, give individual portraits to speaking roles and build background extras as scene geometry.

## Build the world

1. In episode.json write the environment, distinctive architecture, materials, time of day, weather, background activity, camera route and a recognizable landmark. Each shot needs foreground detail, the main action, and readable distance. Keep the spatial layout coherent across cuts. A lighting change alone is insufficient.
2. Build the story in technical.js for both fiction and explainers. Use the [scene API](TECHNICAL.md) and [example module](examples/perspective/technical.js) for interface details. Author the geometry from scratch. Set scene.background to a CanvasTexture, place physical meshes, use actor('appraiser',...) only for a declared appraiser portrait and return a camera path for each scene. Include static scenery, even when the action moves. Implement motion and effects for the new set. No fallback park or sample gallery.
3. Run `python studio.py sheet SLUG`. Compare the actual shots with earlier episodes. The studio checks the source and compares static mesh geometry and placement without camera or color. Similar layouts with changed geometry still need human judgment. Review the sheet and voiced proof before the final render.
4. Keep cast.json, SLUG_cast.js, approved-poses.png when applicable, technical.js and set-signatures.json with each project in Git. The duplicate checks compare projects available in this checkout. Keep past project folders when cloning for production. Retain the voice, motion and delivery checks from CLAUDE.md.

For an auction story, a sharp-haired appraiser with a folding loupe and a velvet-clad auctioneer might meet in a sunken auction hall with brass balconies and a rotating display. For a turbine story, use a wind technician with a safety visor on a suspended maintenance platform above a coastal wind farm. Design around the current script instead of copying either example.

## Preserve the coaster portrait style

Use the two original drawings in `characters/park-poses.png` to check head shape, white facial shading, brows, eye spacing, contour weight and limb proportions. The default human renderer is `parkLead` from `characters/park_leads.js`. Keep a separate identity for each speaking part. A recolor alone fails the silhouette check. Write original outfits and expressions around the story. A machine, animal, crowd or technical subject can still be 3D geometry.

For example, a seaside arcade visitor could wear this hoodie. Choose a new silhouette for the next story.

```json
{
  "Max": {
    "outfit": "hoodie",
    "top": "#edac2d",
    "trim": "#c94c29",
    "hairStyle": "cap",
    "hatCol": "#cf2730"
  }
}
```

Supported outfit choices are hoodie, suit and overalls. Hair and hat shapes are cap, tuft, sweep, bun, beanie and brim. Add round glasses with `"glasses":"round"`. Use six-digit hex colors. The three values in optional fabric, cap or denim palettes run from the left shadow through the highlight to the right shadow. Preview all six poses before locking the cast.

For a pre-existing episode with a generic human portrait function, generate a new temporary project and port the new human branch of its cast JS into the episode. Preserve the episode's own custom drawings. Rebuild the pose sheet. The studio checks the portrait entry point, compares the locked drawings and checks exported expression frames and aspect ratios. The director still needs to inspect likeness and composition.

## Direct motion in the 3D world

Design the foreground for parallax, leave a readable path for the subject and put recognizable location-specific details at a second and third depth. Animate one background element where it serves the story. Keep the ground at the reflection height and choose one visible light direction. Review the ground contact, sky, material scale and silhouette during camera moves.

In technical.js, use the supplied actor function. This example runs three world units towards camera during the middle of the shot. The travel interval uses normalized shot progress. The renderer alternates arms and stride, adds vertical motion and translates the floor shadows. Give the actor a clear path and choose its orientation to suit the action.

```js
actor('Max', 0, 0, -3, 'shock', {
  travel: {gait: 'run', delta: [0, 0, 3], start: 0.10, end: 0.90}
}, 1)
```

Use walk for slower steps. For static gestures set L and R to hip, point, hold, up or wave. Time the start and end to the recorded line. For long moves, use the camera eye and target tracks to follow the subject. Use camera_move exact for optical demonstrations or precisely authored tracks.

The location time and weather inform the initial settings. Use effects on a location or shot to override the defaults. Check daylight, shadow direction and fog against the actual sky texture. Keep rain off in sheltered locations. Set reflection to zero for dry boards or dusty surfaces. Follow the [lighting guide](../projects/coaster/EFFECTS.md).

## Review before release

1. Run cast and inspect out/style-comparison.jpg. The coaster reference is above the new cast. Lock only after checking every row.
2. Run sheet. Inspect out/world.jpg for props and framing. Inspect out/camera-board.jpg for the first, middle and last views of every shot. Check that the camera stays clear of walls, that eyes and payoff details are readable, and that the transitions preserve the direction of movement.
3. Run the narrated proof and the motion checks. Inspect the caption band, foot contact and sound timing at phone size. Correct any mismatch before final export. Keep Ryan and the current caption style.
