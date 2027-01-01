"""Compile a Claude-authored episode plan into the studio's timed inputs."""
import argparse
import json
import math
from pathlib import Path
import re
if __package__:
    from .camera_moves import MOVES
    from .ryan_delivery import MODES
else:
    from camera_moves import MOVES
    from ryan_delivery import MODES

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, keys, label):
    require(isinstance(obj, dict), f'{label} must be an object')
    for key in keys.split():
        value = obj.get(key)
        require(isinstance(value, str) and value.strip() and
                value.strip().lower() not in {'tbd', 'todo', '...'}, f'{label} needs {key}')


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def scene_light(location,technical):
    """Keep each cut in the same location consistent. Authored values win."""
    weather=location['weather'].lower()
    time=location['time'].lower()
    night=bool(re.search(r'\b(night|midnight|dusk|nighttime)\b',time))
    wet=bool(re.search(r'\b(rain|rainy|drizzle|downpour|storm)\b',weather))
    if re.search(r'\b(no rain|dry|indoors?|sheltered)\b',weather):
        wet=False
    foggy=bool(re.search(r'\b(fog|mist|misty|foggy|haze|hazy)\b',weather))
    return dict(night=night, rain=wet and not technical, reflection=.66 if wet else 0.,
                plane=0., volume=.16 if technical else .94 if foggy else .42 if night else .26,
                particles=0 if technical or wet else 185, softness=2.4, environment=.32,
                exposure=0., saturation=1.03, contrast=1.045)


def compile_plan(plan):
    fields(plan, 'title premise payoff style', 'Episode')
    if plan.get('lead_roles'):
        fields(plan,'cast','Episode')
    duration = plan.get('duration')
    require(number(duration) and duration > 0, 'Specify duration in seconds')
    sets = plan.get('locations')
    require(isinstance(sets, dict) and sets, 'Declare locations')
    for name, loc in sets.items():
        require(name.strip(), 'Empty location ID')
        fields(loc, 'place era time weather light palette materials foreground midground background atmosphere ambience', name)
    beats = plan.get('shots')
    require(isinstance(beats, list) and 1 <= len(beats) <= 32, 'Use 1–32 shots')
    technical = 'explainer' in plan
    if technical:
        fields(plan['explainer'], 'question prediction mechanism twist evidence limitation signature', 'Explainer')
        require(len(beats)>=4, 'An explainer needs a hook, test, reveal and payoff')
    story, lines, cues, ids = [], [], [], set()
    for i, beat in enumerate(beats):
        label = f'Shot {i+1}'
        fields(beat, 'location text action camera blocking motion sound exit', label)
        scene, start = beat.get('scene'), beat.get('start')
        require(type(scene) is int and 0 <= scene <= 31 and scene not in ids, label+' needs a unique scene ID 0–31')
        ids.add(scene)
        require(beat['location'] in sets, label+' references an unknown location')
        require(number(start) and (i > 0 or start == 0), label+' needs a start time, beginning at zero')
        shot = dict(scene=scene, start=start, text=beat['text'])
        if 'camera_move' in beat:
            mode=beat['camera_move']
            require(isinstance(mode,str) and mode in MOVES, label+' needs a valid camera_move')
            shot['camera_move']=mode
        elif not technical:
            words=beat['camera'].lower()
            for pattern,move in [(r'\b(locked|fixed|exact)\b','exact'),
                                 (r'\b(detail|macro|insert)\b','detail'),
                                 (r'\b(crane|overhead)\b','crane'),
                                 (r'\b(pullback|pull back|widen)\b','pullback'),
                                 (r'\b(establish|establishing|wide)\b','establish'),
                                 (r'\b(orbit|arc)\b','orbit'),
                                 (r'\b(push|push-in)\b','push')]:
                if re.search(pattern,words):
                    shot['camera_move']=move
                    break
        if technical:
            fields(beat, 'beat', label)
            shot.update(beat=beat['beat'],action=beat['action'])
        if 'captions' in beat:
            parts = beat['captions']
            require(isinstance(parts, list) and all(isinstance(p,str) and p.strip() for p in parts)
                    and ' '.join(parts) == beat['text'], label+' captions must match speech')
            shot['captions'] = parts
        story.append(shot)
        require(type(beat.get('new_phrase', False)) is bool, label+' new_phrase must be boolean')
        if not i or beat.get('new_phrase'):
            if 'tone' in beat:
                require(isinstance(beat['tone'],str) and beat['tone'] in MODES,label+' has an unknown narration tone')
                shot['tone']=beat['tone']
            line=[start,beat['text']]
            if 'rate' in beat or 'seed' in beat:
                rate=beat.get('rate',1.)
                require(number(rate) and .90<=rate<=1.15,label+' rate must be 0.90–1.15')
                line.append(rate)
                if 'seed' in beat:
                    seed=beat['seed']
                    require(type(seed) is int and 0<=seed<2**32,label+' needs a valid integer seed')
                    line.append(seed)
            lines.append(line)
        else:
            require('seed' not in beat and 'rate' not in beat and 'tone' not in beat,label+' must start a new phrase to change performance')
            lines[-1][1] += ' ' + beat['text']
        cues.append({k:v for k,v in beat.items() if k not in ('captions','new_phrase')})
    for i, (shot, end) in enumerate(zip(story, [s['start'] for s in story[1:]]+[duration])):
        start = shot['start']
        require(round(end*30)-round(start*30) >= 10, f'Shot {i+1} needs at least ten frames')
        cues[i]['end'] = end
        if 'caption_seconds' in beats[i]:
            t = beats[i]['caption_seconds']
            require(number(t) and 0 < t <= end-start+.001, f'Shot {i+1} invalid caption_seconds')
            shot['caption_seconds'] = t
    world = {k:v for k,v in plan.items() if k != 'shots'}
    world['shots'] = cues
    timeline = dict(title=plan['title'], duration=duration, shots=story)
    roles=plan.get('lead_roles',[])
    require(isinstance(roles,list) and all(isinstance(r,str) and r.strip()==r and r and r!='__proto__' for r in roles) and len(set(roles))==len(roles),'Check lead_roles')
    timeline['lead_roles']=roles
    defaults=plan.get('effects',{}).get('default',{})
    overrides=plan.get('effects',{}).get('scenes',{})
    timeline['effects']={'scenes':{}}
    for beat in beats:
        loc=sets[beat['location']]
        key=str(beat['scene'])
        values=scene_light(loc,technical)
        for source in (defaults,loc.get('effects',{}),overrides.get(key,{}),beat.get('effects',{})):
            values.update(source)
        timeline['effects']['scenes'][key]=values
    if technical:
        order=[s['beat'] for s in story]
        require(order[0]=='hook' and order[-1]=='payoff' and 'test' in order and 'reveal' in order
                and order.index('test') < order.index('reveal'), 'Use hook, test, reveal and payoff in order')
        timeline['explainer']=True
    return {'story.json':timeline,
            'narration.json':lines, 'world.json':world,
            'script.txt':'\n\n'.join(row[1] for row in lines)+'\n'}


