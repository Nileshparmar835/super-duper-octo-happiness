"""Build, preview and render a project with the coaster pipeline."""
import argparse
from tools import series_style, episode_design
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from datetime import datetime

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('action', choices=['new','lock-cast','audition','lock-voice','cast','preview','render','check','verify','narrate','voice','sheet','proof','doctor'])
parser.add_argument('name', nargs='?', default='coaster')
parser.add_argument('--narrator',choices=['ryan','m5'],default='ryan')
audio=parser.add_mutually_exclusive_group()
audio.add_argument('--voice',type=Path,help='Use supplied timed narration instead of Ryan')
audio.add_argument('--no-voice',action='store_true',help='Export without narration')
parser.add_argument('--video',type=Path,help='Existing picture for the voice command')
args = parser.parse_args()
narrator=series_style.RYAN if args.narrator=='ryan' else 'M5'
if not re.fullmatch('[a-z0-9][a-z0-9_-]*',args.name):
    parser.error('Use a short project name with letters, digits, hyphens or underscores.')
project = root / 'projects' / args.name
profile = project / 'ryan-series.json'
if profile.exists() and args.action in ('narrate','audition','lock-voice','proof','render','voice'):
    try:
        series_style.require_ryan(narrator,args.voice,args.no_voice)
    except ValueError as error:
        parser.error(str(error))
sample = root / 'projects' / 'coaster'
out = project / 'out'
tools = root / 'tools'
py = sys.executable

def run(*cmd, width=180, capture=False):
    print('>', *cmd, flush=True)
    return subprocess.run(cmd, cwd=project, env={**os.environ,'WIDTH':str(width),'PYTHONUTF8':'1'},
        check=True, text=True, encoding='utf-8', stdout=subprocess.PIPE if capture else None).stdout

def qa(video):
    report = run(py,tools/'study/qa_motion.py',video,capture=True)
    print(report)
    video.with_suffix('.txt').write_text(report,encoding='utf-8')
    if 'RESULT: PASS' not in report:
        raise SystemExit('Motion thresholds failed. Review the report before another render.')

def duration(path):
    return float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',path,capture=True))

def synthesize():
    if narrator=='M5':
        run(py,tools/'m5.py')
    else:
        run(py,tools/'qwen_ryan.py',args.name)

def build():
    if args.action=='audition':
        print(series_style.audition(project,narrator))
        return
    if args.action=='lock-voice':
        print('Locked', series_style.lock(project,narrator))
        return
    if args.action=='render' and not (args.voice or args.no_voice):
        series_style.choose(project,narrator=narrator,final=True)
    if args.action=='narrate':
        synthesize()
        print(series_style.audition(project,narrator))
        return
    if args.action=='voice':
        source=args.video.resolve() if args.video else project/'release'/'coaster-M5-720p.mp4'
        if not source.is_file():
            raise SystemExit('Supply --video with a matching video file')
        print(master(source))
        return
    fresh=(project/'cast.json').exists() or (project.name!='coaster' and profile.exists())
    if fresh:
        episode_design.check_cast(project)
        episode_design.check_painter(project)
        if args.action in ('sheet','preview','proof','render'):
            episode_design.check_world(project)
            from tools import check_references
            check_references.check(project,final=args.action=='render')
    elif args.action=='lock-cast':
        parser.error('This reference project already has a fixed cast.')
    run(py,tools/'build_toon.py',project)
    run(py,tools/'preview_sheet.py',args.name,out/'poses.png','--poses')
    if fresh:
        episode_design.compare_leads(project)
        if args.action!='cast':
            episode_design.review(project,lock=args.action=='lock-cast')
        if args.action=='lock-cast':
            return
    else:
        run(py,tools/'check_poses.py',out/'poses.png')
    if args.action=='verify':
        return
    run(py,tools/'preview_sheet.py',args.name,out/'characters.png','--cast')
    if args.action=='cast':
        return
    run(py,'export.py')
    series_style.check_cast(project)
    if fresh and args.action in ('sheet','preview','proof','render'):
        run(py,tools/'camera_board.py',width=216)
    if args.action=='sheet':
        run(py,'preview_world.py',width=540)
        print(out/'world.jpg')
        return
    run(py,'movie.py')
    preview=out/'movie180.mp4'
    qa(preview)
    run(py,tools/'preview_sheet.py',args.name,out/'comparison.jpg','--compare')
    if args.action=='proof':
        print(master(preview))
        return
    if args.action=='preview':
        return
    run(py,'movie.py',width=720)
    video=out/'movie720.mp4'
    target=master(video)
    qa(target)
    run(py,tools/'preview_sheet.py',args.name,target.with_suffix('.jpg'),'--compare')
    print(target)

