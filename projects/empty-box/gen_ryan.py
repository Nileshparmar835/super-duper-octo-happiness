import json
B="Warm, conversational American English. Talk to one person. "
R=[("hook","Open on real curiosity with quiet urgency. Stress 'million' and let 'empty box' land as the surprise.",101),
("story","Brisk and amused, ticking off three quick facts at a normal talking speed.",233),
("story","Playful and connected, like sharing gossip. Small beat after 'His rival', then stress 'sold'.",103),
("story","Mimic the rival's smug laugh in your tone without shouting or laughing out loud. Stress 'trash'.",104),
("suspense","Drop the energy. Quietly intrigued, leaving a small beat. Stress 'smiles'.",105),
("story","Teasing and cocky for the quoted words, lively but not loud.",106),
("suspense","Connected and anticipatory at a natural speaking pace, with only a short beat before 'completely empty'.",217),
("suspense","Lower your voice, as if pointing out something nobody else saw. Stress 'flap'.",109),
("explain","Hushed, careful and connected, matching the slow peel. Stress 'label'.",110),
("reveal","Genuine surprise that builds through 'there it is', then stress 'upside down' clearly and relax.",111),
("wonder","Controlled awe. Give 'forty years' some space.",112),
("reveal","Controlled excitement, brighter, landing firmly on 'ten million dollars' without shouting.",113),
("suspense","Dry, deadpan amusement. Unhurried.",114),
("story","Warm and innocent at a normal, flowing talking speed. A straight face on 'sweet'.",245),
("payoff","Friendly, cheeky and satisfied, with a slight smile and a gentle falling finish. Stress 'trash'.",116)]
json.dump({str(i+1):dict(tone=t,direction=B+d,seed=s) for i,(t,d,s) in enumerate(R)},open('ryan.json','w'),indent=1)
