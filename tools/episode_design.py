"""Episode-specific casting and set checks. The coaster reference stays unchanged."""

import json
import random
import re

from PIL import Image, ImageChops, ImageStat


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def silhouette(actor):
    return tuple(actor.get(k) for k in ("hat", "hairStyle", "outfit", "glasses"))


def others(project):
    return [p for p in project.parent.iterdir() if p.is_dir() and p != project]


def previous(project):
    for folder in others(project):
        path = folder / "cast.json"
        if path.is_file():
            yield from read(path).values()


def initialize(project):
    rng = random.Random(project.name)
    used = {silhouette(a) for a in previous(project)}
    cast = {}
    hats = ["fedora", "hardhat", "straw", "pilot", "beanie", "tophat", "bun", "long", "curly", "spiky", "pigtails", "hair"]
    outfits = ["overalls", "suit", "trench", "lab", "hoodie", "vest", "pilot", "school", "tee"]
    choices = [
        (h, o, g)
        for h in hats
        for o in outfits
        for g in (None, "round", "goggles", "aviator")
    ]
    rng.shuffle(choices)
    colors = ["#e25135", "#208276", "#4a61ac", "#a24a82", "#d79126", "#457338", "#613787", "#176387"]
    rng.shuffle(colors)
    for role in ("owner", "rival", "guest", "visitor", "kid", "fan"):
        for hat, outfit, glasses in choices:
            actor = {"outfit": outfit, "glasses": glasses}
            actor["hairStyle" if hat in hats[6:] else "hat"] = hat
            if silhouette(actor) not in used:
                break
        else:
            raise ValueError("Add new silhouettes to the design palette.")
        used.add(silhouette(actor))
        actor.update(
            top=colors.pop(),
            hair=rng.choice(["#91492c", "#37212b", "#cc8846", "#665253"]),
            hatCol=rng.choice(colors),
            pants="#36405c",
            tie="#da5941",
        )
        cast[role] = actor
    (project / "technical.js").write_text(
        "// Implement a custom 3D set for every scene before rendering. See docs/NEW-DESIGNS.md.\nexport default null\n"
    )
    (project / "cast.json").write_text(json.dumps(cast, indent=2) + "\n")
    (
        project / f"{project.name}_cast.js"
    ).write_text("""export function portrait(role,pose){
  const c=document.createElement('canvas')
  c.width=800;c.height=1600
  const g=c.getContext('2d')
  g.translate(400,1550);g.scale(2,2)
  const aliases={ride:'beam',challenge:'stern',plot:'sly',worried:'nervous'}
  if(!outfits[role]) throw new Error('Unknown actor '+role)
  rick(g,outfits[role],{weight:.82,...pose,expr:aliases[pose.expr]||pose.expr})
  return c
}
""")
    poses = (
        (project / "poses.html")
        .read_text()
        .replace("THE COASTER OWNER", "LEAD")
        .replace("THE RIVAL", "SECOND LEAD")
    )
    for name in ("poses.html", "cast.html"):
        (project / name).write_text(poses)
    comparison = project / "compare.html"
    html = comparison.read_text()
    html = re.sub(r"const ref=story.explainer.*", "const ref=null", html)
    html = html.replace(
        "story.shots[i].beat.toUpperCase()",
        "(story.shots[i].beat||'Scene '+scene).toUpperCase()",
    )
    html = html.replace(
        "story.shots[i].action.split",
        "(story.shots[i].action||story.shots[i].text).split",
    )
    comparison.write_text(html)


def check_cast(project):
    actors = read(project / "cast.json")
    if not all(role in actors for role in ("owner", "rival")):
        raise ValueError("Define both lead slots in cast.json")
    used = {silhouette(a) for a in previous(project)}
    for role, actor in actors.items():
        key = silhouette(actor)
        if key in used:
            raise ValueError(
                f"Repeated character silhouette for {role}. Change hair, outfit or eyewear."
            )
        used.add(key)


def geometry(path):
    text = re.sub(
        r"/\*.*?\*/|//[^\n]*", "", path.read_text(encoding="utf8"), flags=re.DOTALL
    )
    return re.sub(r"\s+", "", re.sub(r"(?:0x|#)[0-9a-fA-F]{6}", "COLOR", text))


def check_world(project):
    source = geometry(project / "technical.js")
    examples = [project.parents[1] / "docs/examples/perspective/technical.js"]
    examples.extend(p / "technical.js" for p in others(project))
    if (
        not source
        or "exportdefaultnull" in source
        or any(p.is_file() and geometry(p) == source for p in examples)
    ):
        raise ValueError(
            "Build a fresh 3D set in technical.js. The default park, example gallery and reused sets are blocked."
        )


def review(project, lock=False):
    from tools.check_poses import check

    current = project / "out/poses.png"
    master = project / "approved-poses.png"
    if lock:
        with Image.open(current) as im:
            image = im.convert("RGB")
        sheets = [project.parents[1] / "characters/park-poses.png"]
        sheets.extend(p / "approved-poses.png" for p in others(project))
        for row in (0, 1):
            y = row * 528 + 56
            tile = image.crop((12, y, 1428, y + 418))
            for path in sheets:
                if path.exists():
                    with Image.open(path) as old:
                        diff = ImageChops.difference(
                            tile, old.convert("RGB").crop((12, y, 1428, y + 418))
                        )
                    if sum(ImageStat.Stat(diff).mean) / 3 < 1.25:
                        raise ValueError("Repeated lead drawing from " + str(path))
        image.save(master)
    if not master.exists():
        raise ValueError(
            "Inspect out/poses.png from studio.py cast, then run studio.py lock-cast SLUG."
        )
    check(current, master)


def set_fingerprint(groups):
    """Compare static mesh geometry and placement independently of colour and camera."""
    import hashlib

    objects = []
    for group in groups:
        if group.get("cast") or group.get("motion"):
            continue
        mesh = hashlib.sha256(json.dumps(group["p"]).encode()).hexdigest()
        objects.extend(
            (mesh, tuple(round(v, 3) for v in instance[:16]))
            for instance in group["items"]
        )
    if not objects:
        raise ValueError("Build a physical background with static geometry.")
    return hashlib.sha256(json.dumps(sorted(objects)).encode()).hexdigest()


def register_sets(project, fingerprints):
    for folder in others(project):
        record = folder / "set-signatures.json"
        if record.is_file() and fingerprints.intersection(read(record)):
            raise ValueError(
                f"Repeated background geometry from {folder.name}. Redesign the set."
            )
    (project / "set-signatures.json").write_text(
        json.dumps(sorted(fingerprints), indent=2) + "\n"
    )
