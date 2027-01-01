# Lighting and effects for the original series renderer

New episodes created by `python studio.py new slug` inherit these defaults. Existing episode copies keep their own renderer. Use the top-level effects object in story.json for art direction. Scene keys are the numeric scene IDs in shots, including when several shots reuse a scene.

```json
{
  "effects": {
    "default": {"softness": 2.4, "environment": 0.32, "exposure": 0, "contrast": 1.065, "saturation": 1.045},
    "scenes": {
      "0": {"particles": 180, "volume": 0.3},
      "6": {"reflection": 1.1, "plane": 0.5, "rain": true, "volume": 1}
    }
  }
}
```

- **Soft shadows** use blocker depth and a filtered shadow map for static set geometry. Softness is in shadow texels. Zero selects a hard edge.
- **HDRI lighting** uses generated floating-point sky panoramas for daylight and night. Set hdri to a project-relative RGB Radiance file such as `maps/studio.hdr` for a custom equirectangular environment. Use environment from 0 to 1 for the contribution. The visible sky stays hand drawn.
- **Planar reflections** use a mirrored camera for horizontal wet floors at world Y equal to plane. Choose the actual surface height within 0.021 world units. Reflection is 1 at night and 0 by day. Set reflection to 0 to skip the second pass. Rain can be toggled independently.
- **Volumetric fog** samples shadow visibility and density along the camera ray. Volume scales scattering. Zero retains only the original distance haze.
- **Particles** are animated, depth-tested motes. Set particles to 0 to disable or choose a count up to 20000. Default is 420. Technical shots omit motes and rain by default.
- **Color grading** happens before captions. Exposure is measured in stops. Contrast and saturation use 1 for neutral. Check facial whites before increasing exposure.

## Production rules

1. Choose a key light direction for the set. Check contact shadows under props and inspect soft edges during the widest camera move. Adjust softness if thin geometry loses its shadow.
2. Match HDRI lighting to the time of day and visible sky. Keep the illustrated faces white. For an external map, include the licensed file in the episode and check that it loads from a clean checkout.
3. Enable planar reflections only when the shot contains a wet or polished horizontal surface. Set the plane to that surface and check the reflection at the start, middle and end of the move. Explicitly set reflection to zero for dry night sets.
4. Keep fog light enough to preserve the silhouette and the story clue. Reduce volume on inserts and technical demonstrations. Match density across cuts in the same location.
5. Give particles a reason to be in the shot. Keep motes out of clean interiors and diagrams by setting particles to zero. Review movement for popping, dark specks against the sky and distracting overlap with eyes or labels. Turn off rain for sheltered scenes.
6. Grade the whole sequence for continuity. Check skin and costume colors, bright lamps and shadow detail. Review the captioned proof on a phone-sized screen before approving the grade.

Save overrides in the episode story.json after generating the story and before preview. Recheck the settings if the story is regenerated. Keep scene IDs consistent when reusing a set. For existing episodes, compare renderer changes before migrating so custom animation is preserved.

## Renderer checks

For the coaster sample run the following from its project directory after building web/toon.js with the usual setup.

```sh
python export.py 0 5 6 9 13 22
python -m unittest test_cinematic test_surfaces
```

## Compiled episode settings

When using the episode compiler, author effects in episode.json. Compilation combines the location's time and weather, effects.default, location effects, effects.scenes keyed by scene ID, and individual shot effects in that order. Later choices take priority. Review story.json after recompiling. The night flag selects the lighting environment. Build a matching visible sky in the world module. Dry daylight scenes retain soft lighting with restrained atmospheric depth. For a wet floor set plane to its actual world height. Rain, fog and reflections are art-directed controls. Technical shots default to clear views without dust or rain.
