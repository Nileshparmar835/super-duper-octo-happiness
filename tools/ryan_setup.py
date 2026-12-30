"""Install the checksum-pinned CPU runtime and Ryan voice model on first synthesis."""
import hashlib
import os
from pathlib import Path
import platform
import shutil
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

CACHE=Path(__file__).resolve().parents[1]/'.ryan'
MODEL_SHA='c75ace85fa79a897d2b0f6fa05aa9e5ffd6abb869e556f7cf66b35cf87ad12f1'
META_SHA='fb21627feee6ae779e63867bc6ff9f6705b6d5f7850ba1f8d380cdbc1c7f2ad7'
MODEL='Qwen3-TTS-12Hz-1.7B-CustomVoice-Q5_K.gguf'
BASE='https://huggingface.co/sakasegawa/Qwen3-TTS-12Hz-1.7B-CustomVoice-GGUF/resolve/a72e6c6575d67652488cdffc1c863215a9899978/'
BINARIES={
    'Linux':('linux-x64-cpu','db12102b1eda51fb257ff3e69117c6247299a7d5a5aaf323a35a2ec7097ae775'),
    'Windows':('windows-x64-vulkan','e4e7c6d9d8e4d136f0dd5227088a5bcbe2f360810c33c42697c047a409d72089')
}

def verify(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=expected:
            raise ValueError(f'Ryan file checksum mismatch: {path}')

def fetch(url, path, expected):
    if path.exists():
        verify(path, expected)
        return
    print('Installing',path.name,flush=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as d:
        part=Path(d)/'download'
        with urlopen(url,timeout=300) as response, part.open('wb') as output:
            shutil.copyfileobj(response,output,1024**2)
        verify(part,expected)
        part.replace(path)

def runtime():
    if os.getenv('RYAN_SPEECH'):
        return os.environ['RYAN_SPEECH']
    if platform.system() not in BINARIES or platform.machine().lower() not in ('amd64','x86_64'):
        raise SystemExit('Set RYAN_SPEECH to your speech.cpp executable.')
    variant,sha=BINARIES[platform.system()]
    name=f'speech-0.20.3-{variant}.zip'
    archive=CACHE/name
    fetch('https://github.com/nyosegawa/speech.cpp/releases/download/v0.20.3/'+name,archive,sha)
    folder=CACHE/Path(name).stem
    exe='speech.exe' if os.name=='nt' else 'speech'
    if not folder.exists():
        with tempfile.TemporaryDirectory(dir=CACHE) as d, ZipFile(archive) as z:
            stage=Path(d)/'runtime'
            z.extractall(stage)
            if platform.system()=='Linux':
                (stage/'speech').chmod(0o755)
                shutil.copyfile(stage/'libspeech.so.4',stage/'libspeech.so')
            if not list(stage.rglob(exe)):raise FileNotFoundError(exe)
            stage.rename(folder)
    return next(folder.rglob(exe))

def prepare():
    CACHE.mkdir(exist_ok=True)
    binary=runtime()
    model=Path(os.getenv('RYAN_MODEL',CACHE/MODEL))
    for suffix,sha in [('.json',META_SHA),('',MODEL_SHA)]:
        file=Path(str(model)+suffix)
        if os.getenv('RYAN_MODEL'):verify(file,sha)
        else:fetch(BASE+MODEL+suffix,file,sha)
    return binary,model

if __name__=='__main__':
    print(*prepare())
