# Everyone Laughed at His Crooked Wall (approved)
Lives in projects/crooked-wall/ of the repo. Effects in sfx/ were made with github.com/Leonxlnx/earshot.
Voice:  ../../tools/qwen_ryan.py crooked-wall --bundled   (RYAN_BUNDLED=1; chosen takes are in out/ryan)
Timing: python timing.py    Sound: python sound.py    Sheet: python main.py sheet && python sheet.py
Proof:  python main.py proof
Final (after approval): ../../studio.py lock-voice crooked-wall, then python main.py final until DONE,
        concat out/final-parts and mux out/final-mix.wav
