"""Install the packaged studio in its designated GitHub repository without force."""
from pathlib import Path
import json
import hashlib
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REMOTE = "https://github.com/Nileshparmar835/super-duper-octo-happiness.git"

def publish(local_test=None):
    target = REMOTE if local_test is None else str(Path(local_test).resolve(strict=True))
    snapshot = json.loads((ROOT / 'snapshot.json').read_text(encoding='utf8'))
    if snapshot['remote'] != REMOTE:
        raise SystemExit('Unexpected destination')
    def read(name):
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise SystemExit('Missing file. Merge both ZIPs into the same parent folder. Check '+name)
        return path.read_bytes()
    for name, (mode, oid) in snapshot['files'].items():
        data = read(name)
        h = hashlib.sha1(('blob %d'%len(data)).encode()+bytes(1))
        h.update(data)
        if h.hexdigest()!=oid:
            raise SystemExit('Extract an unmodified copy of '+name)
    print('All files verified. Publishing to',target,flush=True)
    with tempfile.TemporaryDirectory() as folder:
        def git(*args,data=None):
            return subprocess.run(['git',*args],cwd=folder,input=data,stdout=subprocess.PIPE,check=True).stdout.decode().strip()
        git('init','-q','-b','main')
        git('remote','add','origin',target)
        heads=git('ls-remote','--heads','origin')
        branch='main'
        parent=None
        existing={}
        if heads:
            info=git('ls-remote','--symref','origin','HEAD').splitlines()
            if not info or not info[0].startswith('ref: refs/heads/'):
                raise SystemExit('Cannot determine the default branch. No changes pushed.')
            branch=info[0].split()[1][len('refs/heads/'):]
            git('check-ref-format','--branch',branch)
            git('fetch','--depth=1','origin','refs/heads/'+branch)
            parent=git('rev-parse','FETCH_HEAD')
            git('read-tree',parent)
            for line in git('ls-tree','-rz',parent).split(chr(0)):
                if line:
                    meta,name=line.split(chr(9),1)
                    mode,kind,oid=meta.split()
                    existing[name]=[mode,oid]
        ref='refs/heads/'+branch
        print('Branch',branch,flush=True)
        def add(mode,oid,name):
            git('update-index','--add','--cacheinfo',mode,oid,name)
        for name,(mode,oid) in snapshot['files'].items():
            old=existing.get(name)
            if old==[mode,oid]:
                continue
            if old:
                if name not in {'README.md','.gitignore'} or '.previous/'+name in existing or old[0]!='100644':
                    raise SystemExit('Existing file differs. Review and merge manually before pushing: '+name)
                add(*old,'.previous/'+name)
            if git('hash-object','-w','--stdin',data=read(name))!=oid:
                raise SystemExit('File changed during publication')
            add(mode,oid,name)
        tree=git('write-tree')
        if not existing and tree!=snapshot['tree']:
            raise SystemExit('Snapshot verification failed')
        if parent and git('rev-parse',parent+'^{tree}')==tree:
            print('Already published',parent)
            return
        args=['commit-tree',tree]
        if parent:
            args+=['-p',parent]
        commit=git('-c','user.name=Coaster Studio','-c','user.email=studio@example.invalid',*args,'-m','Install Ryan studio, production skills, source assets and verified film')
        git('push','origin',commit+':'+ref)
        if git('ls-remote','origin',ref).split()[0]!=commit:
            raise SystemExit('Cannot verify remote commit')
        print('Verified',branch,'at',commit)

if __name__=='__main__':
    publish()
