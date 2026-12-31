---
name: short-director
description: Create an original vertical short from a topic using this repository's episode-specific cast, 3D sets, Ryan voice and preview-first review process.
argument-hint: "[topic and optional length]"
---

Follow [the camera guide](../../../docs/CAMERA.md). Write `camera_move` per shot. Alternate purposeful tracking and wider establishing views with close reactions. Protect detail shots and optical demonstrations.

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Read CLAUDE.md and PRODUCTION.md. Treat the following as the creative brief.

$ARGUMENTS

Direct Ryan as one person telling a friend a surprising story. Write for speech, use contractions and let complete thoughts span cuts. Omit tone initially. Run python tools/qwen_ryan.py SLUG --plan after compilation. Read the script in context and correct mismatched expressions on the first shot of a phrase. See docs/QWEN-RYAN.md. Vary emphasis only where the meaning changes. Check for rushed consonants, pitch jumps, awkward pauses and an announcer-like rhythm in the audition before locking.

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

For a broad discovery request, read .claude/skills/topic-scout/SKILL.md first. For technical, educational or explanatory videos read .claude/skills/technical-explainer/SKILL.md and follow its workflow instead of the generic steps below. Keep the selected topic and avoid calling the director again.

1. Inspect the selected film, lighting sheet and storyboard. Pick a unique lowercase project slug. Run `python studio.py new SLUG` once. Work only in that episode unless a shared improvement was requested.
2. Read .claude/skills/script-writer/SKILL.md. Use it to write the verified story and draft episode.json for the same project. Follow .claude/skills/world-builder/SKILL.md to complete the environment, staging and audio plan before generating speech or building sets.
3. Run `python tools/plan_episode.py SLUG`. Review script.txt and world.json alongside each other. After Ryan timing changes update episode.json, regenerate the inputs and verify again.
4. Follow the ryan-narration and park-visuals skills. Measure speech before locking the camera timings. Keep a continuous environment across related shots. Add a different location or analogy only when it explains the turning point.
5. Run doctor, verify, sheet and proof for SLUG. Inspect every comparison tile and play the proof. Show the cast, scene sheet and narrated proof before full rendering. If approval was requested, stop here until given. Apply corrections at the source.
6. Finish with short-release. State any missing assets, approximate timing or visual differences. A copied timeline is a template, never a finished new story.
