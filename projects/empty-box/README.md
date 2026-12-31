# The Most Expensive Empty Box (preview build, not yet approved)
Drop this folder into `projects/` of the super-duper-octo-happiness repo. Python 3.12 with torch, qwen-tts, moderngl, opencv, scipy, pocketsphinx, playwright.

Voice:  RYAN_BUNDLED=1 python ../../tools/qwen_ryan.py empty-box --bundled
Timing: python timing.py   (word alignment -> timing.json, story.json)
Sound:  python sound.py    (original score + effects, ducked) -> out/final-mix.wav
Sheet:  python main.py sheet && python sheet.py
Proof:  python main.py proof   (repeat while it prints MORE)
Final:  python main.py final   (after approval; same loop, 1080x1920, parts in out/final-parts-camera-v2)
Join:   concat the parts with ffmpeg and mux out/final-mix.wav

Files: film.py (30 shots), world.py (sets), art.py (textures), engine.py (renderer),
empty-box_cast.js (extras; leads come unchanged from characters/park_leads.js),
gen_script.py / gen_ryan.py / fit_voice.py (script, delivery, pacing - rerun only when rewriting lines).
After changing any picture code, delete the matching out/*-parts-camera-v2 folder first.

## Camera revision

Keep the studio directory structure. The camera presets live in ../../tools/camera_moves.py. The original preview-sheet.jpg remains available for comparison. Regenerate stills with the sheet command above. Updated shots go to out/stills-camera-v2 and the assembled sheet to out/Preview-Camera-v2.jpg. Use only out/proof-parts-camera-v2 or out/final-parts-camera-v2 when joining video. The voice, captions, frame rate and cut timings are unchanged.
