import json
B="Bright, animated American storyteller, smiling, with lively pitch movement and a quick natural pace. No long pauses. "
R=[("hook","Grab attention with excited disbelief. Punch 'one dollar' and 'gone'."),
("story","Amazed and playful, rising on 'swallows'."),
("story","Cheerful gossip, leaning into 'can't stop laughing'."),
("story","Act the quote: a teasing, show-off voice with big sing-song energy."),
("suspense","Intrigued and light, with a mischievous lift on 'waits'."),
("suspense","Quick build, each sentence a step higher, then stress 'one date'."),
("story","Breezy and amused, stressing 'giant luxury hotel'."),
("reveal","Excited announcement. Punch 'lowest tide'."),
("suspense","Amazed but conversational, building gently. Keep a natural speaking pitch, no shouting."),
("reveal","Delighted surprise at a natural speaking pitch, one clear rise on 'growing'. No shouting."),
("reveal","Excited and brisk at a natural speaking pitch, stress 'hotel'. No shouting."),
("explain","Clear and pleased, like revealing a clever secret. Stress 'all the sand'."),
("story","Brisk, connected banter with no pauses between sentences. Indignant first quote, breezy reply."),
("story","Animated and cheeky with a big smile and clear rise and fall in pitch."),
("payoff","Big gleeful punchline. Punch 'per grain of sand'.")]
json.dump({str(i+1):dict(tone=t,direction=B+d,seed=300+i) for i,(t,d) in enumerate(R)},open('ryan.json','w'),indent=1)
