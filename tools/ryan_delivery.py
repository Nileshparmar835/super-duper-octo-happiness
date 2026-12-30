"""Plan spoken intentions for the selected Ryan speaker, outside the dialogue."""

import re

# Direction, space after the thought in seconds, relative loudness in dB.
MODES = {
    "urgent": (
        "Let the danger sharpen your pace. Stay controlled and articulate the consequence without shouting.",
        0.16,
        0.55,
    ),
    "relief": (
        "Release the tension gently. Slow down on what saved the day and settle softly.",
        0.23,
        -0.45,
    ),
    "wonder": (
        "Let the scale sink in. Give the surprising comparison a little space and quiet awe.",
        0.24,
        -0.25,
    ),
    "serious": (
        "Speak plainly and compassionately. Keep an even, measured pace and a soft ending.",
        0.26,
        -0.7,
    ),
    "hook": (
        "Open with genuine curiosity, as if asking a friend a surprising question. Lift the key word gently.",
        0.20,
        0.35,
    ),
    "story": (
        "Tell the story with easy, connected phrasing and a relaxed, lively rhythm.",
        0.13,
        0,
    ),
    "test": (
        "Invite the listener to watch closely. Lean into the action verb, then give them a moment to look.",
        0.21,
        0,
    ),
    "suspense": (
        "Lower your voice just a little. Build quiet anticipation and leave a beat at the end.",
        0.30,
        -1.2,
    ),
    "reveal": (
        "Let a small note of surprise enter your voice. Stress the discovery, then ease back.",
        0.18,
        0.75,
    ),
    "explain": (
        "Explain it patiently to one person. Group related words and articulate the important detail clearly.",
        0.15,
        -0.35,
    ),
    "payoff": (
        "Finish with the quiet satisfaction of solving a puzzle. A slight smile, with a gentle falling cadence.",
        0.22,
        -0.2,
    ),
}
BASE = "Warm, conversational American English. Talk to one person. "
BEATS = {
    "hook": "hook",
    "prediction": "suspense",
    "test": "test",
    "reveal": "reveal",
    "evidence": "explain",
    "payoff": "payoff",
}


def infer(text, index, total, previous=""):
    """Classify one complete thought. Explicit direction and authored beats take priority."""
    words = re.sub(r"<[^>]*>", "", text).strip().lower().replace("’", "'")

    def has(pattern):
        return re.search(r"\b(?:" + pattern + r")\b", words)

    if has("died|lost their lives|fatal|seriously injured|grief|tragedy"):
        return "serious"
    if has(
        "just in time|safe at last|finally safe|made it out|everyone survived|to their relief"
    ):
        return "relief"
    if has(
        "seconds left|running out of time|brakes failed|about to crash|no time left|heading straight for"
    ):
        return "urgent"
    if index == 0 and (total > 1 or words.endswith("?")):
        return "hook"
    if has(
        "wait|until|suddenly|except|about to|one problem|seconds later|something went wrong"
    ) or words.endswith(("...", "…", "—")):
        return "suspense"
    if has(
        "turns out|actually|instead|the secret|the trick|here's why|but look|the answer|all along"
    ) or re.match(r"^(there!|surprise!)", words):
        return "reveal"
    if has("watch|guess|try this|look closely|notice|compare") or words.endswith("?"):
        return "test"
    if has(
        "million times|billion times|larger than|smaller than|enough to fill|as tall as"
    ):
        return "wonder"
    if index == total - 1 and total > 1:
        return "payoff"
    if has("because|means|why|so that|causes|allows|works by|forces|which makes"):
        return "explain"
    if re.match(r"^but\b", words) or previous.rstrip().endswith(("?", "…", "...", "—")):
        return "reveal"
    return "story"


def performance(text, index, total, previous="", tone=None):
    mode = tone or infer(text, index, total, previous)
    if mode not in MODES:
        raise ValueError(f"Unknown Ryan tone for passage {index + 1}: {mode}")
    prompt, gap, gain = MODES[mode]
    if mode == "hook" and not text.strip().endswith("?"):
        prompt = "Open mid-story with quiet urgency. Let the unexpected detail land naturally."
    elif mode == "reveal" and previous.rstrip().endswith("?"):
        prompt = "Answer the question directly. Give the discovery a small, surprised lift and relax."
    elif mode == "story" and index and infer(previous, index - 1, total) == "story":
        prompt = "Carry the thought forward smoothly. Keep the same energy and avoid a fresh introduction."
    return {"tone": mode, "direction": BASE + prompt, "pause": gap, "gain_db": gain}


def delivery(story, lines, i, cfg):
    start, text = lines[i][:2]
    text = cfg.get("delivery", text)
    end = lines[i + 1][0] if i + 1 < len(lines) else story["duration"]
    if end <= start:
        raise ValueError("Narration times must increase")
    shot = next((s for s in story["shots"] if abs(s["start"] - start) < 0.001), {})
    mode = cfg.get("tone") or shot.get("tone") or BEATS.get(shot.get("beat"))
    cue = performance(text, i, len(lines), lines[i - 1][1] if i else "", mode)
    if len(text.split()) / (end - start) > 3.1:
        cue["direction"] += " Keep it brisk and clear."
    if "direction" in cfg:
        cue["direction"] = cfg["direction"]
        if "tone" not in cfg and "tone" not in shot:
            cue.update(pause=0.105, gain_db=0)
    return cue
