"""Keep one voice performance across the audition, motion proof and release."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


RYAN='Qwen3-Ryan'
def require_ryan(narrator,voice,no_voice):
    if narrator!=RYAN or voice is not None or no_voice:
        raise ValueError('Ryan series episode. Use the reviewed Ryan take without narrator, voice or mute overrides.')

def paths(project, narrator=RYAN):
    return project/'out'/(narrator+'.wav'), project/'audio'/('M5-master.wav' if narrator=='M5' else 'Qwen3-Ryan.wav')


def signature(project, narrator=RYAN, model_sha256=None):
    story = read(project/'story.json')
    narration = project/'narration.json'
    if not narration.exists():
        raise ValueError('Write narration.json with complete phrases before generating speech.')
    lines = read(narration)
    def tokens(text):
        return re.findall(r"[a-z0-9]+", re.sub(r'<[^>]+>', '', text.lower()))
    if tokens(' '.join(s['text'] for s in story['shots'])) != tokens(' '.join(r[1] for r in lines)):
        raise ValueError('Spoken words differ from captions. Check narration.json before synthesis.')
    payload = ['Supertonic-3/M5/en/12',story['duration'],lines,
               [[s['start'],s['text']] for s in story['shots']]]
    if narrator==RYAN:
        payload[0]='Qwen3-TTS-1.7B-Q5_K/ryan/en'
        if model_sha256 and model_sha256!='c75ace85fa79a897d2b0f6fa05aa9e5ffd6abb869e556f7cf66b35cf87ad12f1':
            payload[0]='Qwen3-TTS-1.7B/ryan/en/'+model_sha256
        spec=project/'ryan.json'
        payload.append(read(spec) if spec.exists() else {})
        cues=[[s['start'],s.get('tone'),s.get('beat')] for s in story['shots'] if 'tone' in s or 'beat' in s]
        if cues:payload.append(cues)
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False).encode()).hexdigest()


def stamp(project, wav, **extra):
    narrator='M5' if wav.name.startswith('M5') else RYAN
    data = {'voice':narrator,'input':signature(project,narrator,extra.get("model_sha256")),'audio':digest(wav),**extra}
    wav.with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')


def validate(project, wav):
    receipt = wav.with_suffix('.json')
    if not wav.is_file() or not receipt.is_file():
        raise ValueError(f'Missing voice take or receipt for {wav}. Run narrate and review it.')
    record = read(receipt)
    narrator='M5' if wav.name.startswith('M5') else RYAN
    if record.get('voice')!=narrator or record.get('input')!=signature(project,narrator,record.get("model_sha256")) or record.get('audio')!=digest(wav):
        raise ValueError('Voice take or script changed. Run narrate, listen and use lock-voice again.')
    return record


def lock(project, narrator=RYAN):
    src,dest=paths(project,narrator)
    record = validate(project,src)
    if dest.exists() and digest(dest)!=record['audio']:
        if project.name=='coaster':
            raise ValueError('Preserve the reference. Create a new episode for other takes.')
        backup = dest.with_name('previous-'+digest(dest)[:16]+'.wav')
        if not backup.exists():
            shutil.copy2(dest,backup)
            if dest.with_suffix('.json').exists():
                shutil.copy2(dest.with_suffix('.json'),backup.with_suffix('.json'))
    with tempfile.TemporaryDirectory(dir=dest.parent) as d:
        staged = Path(d)/dest.name
        shutil.copyfile(src, staged)
        if digest(staged)!=record['audio']:
            raise ValueError('Source changed while copying')
        staged.replace(dest)
    shutil.copyfile(src.with_suffix('.json'),dest.with_suffix('.json'))
    validate(project,dest)
    return dest


def choose(project, final=False, narrator=RYAN):
    candidate,locked=paths(project,narrator)
    if locked.exists():
        validate(project,locked)
        return locked
    if final:
        raise ValueError('Review the generated WAV then run studio.py lock-voice '+project.name+' before final rendering.')
    if candidate.exists():
        validate(project,candidate)
        return candidate
    return None


def check_cast(project):
    story=read(project/'story.json')
    fresh=(project/'cast.json').exists()
    required=story.get('lead_roles',[] if fresh else ['owner'])
    if not isinstance(required,list) or any(not isinstance(r,str) or not r.strip() for r in required):
        raise ValueError('lead_roles must list the script roles.')
    if fresh:
        if __package__:
            from . import episode_design
        else:
            import episode_design
        episode_design.check_cast(project)
        fingerprints=set()
    seen=set()
    report=[]
    for shot in story['shots']:
        scene=shot['scene']
        with gzip.open(project/'out'/f'{scene}.gz','rt',encoding='utf-8') as stream:
            data=json.load(stream)
        if fresh and not data.get('technical'):
            raise ValueError('Expected an episode-specific 3D set for every shot.')
        if fresh:
            fingerprints.add(episode_design.set_fingerprint(data['groups']))
        roles=[]
        for group in data['groups']:
            role=(group.get('cast') or {}).get('role')
            if role is None:
                continue
            if role not in required:
                if fresh:
                    raise ValueError(f'Scene {scene} has undeclared actor {role}')
                continue
            if len(group['frames'])<4:
                raise ValueError(f'Scene {scene} has incomplete expressions for {role}')
            for mat in group['items']:
                w,h=(sum(v*v for v in mat[j:j+3])**.5 for j in (0,4))
                if h<=0 or abs(w/h-.5)>.005:
                    raise ValueError(f'Scene {scene} stretches {role}. Use uniform actor scaling.')
            if group['items']:
                seen.add(role)
                roles.append(role)
        report.append(dict(scene=scene,roles=roles))
    (project/'out'/'cast-report.json').write_text(json.dumps(report,indent=2)+'\n')
    if set(required)-seen:
        raise ValueError('Missing series actors in exported scenes: '+', '.join(sorted(set(required)-seen)))
    if fresh:
        episode_design.register_sets(project,fingerprints)
    print('Exported cast verified:',sorted(seen))


def audition(project, narrator=RYAN):
    """Portable comparison with a reference, chapter controls and a timing report."""
    import base64
    import html
    import subprocess
    root=Path(__file__).resolve().parents[1]
    wav=paths(project,narrator)[0]
    report=validate(project,wav)
    reference=paths(root/'projects/coaster',narrator)[1]
    validate(reference.parents[1],reference)

    def player(file, ident):
        data=subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-c:a','libmp3lame',
                                     '-b:a','160k','-f','mp3','-'])
        return f'<audio controls preload="metadata" id="{ident}" src="data:audio/mpeg;base64,{base64.b64encode(data).decode()}"></audio>'

    sections=[]
    for row in report['passages']:
        rate,gap=row['rate'],row['gap_seconds']
        cue='Listen for a rushed ending' if rate>=1.12 else 'Check this pause' if gap>.45 else ''
        sections.append(f"""<button data-time="{row['start']}"><small>{row['start']:.2f}s · {html.escape(row.get('tone','directed'))} · {rate:.2f}× · {gap:.2f}s gap <b>{cue}</b></small>{html.escape(row['text'])}</button>""")
    template="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voice review</title>
<style>
body{background:#101726;color:#eff7ff;font:16px/1.45 system-ui;max-width:720px;margin:0 auto;padding:16px}
h1{line-height:1.1}small{display:block;font:14px/1.6 system-ui;color:#72e7cf;margin-bottom:5px}
audio,button{width:100%}button{font:inherit;color:inherit;text-align:left;cursor:pointer;padding:14px 16px;margin:4px 0;border:1px solid #394661;border-radius:12px;background:#192438}
button:hover,button:focus{border-color:#72e7cf}b{color:#ffcf7c}
header{position:sticky;top:0;background:#101726;padding:8px 0}
</style><small>NARRATOR_NAME</small><h1>Voice review</h1>
<p>Compare the opening, the reveal and the last line. Select a passage to play from that point.</p>
<header><small>Coaster reference</small>REFERENCE_PLAYER<small>New take</small>NEW_PLAYER</header>
<main>PASSAGES</main>
<script>
const tracks=[...document.querySelectorAll('audio')];
for (const track of tracks) track.onplay=()=>tracks.forEach(t=>{if(t!==track)t.pause()});
for(const b of document.querySelectorAll('button')) b.onclick=()=>{
  tracks[1].currentTime=Number(b.dataset.time);tracks[1].play();
};
</script></html>"""
    page=project/'out'/'voice-review.html'
    page.write_text(template.replace('NARRATOR_NAME',narrator).replace('REFERENCE_PLAYER',player(reference,'reference'))
                    .replace('NEW_PLAYER',player(wav,'candidate')).replace('PASSAGES',''.join(sections)),encoding='utf-8')
    return page
