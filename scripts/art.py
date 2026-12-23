"""Pictures for an issue, copied from the repos it writes about.

    python scripts/art.py owner/repo ...                 the repo's icon, as Klondike found it
    python scripts/art.py owner/repo:docs/screen.png ... that picture from the repo

Only from repos with an open license, and always a copy: the paper must look the same when a repo has
moved on. Prints the Markdown to paste, with the credit. Icons land in images/icons/ and are shown
small beside the text; other pictures in images/art/.
"""
import io
import json
import sys
import urllib.request
from pathlib import Path

from PIL import Image

KLONDIKE = "https://raw.githubusercontent.com/emkay-voice/klondike/main/docs/skills.json"
CLOSED = {None, "", "NOASSERTION"}     # no license, or one GitHub does not know: ask first


def get(url):
    with urllib.request.urlopen(url, timeout=60) as answer:
        return answer.read()


def save(data, path, side):
    """A picture at most `side` pixels wide and high. SVG is kept as it is."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if data.lstrip()[:5] in (b"<?xml", b"<svg ") or b"<svg" in data[:600]:
        path = path.with_suffix(".svg")
        path.write_bytes(data)
        return path
    picture = Image.open(io.BytesIO(data)).convert("RGBA")
    picture.thumbnail((side, side))
    path = path.with_suffix(".png" if side < 400 or picture.getextrema()[3][0] < 255 else ".jpg")
    (picture if path.suffix == ".png" else picture.convert("RGB")).save(path, optimize=True, quality=85)
    return path


def take(wish, shelf, root=Path(".")):
    name, _, inside = wish.partition(":")
    entry = shelf.get(name.lower())
    if not entry:
        return f"{name}: not in Klondike"
    if entry["license"] in CLOSED:
        return f"{name}: no clear license, so ask before using its pictures"
    slug = name.split("/")[1].lower()
    if inside:
        path = save(get(f"https://raw.githubusercontent.com/{name}/HEAD/{inside}"), root / "images/art" / f"{slug}-{Path(inside).stem}", 1200)
        return f"![WHAT IT SHOWS]({path.relative_to(root)})\n\n*Picture: [{name}]({entry['source']}), {entry['license']}*"
    if not entry["icon"]:
        return f"{name}: has no icon"
    if f"githubusercontent.com/{name}/".lower() not in entry["icon"].lower():
        return f"{name}: its icon comes from somewhere else ({entry['icon']}), with a license of its own"
    path = save(get(entry["icon"]), root / "images/icons" / slug, 192)
    return f"![]({path.relative_to(root)})"


if __name__ == "__main__":
    shelf = {"/".join(e["source"].split("/")[3:5]).lower(): e for e in json.loads(get(KLONDIKE))}
    for wish in sys.argv[1:]:
        print(take(wish, shelf), "\n")
