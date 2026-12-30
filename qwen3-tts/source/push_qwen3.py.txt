"""Run from inside your cloned 'models' repo: python push_qwen3.py"""
import hashlib, json, shutil, subprocess
from pathlib import Path
from huggingface_hub import snapshot_download

MODELS = {
    "Qwen/Qwen3-TTS-Tokenizer-12Hz": "tokenizer",
    "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice": "customvoice-1.7b",
}
DEST = Path("qwen3-tts")
PART = 48 * 1024 * 1024  # same part size as the Supertonic files
BATCH = 8                # parts per push (about 400 MB)

JOIN = '''import hashlib, json, sys
from pathlib import Path

root = Path(__file__).parent
for name, digest in json.loads((root / "checksums.json").read_text()).items():
    out, h = root / name, hashlib.sha256()
    with out.open("wb") as f:
        for part in sorted(out.parent.glob(out.name + ".part-*")):
            data = part.read_bytes()
            f.write(data)
            h.update(data)
            if "--clean" in sys.argv:  # save disk space
                part.unlink()
    if h.hexdigest() != digest:
        raise SystemExit("Checksum mismatch: " + name)
    print("Rebuilt", name)
'''

TTS = '''import sys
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
'''

def split(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        i = 0
        while chunk := f.read(PART):
            digest.update(chunk)
            Path(f"{path}.part-{i:03d}").write_bytes(chunk)
            i += 1
    path.unlink()
    return digest.hexdigest()

def git(*args):
    subprocess.run(["git", *args], check=True)

def commit_and_push(files, message):
    git("add", "--", *[f.as_posix() for f in files])
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode:
        git("commit", "-m", message)
    git("push")

def main():
    for repo, folder in MODELS.items():
        target = DEST / folder
        snapshot_download(repo, local_dir=target)
        shutil.rmtree(target / ".cache", ignore_errors=True)
        shutil.rmtree(target / ".git", ignore_errors=True)
        (target / ".gitattributes").unlink(missing_ok=True)

    big = [p for p in DEST.rglob("*") if p.is_file() and p.stat().st_size > PART
           and ".part-" not in p.name]
    sums = {p.relative_to(DEST).as_posix(): split(p) for p in big}
    (DEST / "checksums.json").write_text(json.dumps(sums, indent=2))
    (DEST / ".gitignore").write_text("".join(f"/{n}\n" for n in sums))
    (DEST / "join.py").write_text(JOIN)
    (DEST / "tts.py").write_text(TTS)

    files = sorted(p for p in DEST.rglob("*") if p.is_file())
    parts = [p for p in files if ".part-" in p.name]
    commit_and_push([p for p in files if p not in parts], "Add Qwen3-TTS config and scripts")
    for i in range(0, len(parts), BATCH):
        commit_and_push(parts[i:i + BATCH], f"Add Qwen3-TTS weights, batch {i // BATCH + 1}")
    print("Done")

if __name__ == "__main__":
    main()
