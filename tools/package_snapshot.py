"""Package the source part for a matching vendor ZIP from tools/package_studio.py."""
from pathlib import Path
import subprocess,json,zipfile,sys
from publish_snapshot import REMOTE

def git(*args):
    return subprocess.check_output(['git',*args]).decode().strip()
if __name__=='__main__':
    out=Path(sys.argv[1])
    if out.exists() or git('status','--porcelain'):
        raise SystemExit('Use a clean tree and new archive name')
    files={}
    for row in git('ls-tree','-rz','HEAD').split(chr(0)):
        if row:
            meta,path=row.split(chr(9),1)
            mode,kind,oid=meta.split()
            assert mode in ('100644','100755')
            files[path]=[mode,oid]
    manifest=dict(remote=REMOTE,files=files,tree=git('rev-parse','HEAD^{tree}'))
    subprocess.run(['git','archive','--format=zip','--prefix=new-new/','-o',out,'HEAD','--','.',':(exclude)vendor'],check=True)
    with zipfile.ZipFile(out,'a') as z:
        z.writestr('new-new/snapshot.json',json.dumps(manifest))
        z.writestr('new-new/PUBLISH_TO_GITHUB.bat','@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\npy -3.12 tools\\publish_snapshot.py\r\nif errorlevel 1 echo Upload incomplete. Read the error above.\r\npause\r\n')
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
    print('Packaged',len(files),manifest['tree'])
