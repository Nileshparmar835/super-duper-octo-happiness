# Keep the selected voice and cast

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

**[Use the included Qwen3 Ryan model](BUNDLED-RYAN.md)** · For new episodes with the full 1.7B weights, set `RYAN_BUNDLED=1` before setup and narration. Keep that setting in new terminals. With it unset, the original Q5_K workflow remains available.

Start with the [clean Ryan performance](../projects/coaster/audio/Qwen3-Ryan.wav), [finished mix](../projects/coaster/release/Coaster-Qwen3-Ryan.mp4) and [twelve approved poses](../characters/park-poses.png). Use the clean voice file to judge delivery. The music, sound effects and compression in the finished video change how it sounds.

## Direct the performance

Use English Qwen3-TTS 1.7B Ryan. If the model, FFmpeg or graphics stack is missing, report that and preserve the work. Never silently switch to a browser voice or another actor.

| Moment | How to write and direct it | Check |
|---|---|---|
| Opening | Begin on a physical consequence or a short question. Put the surprising word at the end. | Can someone repeat the question after one listen? |
| Explanation | Connect related cuts into a single thought. Say numbers and units in words. Let the image carry secondary details. | Does the stress fall on the part that moves? |
| Test | Make one concrete prediction, then let the viewer see it tested. | Leave enough time to read the result. |
| Reveal | Give the answer a short clause of its own. Avoid repeated exclamation marks. | Does the pause sound intentional? |
| Ending | Return to the opening question and finish on a concrete word. | Preserve the last syllable before the cut. |

Use narration.json with one row per spoken thought. Keep short visual cuts within a phrase. Mark new_phrase only where the voice should reset. Start at normal speed. If delivery is flat, revise punctuation or try a different seed for just that phrase. For example, add `"new_phrase": true, "rate": 1.0, "seed": 535` on the first shot of the phrase in episode.json. Seed selects a variation, not an emotion. Use ryan.json directions to change pace. The numeric rate field controls only the optional legacy narrator. Change one thing per audition. If a passage feels rushed, remove words or give it more time. Keep the combined speed inside 0.90–1.15. Write spoken and caption words together. Use punctuation and ryan.json directions for phrasing. Avoid spoken markup.

## Audition, lock and reuse

Run in an activated studio environment. On Windows replace python studio.py with .\\COASTER.bat.

```bash
python studio.py narrate SLUG
python studio.py audition SLUG
python studio.py lock-voice SLUG
python studio.py sheet SLUG
python studio.py proof SLUG
python studio.py render SLUG
```

Narrate builds out/Qwen3-Ryan.wav, the timing report out/Qwen3-Ryan.json and portable out/voice-review.html. Audition reopens the workflow by rebuilding the review page without synthesis. Open the HTML file and compare the reference and candidate at the same volume. Tap a line to start there. The page uses compressed listening copies. The film uses the WAV. Check rushed endings and long pauses. If listening isn't available, send the page for review and state what you checked.

Lock the selected take before proof and render. It saves audio/Qwen3-Ryan.wav and audio/Qwen3-Ryan.json together. The default proof and final use the locked audio even if a new candidate exists. To audition a later take against the picture use proof with `--voice projects/SLUG/out/Qwen3-Ryan.wav`. Lock again to promote it. A changed script, timing, rate, seed or WAV invalidates the receipt. Keep earlier versions in Git. Never overwrite the coaster master. Stage only the approved WAV with git add -f and include its JSON receipt.

For an existing film, `python studio.py voice SLUG --video PATH` reuses the locked performance and copies video packets. Only use it when the captions and timing match. It replaces the previous mix. Supply clean audio/bed.wav for new episodes that need effects or music. Use an external --voice recording only when the creator explicitly selects it.

## Match the actors in the film

- Set lead_roles from the script. For example, use ["courier"], ["fox","raven","owl"] or []. There are no required roles.
- In technical.js use `actor('courier', 0, 0, 0, 'think', {R:'hip'}, 1)` with coordinates adapted to the set. Use the exact role name from cast.json. For a 3D subject, model it directly in technical.js. Keep recognizable clothing, silhouette, hands, eyes, brow and line weight. Uniform scale keeps the 1:2 portrait proportions. Keep the face visible beyond the lower captions.
- Run the sheet first. Compare opening, reaction and reveal with the approved poses for each declared portrait. Inspect out/cast-report.json for actual roles by scene. Check the visible result for occlusion, size and action. The automatic check verifies the portrait sheet, exported actor metadata, frame count per expression set and proportions. It cannot determine if a person is hidden behind another object.
- For a mismatched existing film, obtain the exact MP4 and editable episode. A voice-only remux cannot repair faces, expressions or timing burned into the picture. Rebuild the affected scenes before rendering.
