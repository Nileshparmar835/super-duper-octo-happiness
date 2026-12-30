"""Publish a verified studio snapshot using the user's normal Git client."""
import base64
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def publish(local_test=None):
    manifest=json.loads((ROOT/'release-manifest.json').read_text(encoding='utf8'))
    if not (ROOT/'vendor/supertonic-3/voice_styles/M5.json').is_file():
        raise SystemExit('Extract the companion M5 assets ZIP into the same parent folder before publishing.')
    target=manifest['remote']
    if not re.fullmatch(r'(https://github\.com/|git@github\.com:)[\w.-]+/[\w.-]+',target):
        raise ValueError('Unexpected destination')
    if local_test is not None:
        target=str(Path(local_test).resolve(strict=True))
    branch=manifest['branch']
    ref='refs/heads/'+branch
    print('Publishing to',target,ref,flush=True)
    with tempfile.TemporaryDirectory() as folder:
        def git(*args,data=None):
            return subprocess.run(['git',*args],cwd=folder,input=data,stdout=subprocess.PIPE,check=True).stdout.decode().strip()
        git('check-ref-format','--branch',branch)
        git('clone','--no-checkout','--single-branch','--branch',branch,target,'.')
        head=git('rev-parse','HEAD')
        if head in [p['commit'] for p in manifest['plans'].values()]:
            print('Already published',head)
            return
        if head not in manifest['plans']:
            raise SystemExit('Stopped. The branch changed. Integrate the new commits before publishing.')
        plan=manifest['plans'][head]
        git('read-tree','HEAD')
        for entry in plan['changes']:
            name=entry['name']
            path=(ROOT/name).resolve()
            if not path.is_relative_to(ROOT):
                raise ValueError(name)
            if entry['mode']=='000000':
                git('update-index','--force-remove','--',name)
                continue
            oid=git('hash-object','-w','--stdin',data=path.read_bytes())
            if oid!=entry['oid']:
                raise SystemExit('File changed. Extract a fresh copy before publishing: '+name)
            git('update-index','--add','--cacheinfo',entry['mode'],oid,name)
        tree=git('write-tree')
        raw=base64.b64decode(plan['body'])
        if not raw.startswith(('tree '+tree+'\nparent '+head+'\n').encode()):
            raise ValueError('Commit verification failed')
        commit=git('hash-object','-t','commit','-w','--stdin',data=raw)
        if commit!=plan['commit']:
            raise ValueError('Wrong commit')
        git('push','origin',commit+':'+ref)
        if git('ls-remote','origin',ref).split()[0]!=commit:
            raise ValueError('Push was not verified')
        print('Verified',branch,'at',commit)
if __name__=='__main__':
    publish()
