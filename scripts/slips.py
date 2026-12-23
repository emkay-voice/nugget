"""The slips shown when a reader points at a link to GitHub: what the change, the repo or the person is.

    python scripts/slips.py        looks up every GitHub link in the posts -> data/slips.json

Looked up when the paper is built, so a reader's browser never asks GitHub about anything. What is
already in data/slips.json is not asked for again; a link that can't be looked up just has no slip.
Of a person it holds only the GitHub name, the name they show there, what they have on Klondike's shelf
and which of their repos the paper links to.
"""
import json
import os
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KLONDIKE = "https://raw.githubusercontent.com/emkay-voice/klondike/main/docs/skills.json"
LINK = re.compile(r"https://github\.com/([\w.-]+)(?:/([\w.-]+?)(?:/commit/([0-9a-f]{7,40}))?)?/?$")
NOT_PEOPLE = {"orgs", "topics", "features", "marketplace", "sponsors", "settings", "user-attachments"}
DONE = {"feat": "New find", "fix": "Repaired", "perf": "Faster", "docs": "Written down", "translate": "Translated"}


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "klondike-nugget"})
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"):
        ask.add_header("Authorization", f"Bearer {os.environ['GH_TOKEN']}")
    with urllib.request.urlopen(ask, timeout=60) as answer:
        return json.loads(answer.read())


def short(text, most=260):
    text = " ".join((text or "").split())
    return text if len(text) <= most else text[:most].rsplit(" ", 1)[0].rstrip(".,;:") + " …"


def commit(name, found):
    """A commit message in plain words: what was done, the title and the first paragraph that says more.
    A merge of several commits gets no paragraph: a later one may have undone what the first one tells."""
    title, _, body = found["commit"]["message"].partition("\n")
    m = re.match(r"(\w+)(?:\([^)]*\))?!?:\s*(.*)", title)
    kind, says = (DONE.get(m[1].lower(), "Changed"), m[2]) if m else ("Changed", title)
    says = re.sub(r"\s*\(#\d+\)$", "", says)
    if len(re.findall(r"^\* ", body, re.M)) > 1:
        body = ""
    more = next((p for p in re.split(r"\n\s*\n", body.strip())
                 if p.strip() and not re.match(r"\s*([*#-]|co-authored-by|signed-off-by|https?:|companion to)", p, re.I)), "")
    return {"kind": "commit", "done": kind, "title": says if re.match(r"\S*[_.\d]", says) else says[:1].upper() + says[1:], "text": short(more), "repo": name,
            "date": found["commit"]["committer"]["date"][:10], "sha": found["sha"][:7]}


def repo(name, entry, found):
    entry = entry or {}
    return {"kind": "repo", "title": entry.get("name") or found["name"], "repo": name,
            "text": short(entry.get("description") or found.get("description")),
            "type": entry.get("component_type") or "", "languages": len(entry.get("languages") or []),
            "license": entry.get("license") or (found.get("license") or {}).get("spdx_id") or "",
            "since": found["created_at"][:4]}


def person(login, shelf, found, links=()):
    own = sorted((e for e in shelf.values() if e["author"].lower() == login.lower()),
                 key=lambda e: e.get("last_updated") or "", reverse=True)
    here = {m[2] for m in map(LINK.match, links) if m and m[2] and m[1].lower() == login.lower()}
    return {"kind": "person", "title": found.get("name") or found["login"], "login": found["login"],
            "group": found.get("type") == "Organization", "count": len(own), "shelf": [e["name"] for e in own[:4]],
            "here": sorted(here)}


def look_up(link, shelf, ask=get, links=()):
    owner, name, sha = LINK.match(link).groups()
    if not name:
        return None if owner.lower() in NOT_PEOPLE else person(owner, shelf, ask(f"https://api.github.com/users/{owner}"), links)
    full = f"{owner}/{name}"
    if sha:
        return commit(full, ask(f"https://api.github.com/repos/{full}/commits/{sha}"))
    return repo(full, shelf.get(full.lower()), ask(f"https://api.github.com/repos/{full}"))


def main():
    path = ROOT / "data/slips.json"
    known = json.loads(path.read_text()) if path.exists() else {}
    text = "".join(p.read_text() for d in ("_posts", "queue", "_drafts") for p in sorted((ROOT / d).glob("*.md")))
    links = {u for u in re.findall(r"\]\((https://github\.com/[^\s)#?]+)\)", text) if LINK.match(u)}
    new = sorted(u for u in links if u not in known or known[u]["kind"] == "person")
    shelf = {"/".join(e["source"].split("/")[3:5]).lower(): e for e in get(KLONDIKE)} if new else {}
    for link in new:
        try:
            slip = look_up(link, shelf, links=links)
        except (OSError, KeyError, ValueError) as why:
            print("no slip:", link, why)
            continue
        if slip:
            known[link] = slip
    path.write_text(json.dumps({k: known[k] for k in sorted(known) if k in links}, indent=1, ensure_ascii=False) + "\n")
    print(len(new), "looked up")


if __name__ == "__main__":
    main()
