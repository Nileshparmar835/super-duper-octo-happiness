"""Create an offline release for a known GitHub branch and reviewed base(s)."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess
import zipfile

def git(*args):
    return subprocess.check_output(['git', *args])

def revision(name):
    return git('rev-parse','--verify',name+'^{commit}').decode().strip()

def plan(base, tip):
    # An earlier offline release can be squashed to an identical tree.
    if subprocess.run(['git','merge-base','--is-ancestor',base,tip]).returncode:
        if git('rev-parse',base+'^{tree}').strip() not in git('log','--format=%T',tip).splitlines():
            raise ValueError('The proposed base does not represent a release in this history')
    changes=[]
    raw=git('diff','--raw','--no-abbrev','--no-renames',base,tip,'-z').split(b'\0')
    for header,path in zip(raw[::2],raw[1::2]):
        _,mode,_,oid,_=header.decode().split()
        if mode not in ('100644','100755','000000'):
            raise ValueError('Only ordinary files can be packaged')
        changes.append(dict(name=path.decode(),mode=mode,oid=oid))
    # A recipient who missed earlier releases gets the same final tree in a
    # single fast-forward commit. Preserve the exact commit for its direct parent.
    if git('show','-s','--format=%P',tip).decode().strip()==base:
        commit=tip
    else:
        commit=git('commit-tree',tip+'^{tree}','-p',base,'-m',
                   'Install complete studio release '+tip[:12]).decode().strip()
    return dict(commit=commit,changes=changes,body=base64.b64encode(git('cat-file','commit',commit)).decode())

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('output',type=Path)
    parser.add_argument('--also-base',action='append',default=[])
    parser.add_argument('--branch',default='main')
    parser.add_argument('--assets',type=Path,help='Separate companion ZIP for vendor files')
    args=parser.parse_args()
    if args.assets and (args.assets.exists() or args.assets.resolve()==args.output.resolve()):
        parser.error('Use a distinct new path for assets.')
    if args.output.exists() or git('status','--porcelain'):
        parser.error('Use a new output path and a clean working tree.')
    remote=git('remote','get-url','origin').decode().strip()
    if not re.fullmatch(r'(https://github\.com/|git@github\.com:)[\w.-]+/[\w.-]+',remote):
        parser.error('Set a GitHub origin without embedded credentials.')
    subprocess.run(['git','check-ref-format','--branch',args.branch],check=True)
    tip=revision('HEAD')
    plans={base:plan(base,tip) for base in map(revision,[args.base,*args.also_base])}
    payload=dict(remote=remote,branch=args.branch,tip=tip,plans=plans)
    archive=['git','archive','--format=zip','--prefix=new-new/','-o']
    if args.assets:
        subprocess.run(archive+[str(args.assets),tip,'--','vendor'],check=True)
        with zipfile.ZipFile(args.assets) as z:
            if z.testzip():
                raise ValueError('Model integrity check failed')
        subprocess.run(archive+[str(args.output),tip,'--','.',':(exclude)vendor'],check=True)
    else:
        subprocess.run(archive+[str(args.output),tip],check=True)
    with zipfile.ZipFile(args.output,'a') as z:
        z.writestr('new-new/release-manifest.json',json.dumps(payload))
        z.writestr('new-new/PUBLISH_TO_GITHUB.bat','@echo off\r\nsetlocal\r\ncd /d "%~dp0"\r\npy -3 tools\\publish_studio.py\r\nif errorlevel 1 echo Upload incomplete. Read the error above.\r\npause\r\n')
    with zipfile.ZipFile(args.output) as z:
        if z.testzip():
            raise ValueError('Archive integrity check failed')
    print('Packaged',tip, args.output)
