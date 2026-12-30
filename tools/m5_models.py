"""Install checksum-pinned Supertonic 3 assets from the channel's model repository."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
ASSETS = json.loads(Path(__file__).with_name('m5-hashes.json').read_text())
BASE = 'https://raw.githubusercontent.com/Nileshparmar835/models/main/'
CACHE = ROOT / '.m5'
LOCAL = ROOT.parent / 'models'
BUNDLE = ROOT / 'vendor' / 'supertonic-3'
def valid(root, name):
    p = root / name
    if not p.is_file():
        return False
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest() == ASSETS[name]

def prepare():
    override = os.getenv('SUPERTONIC_MODEL_DIR')
    root = Path(override).resolve() if override else CACHE if (BUNDLE/'LICENSE').exists() else LOCAL if (LOCAL/'onnx/tts.json').exists() else CACHE
    for name in sorted(ASSETS, key=lambda k: k.endswith('.onnx')):
        if '.part-' in name or valid(root,name):
            continue
        dest = root/name
        if dest.exists():
            raise ValueError(f'Model checksum mismatch in {dest}')
        dest.parent.mkdir(parents=True,exist_ok=True)
        chunks = sorted(k for k in ASSETS if k.startswith(name+'.part-')) or [name]
        with tempfile.TemporaryDirectory(dir=dest.parent) as folder:
            temp = Path(folder)/'data'
            with temp.open('wb') as f:
                for k in chunks:
                    if root==CACHE and (BUNDLE/k).is_file():
                        if not valid(BUNDLE,k):
                            raise ValueError('Bundled asset failed verification '+k)
                        with (BUNDLE/k).open('rb') as src:
                            shutil.copyfileobj(src,f)
                    elif valid(root,k):
                        with (root/k).open('rb') as src:
                            shutil.copyfileobj(src,f)
                    else:
                        if root!=CACHE:
                            raise FileNotFoundError(f'Missing or invalid local model file {root/k}')
                        print('Fetching',k,flush=True)
                        with urlopen(BASE+k,timeout=180) as src:
                            data=src.read()
                        if hashlib.sha256(data).hexdigest()!=ASSETS[k]:
                            raise ValueError('Invalid download '+k)
                        f.write(data)
            with temp.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()!=ASSETS[name]:
                    raise ValueError('Invalid model '+name)
            temp.replace(dest)
    return root
if __name__=='__main__':
    print(prepare())
