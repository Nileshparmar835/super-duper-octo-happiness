---
name: ryan-narration
description: Write, direct, render and review natural English Qwen3 Ryan narration for short videos and technical explainers.
---

# Direct Ryan

1. Read README.md and qwen3-tts/examples/ryan.json. Match the script to the visuals, audience and runtime. Respect locked wording and check all factual claims. Tell the story to one curious person.
2. Draft a JSON array in samples/story.json. Group one or two connected sentences per passage. Use contractions, concrete verbs and pronounceable numbers. Keep the original units and meaning. Read the words aloud for rhythm. Keep stage directions, tags and camera cues outside text.
3. Choose the delivery that suits the scene. Start with genuine curiosity, use story or explain for connected thoughts, and test to invite the viewer to predict something. Lower the energy just before a reveal. Give the key discovery one gentle accent. End with a relaxed payoff. Skip any beats the story doesn't need.
4. Choose pauses against the edit. Start around 100–160 ms between related ideas and 250–350 ms for a moment of anticipation. A comma can be enough inside a thought. For a custom direction, keep the warm conversational American voice and give just one specific cue. Avoid exaggerated sales delivery.
5. Run from the repo root in the configured environment.
   ```sh
   python qwen3-tts/ryan.py --script samples/story.json --check
   python qwen3-tts/ryan.py --script samples/story.json --out samples/story.wav
   ```
6. Review against the picture. Check pronunciation, repeated or missing words, the first and last consonants, tonal continuity, and whether the surprise lands on the action. If you cannot listen, disclose that. Measurements alone cannot certify naturalness.
7. Change only the weak passage. Try a new seed for that passage, or simplify the direction. Shorten crowded wording before changing speed. Render again under a fresh filename. Keep the preferred JSON and WAV together and time the edit to the chosen take. If resources are insufficient, report the blocker and preserve the script. Never silently switch voices.