def master(video):
    length=duration(video)
    bed=project/'audio'/'bed.wav'
    if args.name=='coaster' and not bed.exists():
        run(py,'mix.py','audio/score.flac','audio/effects.flac')
        bed=out/'mix.wav'
    voice=None
    if not args.no_voice:
        if args.voice:
            voice=args.voice.resolve()
            if voice in [f.resolve() for n in ('M5',series_style.RYAN) for f in series_style.paths(project,n)]:
                series_style.validate(project,voice)
                if args.action=='render' and voice.parent==out.resolve():
                    raise SystemExit('Lock the reviewed voice take with lock-voice, then render without --voice.')
        else:
            voice=series_style.choose(project,narrator=narrator,final=args.action=='render')
            if voice is None:
                synthesize()
                voice=series_style.choose(project,narrator=narrator)
        print('Using voice',voice,series_style.digest(voice),flush=True)
        if abs(duration(voice)-length)>.04:
            raise SystemExit('Narration and video must match within 40 milliseconds.')
    target=out/(args.name+datetime.now().strftime('-%Y%m%d-%H%M%S-%f')+'.mp4')
    cmd=['ffmpeg','-v','error','-n','-i',video]
    if voice:
        cmd+=['-i',voice]
    if bed.exists():
        cmd+=['-i',bed]
    if voice and bed.exists():
        fx=('[1:a]aresample=48000,aformat=channel_layouts=mono,asplit=2[speech][key];'
            "[key]aeval='if(gt(abs(val(0)),0.004),0.135,0)':c=mono,apad=pad_dur=0.1[gate];"
            '[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-3dB,equalizer=f=2400:t=q:w=1:g=-2,apad[bed];'
            '[bed][gate]sidechaincompress=threshold=0.0135:ratio=10:attack=3:release=510:knee=1:detection=peak[under];'
            '[speech]pan=stereo|c0=c0|c1=c0[st];[under][st]amix=inputs=2:duration=shortest:normalize=0,'
            'alimiter=limit=0.89:attack=5:release=80:level=0:latency=1,apad,atrim=duration='+str(length)+'[mix]')
        cmd+=['-filter_complex',fx,'-map','0:v:0','-map','[mix]']
    elif voice or bed.exists():
        cmd+=['-map','0:v:0','-map','1:a:0','-af','apad']
    else:
        cmd+=['-map','0:v:0','-an']
    run(*cmd,'-t',str(length),'-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',target)
    return target

if args.action=='new':
    project.mkdir(exist_ok=False)
    (project/'audio').mkdir()
    if narrator==series_style.RYAN:
        profile.write_text(json.dumps(dict(voice=narrator,guide='docs/RYAN-DIRECTION.md',
                          visual_reference='projects/coaster/release/Coaster-Qwen3-Ryan.mp4'),indent=2)+'\n',encoding='utf8')
    for src in sample.iterdir():
        if src.name not in ('narration.json','episode.json','world.json','ryan.json') and src.is_file() and (src.suffix in [".py",".html",".js",".json",".md"] or src.name==".gitignore"):
            shutil.copy2(src,project/src.name.replace('coaster_cast',args.name+'_cast'))
    story = json.loads((project/'story.json').read_text(encoding='utf-8'))
    story['title']=args.name
    story['lead_roles']=[]
    for shot in story['shots']:
        shot.pop('captions',None)
        shot.pop('caption_seconds',None)
    (project/'story.json').write_text(json.dumps(story,indent=2)+'\n',encoding='utf8')
    shutil.copytree(sample/'maps',project/'maps')
    episode_design.initialize(project)
    print('Edit cast.json, run cast and lock-cast, then build a new technical.js world.')
    print('Created a separate editable copy. Replace the storyboard and build the new sets before delivery.',project)
    sys.exit()
if not project.is_dir():
    parser.error('Unknown project')
for tool in ['ffmpeg','ffprobe']:
    if not shutil.which(tool):parser.error('Install '+tool+' on PATH')
out.mkdir(exist_ok=True)
if args.action=='doctor':
    if narrator==series_style.RYAN and os.getenv('RYAN_BUNDLED')=='1':
        run(py,root/'qwen3-tts'/'ryan.py','--prepare')
    else:
        run(py,tools/('ryan_setup.py' if narrator==series_style.RYAN else 'm5_models.py'))
    run(py,tools/'doctor.py')
elif args.action=='check':
    run(py,'-c','import timeline,render,playwright.sync_api,PIL;print(render.ctx.info["GL_RENDERER"],len(timeline.shots),"shots")')
else:
    lock=out/'studio.lock'
    try:
        lock.mkdir()
    except FileExistsError:
        sys.exit('This project is busy. After a crash, check for active jobs before removing '+str(lock))
    try:
        build()
    finally:
        lock.rmdir()
