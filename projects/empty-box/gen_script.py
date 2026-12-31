import json
# Passage list: (spoken text, provisional window seconds)
P=[("He just paid a million dollars for an empty box.",3.6),
("Not antique. Not signed. Just cardboard.",3.4),
("And the man laughing hardest? His rival. He's the one who sold it.",5.0),
("\"A million bucks,\" he says, \"for my trash!\"",3.6),
("But our buyer just smiles. He hasn't even looked inside.",4.4),
("\"Go on,\" says the rival. \"Open it!\"",3.0),
("So he does. Slowly. And it's completely empty.",4.2),
("But he isn't looking inside. He's looking at the flap.",4.0),
("There's an old shipping label stuck to it. He peels it back, one corner at a time.",5.6),
("And under the glass, there it is. The little crown is printed upside down.",5.4),
("Collectors have hunted that mistake for forty years.",3.6),
("By sunset, one of them offers him ten million dollars.",4.0),
("Suddenly, his rival isn't laughing.",2.6),
("So our man does something sweet. He gives him back the box.",4.6),
("\"Figured you'd want your trash.\"",2.8)]
t=0;rows=[];shots=[]
for i,(s,w) in enumerate(P):
    rows.append([round(t,3),s]);shots.append(dict(scene=i,start=round(t,3),text=s));t+=w
json.dump(rows,open('narration.json','w'),indent=1)
json.dump(dict(title="He Bought the World's Most Expensive Empty Box",duration=round(t,3),shots=shots),open('story.json','w'),indent=1)
