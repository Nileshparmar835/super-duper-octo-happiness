# Direct a complete Ryan series video

**[Let the script decide the cast and world](../docs/NEW-DESIGNS.md)**. Keep Ryan and the series visual style. Choose any characters the script needs, or none. Build an original 3D setting. Run `cast`, inspect the sheet, then `lock-cast` before `verify`. The coaster characters and locations are reference material only.

For every new series video, use the [approved film](../projects/coaster/release/Coaster-Qwen3-Ryan.mp4), [clean voice](../projects/coaster/audio/Qwen3-Ryan.wav), [expressive sample](examples/ryan/Ryan-Expressive.mp3) and [visual guide](SERIES-LOOK.md) together. Use the same speaker across every scene. When asked for a complete episode, produce the editable project, preview sheet, narrated motion proof and final vertical MP4. Honor any review stop the creator requested.

## Write for a person listening once

1. Read the entire script and watch the planned action before assigning emphasis. Decide what the viewer expects and which visible detail changes that prediction. Build the opening around that detail. Avoid generic greetings, empty warnings and hype.
2. Use a warm American English delivery, as if showing one friend something unexpected. Vary short reactions with longer connected thoughts. Say contractions, numbers, acronyms and units naturally. Speak the sentence aloud. If it needs two breaths, divide it at a change of meaning.
3. Use one main stress per thought. Put the important word near the action. Leave room to notice the result. A quiet setup can make an ordinary speaking volume feel dramatic. Avoid constant urgency, shouting, artificial laughter, exaggerated pitch changes and manufactured breath sounds.
4. Keep one spoken thought across several cuts. Start another with `new_phrase: true` only when the intention changes. Keep stage directions, emotion labels and markup out of spoken text. Caption words must match the narration. Recompile episode.json after changing words or timing.

## Choose expression from the script

Omit tone for automatic selection. Claude should read for meaning, then check the generated plan. The local selector uses wording, punctuation, neighboring lines and position. It cannot reliably infer irony, grief or humor in every context. Correct mismatches before generating speech.

| Cue | Performance | When to use it |
|---|---|---|
| hook | Curious lift for a question, quiet urgency for a statement | The first visible puzzle |
| story | Easy connected rhythm | A continuing action |
| test | Direct attention to one verb | The viewer can predict or compare |
| suspense | Drop the energy and leave a beat | The outcome is still hidden |
| urgent | Quicker and precise, controlled volume | Time really is running out |
| serious | Measured, compassionate and plain | Real loss or harm |
| wonder | Make space for the scale | An extraordinary comparison |
| reveal | Brief surprise, then relax | The image proves the unexpected answer |
| explain | Slow enough to follow cause and effect | The mechanism becomes visible |
| relief | Ease out of tension | The danger has passed |
| payoff | A soft falling finish | The opening now makes sense |

Use only the shifts the story earns. In a serious episode, carry the restrained direction across the ending. For technical material, keep quantities clear and give the experiment a moment to play before the answer. Time the discovery word to the first frame that proves it.

### Preview before loading weights

Run from the repository root. Replace SLUG with the project name. The first command demonstrates automatic expression on six untagged lines. The next two check a compiled studio project.

```sh
python qwen3-tts/ryan.py --script qwen3-tts/examples/automatic.json --check
python tools/plan_episode.py SLUG
python tools/qwen_ryan.py SLUG --plan
```

Inspect `projects/SLUG/out/ryan-directions.json`. Review each text, start, window, seed, tone, acting direction, target pause and gain. REVIEW PACING means the words exceed 3.1 per available second after the target pause. It is an estimate. Shorten the wording or extend the shot if the take sounds crowded.

A numbered ryan.json tone takes priority over a phrase-start shot tone, then a recognized story beat, then the automatic reading. A custom direction replaces the performance prompt. Keep the same voice identity and specify one change. Use this example only when the third passage needs more restraint.

```json
{
  "3": {
    "tone": "reveal",
    "direction": "Warm conversational American English. Let the word underneath land with quiet surprise, then ease back.",
    "seed": 8203
  }
}
```

The word you emphasize must occur in that passage. Leave the other passages alone. For generated episodes, put tone and seed on the first shot of the phrase in episode.json and recompile. Remove stale overrides when reordering lines. The standalone WAV format uses text objects, while the studio consumes timed rows generated from episode.json.

## Build and listen

Follow [bundled setup](BUNDLED-RYAN.md) for the full model. Keep RYAN_BUNDLED=1 in each production terminal. For the original lower-memory runtime, use [the Q5_K setup](QWEN-RYAN.md). Both use Ryan. The takes may differ.

1. Start with `python studio.py new SLUG` once. Use the director, writer and world builder instructions in CLAUDE.md. Replace the sample story and geometry. Preserve this episode’s approved lead designs, readable faces, framing, caption placement and 3D lighting language. Build a world specific to the script. Place real objects at the depth shown. Keep the camera focused on the clue. Use atmosphere, rain, reflections and glow only where the setting supports them.
2. Compile the episode, preview directions and run `python studio.py doctor SLUG`. Run `python studio.py narrate SLUG`. Listen through out/voice-review.html beside the approved take. Check the first syllable, consonants, technical names, breaths, repeated words, sudden pitch changes and final word. If the performance drags or sounds rushed, adjust the phrase or timing. Try a second seed for a weak passage. Keep the better take. Let the mastering step handle level and small timing corrections.
3. After listening, run `python studio.py lock-voice SLUG`. Keep its WAV and receipt together. New Ryan episodes include ryan-series.json. Keep that marker with the project. The studio rejects M5, mute and external voice overrides for these episodes. Never silently bypass the review or substitute voices.
4. Run cast, inspect the new poses, then run lock-cast, verify, sheet and proof with `python studio.py ACTION SLUG`. Check this episode’s leads against their approved poses. Inspect every tile and play the proof with sound. Make sure the reveal stays hidden until its line, captions stay readable on a phone, cuts follow the action and effects leave speech clear. Use a clean authorized sound bed. Honor requested approval gates.
5. Run `python studio.py render SLUG` and `python tools/check_release.py SLUG FILE` on the resulting MP4. Play through the export. Deliver the MP4, sheet and editable inputs with the locked voice. If listening or viewing is unavailable, identify the missing check. Never claim a measured file proves a natural performance.
