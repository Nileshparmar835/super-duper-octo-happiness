---
name: technical-explainer
description: Build a technical or educational 3D short that poses a puzzle, tests a prediction, explains a surprising event and ends with visual proof. Supports software, engineering, science, math, everyday systems and processes.
argument-hint: "[topic or discover, audience and length]"
---

For new Ricks Clips series scripts, apply [/ricks-story](../ricks-story/SKILL.md) before drafting. Pair each line with an intentional angle and reveal. Preserve approved scripts for camera-only edits.

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

$ARGUMENTS

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

Use CLAUDE.md, PRODUCTION.md and docs/TECHNICAL.md. If no topic is fixed, follow topic-scout first. For a precise request keep the subject. Create a fresh project with studio.py new once. Never replace another episode.

1. Write a one-sentence learning objective. Establish the real system, inputs, state, constraints, cause and measurable output. Verify facts and numerical examples in sources.md. For software trace a concrete example through the algorithm. For a process show the before and after states. For a physical mechanism define dimensions, contact, forces and the variable being changed. Separate model behavior from claims about real devices.
2. Use script-writer steps 1–5. Open with an action or question that works without sound. Offer a fair prediction. Show an event that makes the prediction testable, reveal the hidden cause, then replay the opening with one controlled change. Use a clue visible on rewatch. If the hypothesis holds, find a surprising boundary case instead of fabricating a failure. Name a technical term only after showing what it does.
3. Add the explainer object and shot beats specified in docs/TECHNICAL.md before calling world-builder. Make each location express a specific part of the mechanism. For each shift in scale retain one identifiable landmark. Represent abstractions with stable shapes and a visible legend. Mark illustrative metaphors and slow motion. Design a signature prop, transition and viewpoint for this episode. Retain series typography and Ryan. Include a presenter only if the explanation benefits from one.
4. Implement the scene in technical.js as described in docs/TECHNICAL.md. Define all shot IDs and camera paths. Use distinct real meshes, close-ups, cutaways, layer separation, or matched controls. Never ship the sample gallery or the park as a substitute for the new set. Use park-visuals for finish and ryan-narration for speech. Verify math, visible labels, cause before effect, continuity and the narrated words against the simulated result.
5. Run the planner, doctor, pose check, sheet and proof. Inspect the hook muted, the test frame by frame, and the final comparison at phone size. Fix accidental clues, clipping, captions covering the mechanism, or missing evidence. Show the selected idea, script, set plan, sheet and voiced proof. Respect requested approval gates. Follow short-release for an approved render. For planning-only briefs stop after the requested materials.
