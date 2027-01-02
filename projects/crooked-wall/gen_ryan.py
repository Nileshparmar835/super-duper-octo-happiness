import json
B="Natural American storyteller talking to a friend: expressive and lively at a comfortable mid-low pitch, brisk connected pace, no long pauses, never shrill or shouting. "
R=[("hook","Open with intrigued disbelief and stress 'ten years'."),
("story","Bouncy and quick, three short facts run together at a fast talking speed. Stress 'crooked'."),
("story","Light gossip with a smile."),
("story","Playful, stress 'fanciest' with mock grandeur."),
("story","Act the snooty complaint, then the order, firmly."),
("suspense","Quieter and intrigued, a small beat before 'Nobody looks'."),
("story","Matter-of-fact with growing concern."),
("suspense","Knowing and dry, stress 'his own window'."),
("suspense","Excited suspense at a normal speaking pitch, clear and lively, building toward 'rumble'."),
("reveal","Urgent excitement, stress 'racing' without shouting."),
("reveal","Delighted amazement, stress 'splits' and 'in two'."),
("wonder","Warm relief, stress 'every single one'."),
("suspense","Dry comic timing, short beat after 'Well'."),
("explain","Amused and animated with clear rise and fall in pitch, as if sharing the funniest detail. Stress 'one little gap'."),
("story","Cheerful storytelling with a straight face."),
("payoff","Say it quickly in one breath, bright and cheeky with a grin.")]
json.dump({str(i+1):dict(tone=t,direction=B+d,seed=400+i) for i,(t,d) in enumerate(R)},open('ryan.json','w'),indent=1)
