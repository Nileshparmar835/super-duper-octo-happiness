"""Episode-specific casting and set checks. The coaster reference stays unchanged."""

import json
import random
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageStat


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def silhouette(actor):
    if actor.get("design"):
        return ("custom", actor["design"])
    # Compare what the reference painter will actually draw.
    cut = actor.get('cut') or {'hoodie':'hoodie','suit':'suit','school':'suit'}.get(actor.get('outfit'),'bib')
    hair = actor.get('hairStyle')
    if hair not in ('sweep','cap','tuft','bun','brim','beanie'):
        hair = 'cap' if actor.get('hat') else ('tuft' if hair=='spiky' else 'sweep')
    return cut, hair, bool(actor.get('glasses'))


def others(project):
    return [p for p in project.parent.iterdir() if p.is_dir() and p != project]


def previous(project):
    for folder in others(project):
        path = folder / "cast.json"
        if path.is_file():
            yield from read(path).values()


def make_cast(project, roles):
    path = project / "cast.json"
    existing = read(path) if path.exists() else {}

    rng = random.Random(project.name)
    used = {silhouette(a) for a in previous(project)}
    cast = {r: existing[r] for r in roles if r in existing}
    used.update(silhouette(a) for a in cast.values())
    choices = [(hair, outfit, glasses)
               for hair in ("cap","sweep","tuft","bun","brim","beanie")
               for outfit in ("overalls","hoodie","suit")
               for glasses in (None,"round")]
    rng.shuffle(choices)
    colors = [
        "#e25135",
        "#208276",
        "#4a61ac",
        "#a24a82",
        "#d79126",
        "#457338",
        "#613787",
        "#176387",
    ]
    rng.shuffle(colors)
    for role in roles:
        if role in cast:
            continue
        for hat, outfit, glasses in choices:
            actor = {"outfit": outfit, "glasses": glasses}
            actor["hairStyle"] = hat
            if silhouette(actor) not in used:
                break
        else:
            raise ValueError("Add new silhouettes to the design palette.")
        actor.update(
            top=colors[len(cast) % len(colors)],
            hair=rng.choice(["#91492c", "#37212b", "#cc8846", "#665253"]),
            hatCol=colors[(len(cast)+1) % len(colors)],
            pants="#36405c",
            tie="#da5941",
        )
        used.add(silhouette(actor))
        cast[role] = actor
    return {role: cast[role] for role in roles}


def initialize(project):
    cast = {}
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
  if(!Object.hasOwn(outfits,role)) throw new Error('Unknown actor '+role)
  if(outfits[role].design){
    // Add script-specific drawing functions above portrait and register them here.
    const drawings = {}
    const draw=drawings[outfits[role].design]
    if(typeof draw!=='function') throw new Error('Implement custom drawing for '+role)
    draw(g,pose,outfits[role])
    return c
  }
  const a=outfits[role]
  const shade=(h,k)=>'#'+h.slice(1).match(/../g).map(v=>Math.min(255,Math.round(parseInt(v,16)*k)).toString(16).padStart(2,'0')).join('')
  const palette=h=>[shade(h,.77),h,shade(h,.62)]
  const cut=a.cut||(['suit','school'].includes(a.outfit)?'suit':a.outfit==='hoodie'?'hoodie':'bib')
  const hairStyle=['tuft','sweep','cap','bun','brim','beanie'].includes(a.hairStyle)?a.hairStyle:a.hat?'cap':a.hairStyle==='spiky'?'tuft':'sweep'
  parkLead(g,role,{...pose,expr:aliases[pose.expr]||pose.expr},{
    ...a,cut,hairStyle,fabric:a.fabric||palette(a.top||'#ffbd2d'),
    trim:a.trim||shade(a.top||'#ffbd2d',.64),cap:a.cap||palette(a.hatCol||'#ef4332')
  })
  return c
}
""")
    poses = Path(__file__).with_name("role_sheet.html").read_text(encoding="utf8")
    for name in ("poses.html", "cast.html"):
        (project / name).write_text(poses, encoding="utf8")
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


def check_painter(project):
    actors = read(project / "cast.json")
    if not any(not a.get("design") for a in actors.values()):
        return
    src = (project / f"{project.name}_cast.js").read_text(encoding="utf8")
    src = re.sub(r"/\*.*?\*/|//[^\n]*", "", src, flags=re.S)
    if re.search(r"\brick\s*\(", src) or not re.search(r"\bparkLead\s*\(", src):
        raise ValueError("This portrait file uses the legacy painter. Port its human roles to parkLead and review the new pose sheet.")


def compare_leads(project):
    reference = project.parents[1] / 'characters' / 'park-poses.png'
    with Image.open(reference) as ref, Image.open(project / 'out' / 'poses.png') as poses:
        board = Image.new('RGB',(max(ref.width,poses.width),ref.height+poses.height),'#111827')
        board.paste(ref,(0,0))
        board.paste(poses,(0,ref.height))
        board.save(project / 'out' / 'style-comparison.jpg',quality=94)


def check_cast(project):
    actors = read(project / "cast.json")
    if not isinstance(actors, dict):
        raise TypeError("cast.json must map roles to designs")
    story = read(project / "story.json") if (project / "story.json").exists() else {}
    if "lead_roles" in story and set(story["lead_roles"]) != set(actors):
        raise ValueError("Match cast.json to the roles in episode.json and recompile.")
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
    roles = list(read(project / "cast.json"))
    if not roles:
        print("No portrait roles. Review the world sheet instead.")
        return
    current = project / "out/poses.png"
    master = project / "approved-poses.png"

    def tiles(path):
        with Image.open(path) as im:
            if im.width != 1440 or im.height % 528:
                raise ValueError(f"Invalid pose sheet {path}")
            for y in range(56, im.height, 528):
                yield im.crop((12, y, 1428, y + 418)).convert("RGB")

    def difference(a, b):
        return sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) / 3

    rows = list(tiles(current))
    if len(rows) != len(roles):
        raise ValueError("Pose sheet must show every script role")
    if lock:
        for i, row in enumerate(rows):
            if any(difference(row, other) < 1.25 for other in rows[:i]):
                raise ValueError("Repeated character drawing for " + roles[i])
        sheets = [project.parents[1] / "characters/park-poses.png"]
        sheets.extend(p / "approved-poses.png" for p in others(project))
        for path in sheets:
            if path.exists() and any(
                difference(row, old) < 1.25 for old in tiles(path) for row in rows
            ):
                raise ValueError("Repeated character drawing from " + str(path))
        master.write_bytes(current.read_bytes())
    if not master.exists():
        raise ValueError("Inspect out/poses.png then run studio.py lock-cast SLUG.")
    baseline = list(tiles(master))
    if len(baseline) != len(rows):
        raise ValueError("Cast size changed. Review and lock again.")
    for role, row, old in zip(roles, rows, baseline):
        for i in range(6):
            x = i * 238
            box = (x, 0, x + 226, 418)
            if difference(row.crop(box), old.crop(box)) > 1.25:
                raise ValueError(
                    f"Changed drawing for {role}, pose {i + 1}. Review before relocking."
                )
    print("Verified", len(rows) * 6, "poses for", roles)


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
