# Technical shorts that let viewers test an idea

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Use Claude Code from the repository root with the studio environment active. See [setup](../PRODUCTION.md). Ask for a shortlist or an episode.

- `/topic-scout Find three counterintuitive everyday engineering questions for beginners. Avoid mechanisms from earlier episodes. Give me the opening shot, the reveal, evidence and a different setting for each.`
- `/technical-explainer Show why two different signs look equally wide. Let viewers guess, change viewpoint and measure both. Keep the reveal visible with audio off. Show the sheet and voiced proof before a final render.`
- `/short-director Pick an unexpected software topic. Make a 50-second English explainer for beginners. Build a new world for the algorithm, trace one input and include a counterexample. Keep the Ryan voice. Show the preview first.`

## Plan a fair surprise

Start with a prediction the viewer can actually make. A good hook makes the answer worth seeing. A good ending lets them check it. Keep the evidence visible through the transition. Avoid withholding a condition that would invalidate the opening question.

| Subject | Opening event | World and turning point | Proof |
|---|---|---|---|
| Binary search | A character has ten questions to find one numbered room among a thousand. | A corridor folds away in halves. Shuffle the room numbers and replay the first decision. | Trace the remaining range after each question and explain the sorted-order requirement. |
| Geometry | Two signs look equally wide. | A gallery floor unfolds into a depth scale. The camera steps off its mark. | Put both faces at the same depth with labeled rulers. |
| Scheduling | A tiny job waits behind a long one. | Jobs become labeled carts on a dispatch floor. Add a second lane or change queue order, one change per comparison. | Replay the same arrivals and show which wait times changed. |

These are idea starters. Check the precise assumptions, units and final claim before production. Keep three separate layers of truth in sources.md. State what was observed, what the simplified model predicts and what the metaphor leaves out.

## Episode contract

Keep the normal episode.json fields from [the production guide](../PRODUCTION.md). Add an explainer object with seven nonempty strings. **question** states the puzzle, **prediction** the intuitive answer, **mechanism** the causal rule, **twist** the surprising consequence, **evidence** the measurement or trace, **limitation** the boundary of the explanation, and **signature** the distinctive world idea.

Add a beat to every shot. Start with hook and end with payoff. Show a test before the reveal. Use extra beats such as prediction, close-up, evidence or exception where they help. Give each shot its own scene ID. The ordered list in the file controls time, so IDs need not be consecutive. In this mode the preview sheet places each rendered view next to its intended action. The planner checks structure. The creator must verify the claims and inspect the actual frames.

## Build an original world

For a new episode write projects/SLUG/technical.js using the [gallery module](examples/perspective/technical.js) as an API example. The default module exports null for the legacy park. An explainer must export a function. It receives the scene ID as id, Three.js as T, scene, and box, ball, beam, sign, actor, place and V helpers from scene.js. Create a CanvasTexture background. Add meshes directly to the scene so pack can read each transform. Use place for custom geometry with position, normal and uv attributes. Use sign for readable labels and actor for illustrated reactions. Keep overlay text clear of the lower caption band.

Return {scene:id, eye, target, eyeEnd, targetEnd, fov}. Each point is [x,y,z] in the same world units. The vertical field of view is in degrees. Endpoints are optional. The camera tracks eye and target independently with Y up. Avoid a perfectly vertical sightline. Technical shots use the daytime material, shadow and grading pipeline without park-specific weather, props or camera moves. For an underwater or night environment author its light and atmosphere explicitly in the episode renderer.

For a moving mesh set its userData.motion. Give each independent part a unique name and reuse the name only for parts sharing a transform.

```js
wheel.userData.motion = {name:'spin:wheel', pivot:[0,2,0], rate:1.5, axes:[0,1], origin:0}
slider.userData.motion = {name:'slide:guide', pivot:[0,0,0], delta:[0,2,0]}
```

Spin rate is radians per second from the specified origin in episode seconds. Axes select the plane. Slide delta is total travel over one shot. For other movements implement the transform in render.py. Check the start, midpoint and end of every move. Real geometry, depth, state changes and labels must agree with the script.

## Reproduce the optical demonstration

[View the shot sheet](examples/perspective/sheet.jpg) or [download the silent motion test](examples/perspective/proof.mp4). This example is a short camera and geometry test. For a narrated episode measure the Ryan take and adapt sentence timing before approval.

In PowerShell from the repository root after setup, use a fresh slug.

```powershell
.\COASTER.bat new optics-lab
Copy-Item docs/examples/perspective/episode.json projects/optics-lab/
Copy-Item docs/examples/perspective/technical.js projects/optics-lab/
.\.venv-coaster\Scripts\python.exe tools/plan_episode.py optics-lab --write --replace
.\COASTER.bat doctor optics-lab
.\COASTER.bat sheet optics-lab
.\COASTER.bat preview optics-lab
```

In the opening view, A is one meter wide at a depth of six meters. B is two meters wide at a depth of twelve meters. The front faces are parallel to the sensor. Similar triangles give projected width = focal length × real width / depth. Both ratios are 1/6. Moving the camera changes the viewpoint and exposes depth. The last reset puts the two faces at the same depth for a direct width comparison. The high angle and close-ups are explanatory views, not additional measurements. No props change size.
