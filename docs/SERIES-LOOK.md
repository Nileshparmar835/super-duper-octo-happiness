# The coaster visual recipe

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Use projects/coaster as the working example. Review release/world-M5.jpg from left to right. Each pair shows the studio film and a study frame. Compare the silhouette first, then depth, lighting, motion and captions. Keep the study images out of final frames.

## Stage the action

- Start close on the subject against a distinctive landmark. Keep face proportions, line weight and uniform scaling. Compare against this episode’s approved-poses.png.
- In scene.js put a near rail or tool in front, the actor or moving car in the middle, and a full horizon behind. Continue the scaffolding beyond the frame. Keep the crane, crowd clusters, booths and fairground lights readable at phone size. Use fewer high-contrast details behind faces. Check the world from both travel directions.
- For a different subject replace each old landmark with something that establishes scale and explains the action. Use different depths for foreground occlusion, action and skyline. Give supports thickness, bevels, bracing and visible anchors. Keep elevated objects connected to their bases.
- Name and group moving pieces in scene.js. Match their pivot in render.py. A wheel turns at its axle. A car follows the rail tangent. A hook swings at the cable attachment. For the station see scenes 5–6 and the test transform. For the loop see ride in 18–20, 26–27 and 29–30. Review entrance and exit poses in addition to the midpoint.

## Camera and rhythm

The baseline runs 32 cuts over 63 seconds at 30 fps. Use a wide view to teach geography, a close view for the choice or mistake, then follow the action. Open on a consequence and return to its cause in the payoff. Let the narration cross a cut when the same thought continues.

Set initial camera and target in scene.js. In render.py the distance table scales travel by scene. Scene 0 starts with 6.7, the scene 3 close shot uses 1.88 and scene 23 uses 28. The pan changes sign by scene and scales by 0.58 for intimate shots or 1.88 for wide shots. Adjust these groups whenever changing a scene's purpose. Keep the nose attached to the moving camera for the front-seat view. Avoid a pan that hides the important action. movie.py blends eight frames between views before compositing the captions.

## Materials, light and weather

| Layer | Implementation | Check on the proof |
|---|---|---|
| Geometry | scene.js and surfaces.py build meshes, rail hardware and edge detail | Light catches corners without flickering. Wheels and hands touch their props. |
| Surface maps | surfaces.py uses seed 835 and packs base color with roughness, normals with metalness. export_maps.py produces inspection images in maps. | Concrete is rough, wet paving has uneven highlights, corrosion breaks up steel and glass stays smooth. Edit the generating code to change the render. |
| Reflections | render.py repeats the scene using a mirrored camera and clipped water plane in the night sequence. The floor is at 0.5 for 5–7 and −0.01 elsewhere. | Change the height for a new floor. A lamp meets its reflection at the correct line. Reflections move with the view. |
| Glow | render.py and atmosphere.py keep bright lamps and signs in HDR before bloom and grading. | Keep sign centers distinct. Limit halos near faces and preserve the blue night sky. |
| Depth | Directional shadows, distance haze and a ten-step atmospheric pass separate structures and reveal shafts near lights. | Move lamp cones with lamps. Check that distant silhouettes fade while the face stays clear. |
| Weather | Use the night treatment in scenes 5–13. Match the rain, shelter mask, splash rings and puddles to the new geometry. | Rain travels continuously without passing through roofs. Check that day shots stay clear. |

## Captions and audio

Use tools/fonts/LilitaOne.ttf in white with a dark stroke. movie.py targets 8.3% of width, fits within 89% and centers near 69.7% of height. Group the words into short spoken beats. Use explicit captions and caption_seconds when automatic groups split a name or land late. Verify against the approved take by watching the proof. This is timed grouping without automatic phoneme alignment.

Use the same Ryan voice throughout. Keep the setup conversational, pause briefly before the reveal, and let the final word land before the cut. Inspect projects/coaster/narration.json for grouped delivery and mix.py for the timing of the separate effects and score. Keep source stems clean for future replacement.

## Regression review

Run doctor, verify, sheet and proof in order. Check left/right identity, motion through cuts, perspective, dry versus wet transitions and the last sound. After exporting the full coaster example, run python test_surfaces.py from its project directory with the studio environment active. Adapt its scene fixtures for another episode. Retain the approved comparison, audio take and final under release or audio. Exclude temporary exports.
