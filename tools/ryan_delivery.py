"""Plan spoken intentions for the selected Ryan speaker, outside the dialogue."""
import re

# Direction, space after the thought in seconds, relative loudness in dB.
MODES = {
    'hook': ('Open with genuine curiosity, as if asking a friend a surprising question. Lift the key word gently.', .20, .35),
    'story': ('Tell the story with easy, connected phrasing and a relaxed, lively rhythm.', .13, 0),
    'test': ('Invite the listener to watch closely. Lean into the action verb, then give them a moment to look.', .21, 0),
    'suspense': ('Lower your voice just a little. Build quiet anticipation and leave a beat at the end.', .30, -1.2),
    'reveal': ('Let a small note of surprise enter your voice. Stress the discovery, then ease back.', .18, .75),
    'explain': ('Explain it patiently to one person. Group related words and articulate the important detail clearly.', .15, -.35),
    'payoff': ('Finish with the quiet satisfaction of solving a puzzle. A slight smile, with a gentle falling cadence.', .22, -.2),
}
BASE='Warm, conversational American English. Talk to one person. '
BEATS={'hook':'hook','prediction':'suspense','test':'test','reveal':'reveal','evidence':'explain','payoff':'payoff'}

def delivery(story,lines,i,cfg):
    start,text=lines[i][:2]
    end=lines[i+1][0] if i+1<len(lines) else story['duration']
    shot=next((s for s in story['shots'] if abs(s['start']-start)<.001),{})
    mode=cfg.get('tone') or shot.get('tone') or BEATS.get(shot.get('beat'))
    if not mode:
        if i==0:mode='hook'
        elif i==len(lines)-1:mode='payoff'
        elif text.strip().endswith('?'):mode='test'
        elif re.search(r'\b(suddenly|until|wait|except|about to)\b',text,re.I):mode='suspense'
        elif re.search(r"\b(actually|instead|turns out|but)\b",text,re.I):mode='reveal'
        elif re.search(r"\b(because|means|why|so that)\b",text,re.I):mode='explain'
        else:mode='story'
    if mode not in MODES:raise ValueError(f'Unknown Ryan tone for passage {i+1}: {mode}')
    prompt,gap,gain=MODES[mode]
    if end<=start:raise ValueError('Narration times must increase')
    if len(text.split())/(end-start)>3.1:
        prompt+=' Keep it brisk and clear.'
    # Older explicitly directed takes keep their original mastering by default.
    if 'direction' in cfg and 'tone' not in cfg and 'tone' not in shot:
        gap,gain=.105,0
    return dict(tone=mode,direction=cfg.get('direction',BASE+prompt),pause=gap,gain_db=gain)
