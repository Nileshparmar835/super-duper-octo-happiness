---
name: short-release
description: Check and deliver an approved episode with editable inputs, verified 720p render and optional authorized GitHub publication.
argument-hint: "[episode slug and release destination]"
disable-model-invocation: true
---

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Use this release request and read PRODUCTION.md.

$ARGUMENTS

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

For planned episodes run python tools/plan_episode.py SLUG and include episode.json, script.txt, world.json and sources.md with the editable release.

1. Check approval history, the shot sheet, proof, script and audio. If a review decision is pending, deliver the requested proof and stop before final rendering. Keep the prior release intact.
2. Run `python studio.py render SLUG` with the approved stem. Keep the Ryan-series marker and reviewed voice. Never pass a mute or replacement voice for series projects. Run `python tools/check_release.py SLUG FILE`. Examine the motion report, listen for pumping and clipped speech, and inspect every midpoint. Preserve actual failure reports.
3. Save the MP4, sheet, audio master, shot plan, cue map, changed reusable assets and exact source under the episode folder. Include the dependencies and any license notices. Never stage secrets, browser profiles, local environments or temporary scene caches.
4. When the user has requested a push, verify the repository URL and branch first. Fetch and integrate upstream edits without force. Review the diff and named ignored release files. Commit, push normally and verify the remote SHA. If unavailable, use the offline handoff in PRODUCTION.md. Do not claim a local test updated GitHub.