def process(folder, write=False, replace=False):
    outputs = compile_plan(json.loads((folder/'episode.json').read_text(encoding='utf-8')))
    if (folder/'cast.json').exists():
        if __package__:
            from .episode_design import make_cast
        else:
            from episode_design import make_cast
        outputs['cast.json']=make_cast(folder,outputs['story.json']['lead_roles'])
    changes = {}
    for name, obj in outputs.items():
        path = folder/name
        data = obj if isinstance(obj,str) else json.dumps(obj, ensure_ascii=False, indent=2)+'\n'
        if name=='cast.json' and json.loads(path.read_text(encoding='utf8'))==obj:
            continue
        if not path.exists() or path.read_text(encoding='utf-8') != data:
            changes[path] = data
    if changes:
        names = ', '.join(p.name for p in changes)
        require(write, 'Missing or stale outputs. Rebuild from episode.json after review: '+names)
        require(replace or not any(p.exists() for p in changes), 'Review existing files before --replace: '+names)
        for path, data in changes.items():
            path.write_text(data, encoding='utf-8')
    print('Plan verified:',len(outputs['story.json']['shots']),'shots,',len(outputs['narration.json']),'voice passages')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slug')
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--replace', action='store_true', help='Replace reviewed generated outputs')
    args = parser.parse_args()
    if not re.fullmatch('[a-z0-9][a-z0-9_-]*',args.slug) or args.slug=='coaster':
        parser.error('Choose a new episode slug. The coaster baseline is protected.')
    try:
        process(ROOT/'projects'/args.slug, args.write, args.replace)
    except (OSError, ValueError) as error:
        parser.error(str(error))
