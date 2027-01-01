import json
P=["This man spent ten years building one wall, in the middle of nowhere.",
"No house. No garden. Just a giant crooked wall.",
"The whole village thinks he's lost it.",
"Especially Reginald, who owns the fanciest house in town.",
"\"It ruins my view!\" he says. \"Tear it down!\"",
"Old Otto just points at the mountain. Nobody looks.",
"So Reginald hires a crew and knocks out one small piece,",
"right in front of his own window.",
"Then one freezing night, the whole mountain starts to rumble.",
"A monster wave of snow comes racing straight for the village!",
"And that crooked wall? It splits the avalanche in two!",
"Every house is safe. Every single one.",
"Well, except for one.",
"All because of that one little gap.",
"The next morning, Otto taps on the chimney and hands him a shovel.",
"\"Enjoy the view!\""]
json.dump([[i*4.0,s] for i,s in enumerate(P)],open('narration.json','w'),indent=1)
json.dump(dict(title="Everyone Laughed at His Crooked Wall",duration=len(P)*4.0,shots=[dict(scene=i,start=i*4.0,text=s) for i,s in enumerate(P)]),open('story.json','w'),indent=1)
