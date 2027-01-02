---
name: script-writer
description: Write or revise an original timed English short for the selected Ryan voice from a topic, duration and optional sources. Produce a factual script, visual beats, captions and a handoff for world-builder.
argument-hint: "[topic, duration, optional existing slug]"
---

For new Ricks Clips series scripts, apply [/ricks-story](../ricks-story/SKILL.md) before drafting. Pair each line with an intentional angle and reveal. Preserve approved scripts for camera-only edits.

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Read CLAUDE.md, PRODUCTION.md, docs/QWEN-RYAN.md, docs/02_SCRIPT_WRITING.md and docs/03_HOOK_WRITING.md. Use docs/examples/episode.json for the structure. Apply the following brief.

$ARGUMENTS

Direct Ryan as one person telling a friend a surprising story. Write for speech, use contractions and let complete thoughts span cuts. Omit tone initially. Run python tools/qwen_ryan.py SLUG --plan after compilation. Read the script in context and correct mismatched expressions on the first shot of a phrase. See docs/QWEN-RYAN.md. Vary emphasis only where the meaning changes. Check for rushed consonants, pitch jumps, awkward pauses and an announcer-like rhythm in the audition before locking.

1. Identify the audience, the question the viewer should be able to answer, and the one visible event that proves the answer. Pick a new slug and run `python studio.py new SLUG` once unless the brief targets an existing episode. Work under projects/SLUG. Preserve unrelated work.
2. Research factual claims and save claim, source URL, supporting detail and uncertainty in sources.md. Prefer primary material. Separate historical evidence from reconstruction and demonstrations. Never invent dialogue, heights, dates, danger or a character's motives for a stronger hook. If evidence is unavailable, qualify or omit the claim. Mark fiction clearly in production notes.
3. Write three short opening options in notes.md. Choose the one that makes sense with the first image muted. Write the last image next. Use the middle to show a goal, obstacle, physical cause, revealing detail and consequence. For a mechanism, show the moving parts before naming them. Remove greetings, redundant context and generic calls to action.
4. Any length up to 60 seconds is fine; let the story decide. Draft at about 150 spoken words per minute for Ryan. Prefer short spoken clauses and contractions. Spell out numbers and acronyms. Split long sentences at breaths. Read aloud for repeated words and awkward stress. Use measured speech to revise timing. Avoid speeding up to meet a word quota.
5. Draft episode.json with title, premise, payoff, duration, cast, style and shots. Give each shot a unique integer scene from 0 to 31, start in seconds, text, visible action and location ID. Begin at zero. Allow ten frames minimum at 30 fps. Join a sentence across shots by omitting new_phrase. Set new_phrase to true when the next voice passage starts. Optional captions must rejoin exactly to text. Use caption_seconds only to adjust the caption beats within that shot.
6. Read and follow .claude/skills/world-builder/SKILL.md on the same slug. Complete the environment and camera fields, compile and check the episode. Return script.txt, sources.md, world.json and the estimated length. For a writing-only request stop before staging or rendering. Otherwise hand the result back to short-director.
7. For revisions update episode.json first. Keep approved lines and preserve any manual timing work before recompiling. Never leave an old script in the new story or reuse a different episode's sound master.
