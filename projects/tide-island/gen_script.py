import json
P=["This island costs one dollar. And in six hours, it's gone!",
"Every high tide, the ocean swallows it whole.",
"So when Grandma Pearl buys it, the man who sold it can't stop laughing.",
"\"Enjoy your new home!\" says Baxter. \"Hope you can swim!\"",
"But Pearl just opens her umbrella, and waits.",
"She checks the tide. She checks the moon. And she circles one date.",
"Meanwhile, Baxter builds a giant luxury hotel, right across the water.",
"Then the big day arrives. The lowest tide in nineteen years!",
"The sea pulls back, and back, and back!",
"And Pearl's tiny island? It just keeps growing!",
"Across the bay, under the pier, straight under Baxter's hotel!",
"Her deed says she owns all the sand joined to her island.",
"\"That's my lobby!\" yells Baxter. \"Actually,\" says Pearl, \"it's mine.\"",
"\"But don't worry, dear. I'll rent it to you.\"",
"\"Just one dollar, per grain of sand!\""]
json.dump([[i*4.0,s] for i,s in enumerate(P)],open('narration.json','w'),indent=1)
json.dump(dict(title="She Bought an Island That Disappears Every Day",duration=len(P)*4.0,shots=[dict(scene=i,start=i*4.0,text=s) for i,s in enumerate(P)]),open('story.json','w'),indent=1)
