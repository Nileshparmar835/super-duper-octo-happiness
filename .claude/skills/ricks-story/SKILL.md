---
name: ricks-story
description: Write an original Ricks Clips inspired short with a visual hook, connected English narration for Ryan, a planted clue and a purposeful 3D camera angle for every beat. Use for Rick-style stories, mechanisms and script plus shot-list requests.
argument-hint: "[topic, optional duration, fiction or factual, script only or production]"
---

$ARGUMENTS

Work from the repository root. When invoked alone, default to a script and camera plan. When called by another workflow, return the plan to it. Never start a second project, invoke the caller or replace approved lines during camera-only work.

## Study before writing

Read [the evidence and frame notes](study.md) and [camera guide](../../../docs/CAMERA.md). Inspect one relevant local overview and its matching script if available. Record one useful pairing of action and viewpoint in notes. If the reference directory is absent, use the study notes and disclose that limitation. Keep the new premise, dialogue, staging and shot sequence original. Treat [the nail example](one-nail.json) as a worked plan, never a default cast or plot.

## Write backwards from a picture

1. Decide what changes in the last image. Write one sentence explaining why the first action causes it. Pick an object the audience can track. A viewer should be able to point to the evidence.
2. Separate verified facts from reconstruction. Keep source URLs for factual claims in sources.md. Label invented events as fiction in the brief. For explainers preserve the technical-explainer test, evidence and limits. If the obvious prediction is correct, reveal a surprising reason it works. Never invent a false answer.
3. Draft three first lines with three distinct first frames. Try a costly choice, an apparently broken rule and a visible consequence. Prefer the one a muted viewer can describe in two seconds. Start with a specific verb. Remove greetings, generic suspense and advance explanations.
4. In notes write what a viewer will probably assume, which true detail encourages it, which clue is already visible and which event changes the interpretation. Let the viewer infer the guess. Remove any narrator lie or rescue that depends on a previously unseen rule.
5. Give the protagonist a goal, a constraint and a choice. Each attempt must change the situation. Replace repeated explanations with a visible consequence. Connect clauses by cause, contrast or time. Read it as one story with the scene labels hidden. Vary sentence length and leave the shortest line for a turn.
6. Return to the early object in changed circumstances. Let the last action answer the first question. End on the consequence. Delete any line that only explains the punchline.

## Direct each spoken beat

Write a row for every composition with time, spoken words, visible verb on its cue word, camera height and side, framing at entry and exit, camera_move, moving subject, sound and bridge to the next row. Reframe as information changes, often around two seconds. One continuous move can span several rows. Preserve the direction of travel, eyelines and size of a matched prop across boundaries.

| Viewer needs to see | Angle and movement | Stop or change course when |
|---|---|---|
| A puzzling action | Hand height, three-quarter close, detail or push along the working edge | The tool makes contact |
| Who is affected | Eye level over a shoulder, pullback to a two-shot | Both faces and the cause read together |
| Distance, traffic or scale | High oblique wide, crane above a foreground landmark or establish into the route | The start, obstacle and destination share the screen |
| A hidden relationship | Shallow side orbit past an occluder, keeping the clue in the same third | Two previously aligned layers separate |
| How a mechanism works | Square side elevation or overhead, exact for the same lens and axis in both trials | The changing variable is readable |
| A reversal | Match the opening height and side, then widen to its consequence | The viewer can explain the opening without narration |

Select by purpose. Skip unnecessary angles. Before every wide shot, name what enters the frame and why it matters now. Build near, middle and far layers in the new set. Let an actor or object keep moving during a camera hold. Protect faces, small clues and the caption lane in 9:16. Keep the answer outside the frame until the intended reveal, including reflections and captions. Never apply a second orbit over an already animated move. Use exact for a fully authored track.

## Deliver and check

Use the approved Ryan voice. Draft at about 150 words per minute unless directed otherwise. Group clauses into breaths across shot boundaries using new_phrase only on a fresh passage. Leave tone unset for automatic expression. Mark emphasis and quiet beats in notes, outside spoken text. Align camera landings to measured words after audition. Cut filler before changing speed.

For writing only, return the chosen hook, clean script, timed shot list and a short clue/payoff check. Stop there. For production, follow the existing episode.json schema and docs/NEW-DESIGNS.md. Use unique scene IDs 0–31, increasing starts from zero and valid camera_move values. Keep camera prose in camera and stage real eye, target, eyeEnd, targetEnd and fov in the scene implementation. Run python tools/plan_episode.py SLUG after world planning and again after retiming.

Review the opening muted, the narration without pictures and the reveal with both. Inspect start, middle and end of every wider move at phone size. If the clue is invisible, change the angle. If the answer leaks, change the order. If the script needs a recap, simplify the cause. Return the sheet and narrated proof before a requested approval gate.
