import sys
from pathlib import Path
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

VOICES = ["Ryan", "Aiden", "Vivian", "Serena", "Uncle_Fu",
          "Dylan", "Eric", "Ono_Anna", "Sohee"]
gpu = torch.cuda.is_available()
model = Qwen3TTSModel.from_pretrained(
    str(Path(__file__).parent / "customvoice-1.7b"),
    device_map="cuda:0" if gpu else "cpu",
    dtype=torch.bfloat16 if gpu else torch.float32,
)
out = Path("samples")
out.mkdir(exist_ok=True)
for voice in sys.argv[1:] or VOICES:
    wavs, sr = model.generate_custom_voice(
        text=f"Hello, this is {voice} speaking offline.",
        language="English", speaker=voice)
    sf.write(out / f"{voice}.wav", wavs[0], sr)
    print("Saved", voice)
