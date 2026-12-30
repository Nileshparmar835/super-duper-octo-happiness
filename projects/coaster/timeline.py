import json
from pathlib import Path

story = json.loads(Path(__file__).with_name("story.json").read_text(encoding="utf-8"))
shots = story["shots"]
starts = [shot["start"] for shot in shots] + [story["duration"]]
if not shots or starts[0] != 0:
    raise ValueError("Start the first shot at zero.")
for index, shot in enumerate(shots):
    frames = round(starts[index+1]*30) - round(starts[index]*30)
    if frames < 10 or not shot["text"].strip():
        raise ValueError(f"Shot {index} needs at least ten frames and a caption")
    if type(shot["scene"]) is not int or not 0 <= shot["scene"] <= 31:
        raise ValueError(f"Unknown scene in shot {index}. Implement its set and camera before extending the range.")

    if not isinstance(shot.get("text"),str) or not shot["text"].strip():
        raise ValueError(f"Shot {index+1} needs caption text")
    if "captions" in shot:
        parts=shot["captions"]
        if not isinstance(parts,list) or not all(isinstance(s,str) and s.strip() for s in parts) or " ".join(parts)!=shot["text"]:
            raise ValueError(f"Update or remove stale captions in shot {index+1}")
    if not 0 < shot.get("caption_seconds",starts[index+1]-starts[index]) <= starts[index+1]-starts[index]+.001:
        raise ValueError(f"Check caption_seconds in shot {index+1}")
