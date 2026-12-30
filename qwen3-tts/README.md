# Qwen3-TTS Ryan

Use [the studio setup and listening guide](../docs/BUNDLED-RYAN.md). For an episode, set `RYAN_BUNDLED=1` in the shell before setup and narration. For a standalone example, run these commands from the studio root after installing the dependencies.

```sh
python qwen3-tts/ryan.py --check
python qwen3-tts/ryan.py --prepare
python qwen3-tts/ryan.py --out samples/Ryan-expressive.wav
```

The 105 tracked parts include 77 CustomVoice parts and two identical 14-part copies of the speech tokenizer. The Ryan command uses only the embedded tokenizer. It verifies both rebuilt files against [checksums.json](checksums.json) before loading them and retains all source parts. Use the original join.py only for legacy three-file rebuilds. Its clean option deletes parts, so avoid it in a working checkout.

[Source snapshot](https://github.com/Nileshparmar835/new-models/tree/3e8d234ea21c9271a239f04728e7fbc205918c77) · [Apache 2.0](LICENSE)

The source directory preserves the original standalone instructions, runner and publishing utilities as reference text. The archived publisher updates Git and the archived workflow installs and runs demos. Neither runs during studio setup. Follow the integrated instructions above for new videos. The active runner also supports reusing a loaded model across timed passages.
