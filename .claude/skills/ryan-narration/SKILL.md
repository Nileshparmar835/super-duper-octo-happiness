---
name: ryan-narration
description: Produce connected, timed English narration with Qwen3-TTS Ryan and mix it against a clean soundtrack, or replace a film's existing narration.
argument-hint: "[project slug and optional video path]"
---

**[Let the script decide the cast and world](../../../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

Read docs/RYAN-DIRECTION.md for the series style, automatic expression and complete delivery checks. Preserve the approved cast, 3D visual treatment and Ryan performance across the episode.

Read docs/BUNDLED-RYAN.md and docs/QWEN-RYAN.md. Prefer the included full Ryan model for new projects on capable machines. Set RYAN_BUNDLED=1 for setup, doctor and narration. For the approved lower-memory Q5_K runtime leave it unset. Mention the runtime used. Never change the speaker silently. Keep standalone ryan.py scripts separate from studio narration.json. Use the following project request.

$ARGUMENTS

Direct Ryan as one person telling a friend a surprising story. Write for speech, use contractions and let complete thoughts span cuts. Omit tone initially. Run python tools/qwen_ryan.py SLUG --plan after compilation. Read the script in context and correct mismatched expressions on the first shot of a phrase. See docs/QWEN-RYAN.md. Vary emphasis only where the meaning changes. Check for rushed consonants, pitch jumps, awkward pauses and an announcer-like rhythm in the audition before locking.

Follow docs/VOICE-AND-CAST.md for the Ryan audition, locked audio and episode lead checks. Choose the cast after writing the script. List only needed portrait roles in lead_roles. Use [] for mesh-only subjects or actor-free scenes.

When episode.json exists, edit its text, starts and new_phrase flags. Recompile with tools/plan_episode.py after review. Direct changes to generated files will fail the consistency check.

1. Preserve supplied recordings when requested. Otherwise use Qwen3-TTS Ryan. Group short shots into spoken phrases in narration.json. The first item of each row is its start in seconds. The following start closes that window. Set the last end using story.json duration.
2. Write contractions, short clauses and words instead of digits. Use natural punctuation instead of speech tags. For the same script match spoken and caption text, excluding delivery tags. Run `python studio.py doctor SLUG` to catch stale text.
3. Run `python studio.py narrate SLUG`. Listen to out/Qwen3-Ryan.wav. Fix rushed, misread or skipped words in the script. If timing fails, shorten the phrase or change the shot plan. Never trim words. Open out/voice-review.html and compare each phrase with the reference. Run `python studio.py lock-voice SLUG` for the accepted performance, then proof and render without overrides.
4. Mix against a clean, authorized bed. Add sound cues at real on-screen impacts, with space through dialogue. Never layer a new voice over the audio of an already voiced film. For new episodes prepare audio/bed.wav separately. With no bed the episode is voice only.
5. Use `python studio.py voice SLUG --video PATH` only when the existing picture already matches the words. This keeps video packets unchanged. Otherwise use the render path after approval. Inspect the loudness report and listen on a small speaker as available.
