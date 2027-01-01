"""Gathers what is new since the last issue, without any AI.

    python scripts/collect.py channels.json [--since 2026-12-01] > material.json

From Klondike: repositories started since then, and owners not seen before (data/owners.json). From GitHub:
the commits of every repository that is not ours, without the ones nobody would notice. While a draft waits, only what came after it was written, to be added to it.
"""
import argparse
import base64
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import yaml

import stories
from slips import KLONDIKE, get

ROOT = Path(__file__).resolve().parent.parent
OURS = {"emkay-voice", "andlo"}
SURE = "OpenVoiceOS/"      # their own, also when it is only texts, such as the specifications
API = "https://api.github.com/repos/"
NOISE = re.compile(r"(ci|chore|docs?|tests?|refactor|style|build|deps|i18n|bump|release|merge|revert|translations?|translate|lint|typo|wip)\b"
                   r"|(update|increment|automatic|auto|new)[ -]?(changelog|version|readme|translations?|badge|coverage)|update dependency"
                   r"|gitlocalize|\d+\.\d+|update \S+\.(md|json|ya?ml|txt)$|initial commit", re.I)
MOST = 25      # commits taken from one repository
# what only code that works with OpenVoiceOS has in it; the bare name is not enough, as anybody can write that
USES = re.compile(r"\bovos[-_.]\w+|\bopenvoiceos/\w|\bhivemind[-_]\w+|\bjarbas[-_]\w+|\bmycroft[-_.](?!ai\b)\w+|\bneon[-_](utils|core|skill|minerva)|:8181\b", re.I)
CODE = re.compile(r"\.(py|toml|cfg|ya?ml|js|mjs|ts|go|rs|c|cc|cpp|h|java|kt|cs|sh|nix|qml|dart|service)$|(^|/)(requirements[^/]*\.txt|package\.json|skill\.json|go\.mod|(Docker|Container|Make)file[^/]*)$|\.(intent|voc|dialog)$", re.I)
FIRST = re.compile(r"(^|/)(pyproject\.toml|setup\.(py|cfg)|requirements[^/]*\.txt|package\.json|skill\.json|go\.mod|Cargo\.toml|__init__\.py|[^/]*(compose[^/]*\.ya?ml|file))$", re.I)
NOT_IT = re.compile(r"[^.\n]*\b(?:not affiliated|independent project|no connection|not derived|alternative to|unaffiliated)\b[^.\n]*", re.I)
NAMED = re.compile(r"ovos|openvoiceos|mycroft|hivemind", re.I)
SPECS = "OpenVoiceOS/architecture"
FILES = 40     # files looked into: first those named after OpenVoiceOS, then those that say what a project needs


def news(message):
    """True when a commit may be something a user notices."""
    title = message.split("\n")[0].strip()
    if "[skip ci]" in message or "[upptime]" in message:
        return False
    return bool(title) and ("BREAKING CHANGE" in message or bool(re.match(r"\w+(\([^)]*\))?!:", title)) or not NOISE.match(title))


def text(root=ROOT):
    return "".join(p.read_text() for d in ("_posts", "_drafts", "stories") for p in sorted((root / d).glob("*.md")))


def front(path):
    return yaml.safe_load(path.read_text().split("---\n", 2)[1]) or {}


def last(root=ROOT):
    """The day the news of the last printed issue stopped, and the day it was printed."""
    found = [front(p) for p in (root / "_posts").glob("*.md")]
    found = [f for f in found if f.get("kind") == "issue"]
    return (max((str(f.get("news_until") or f["date"]) for f in found), default="2026-12-01"),
            max((str(f["date"]) for f in found), default="2026-12-01"))


def waiting(root=ROOT):
    """The draft that has its news and waits to be printed, or None."""
    return next((p for p in sorted((root / "_drafts").glob("issue-*.md")) if "\n## Pay dirt" in p.read_text()), None)


def readme(repo, ask=get):
    try:
        return base64.b64decode(ask(f"{API}{repo}/readme")["content"]).decode("utf-8", "replace")
    except (OSError, KeyError, ValueError):
        return ""


def doubt(repo, ask=get):
    """Why a new repository may not be about OpenVoiceOS at all, or "" when its code shows that it is.

    A name, a topic or a README can say OpenVoiceOS without the code having anything to do with it."""
    try:
        tree = ask(f"{API}{repo}/git/trees/HEAD?recursive=1")["tree"]
    except (OSError, KeyError, ValueError):
        return "its files could not be read"
    paths = sorted((f["path"] for f in tree if f.get("type") == "blob" and CODE.search(f["path"])),
                   key=lambda p: (not NAMED.search(p), not FIRST.search(p), p.count("/"), p))
    own, unread = re.compile(re.escape(repo) + "|" + re.escape(repo.split("/")[1]), re.I), 0
    for path in paths[:FILES]:
        try:
            inside = base64.b64decode(ask(f"{API}{repo}/contents/{quote(path)}")["content"]).decode("utf-8", "replace")
        except (OSError, KeyError, ValueError):
            unread += 1
            continue
        if USES.search(own.sub("", inside)):
            return ""
    looked = min(len(paths), FILES) - unread
    why = f"nothing from OpenVoiceOS in the {looked} of its {len(paths)} code files looked into"
    says = NOT_IT.search(readme(repo, ask))
    return why + (f'; its README says: "{" ".join(says[0].split())[:200]}"' if says else "")


def commits(entry, since, told, alpha, ask=get):
    repo = "/".join(entry["source"].split("/")[3:5])
    try:
        found = ask(f"{API}{repo}/commits?since={since}T00:00:00Z&per_page=100")
    except (OSError, ValueError) as why:
        print("not read:", repo, why, file=sys.stderr)
        return []
    return [{"repo": repo, "sha": c["sha"][:7], "date": c["commit"]["committer"]["date"][:10], "message": c["commit"]["message"][:4000],
             "about": (entry.get("description") or "")[:200], "alpha": (entry.get("package_name") or "").lower() in alpha}
            for c in found if c["sha"][:7] not in told and news(c["commit"]["message"])][:MOST]


def specs(since, told, ask=get):
    """What moved in OpenVoiceOS' specifications: merged changes, and open proposals that are new or changed. They can be news too."""
    merged = commits({"source": f"https://github.com/{SPECS}", "description": "the specifications of OpenVoiceOS; every one is a draft"}, since, told, set(), ask)
    try:
        found = ask(f"{API}{SPECS}/pulls?state=open&sort=updated&direction=desc&per_page=50")
    except (OSError, ValueError) as why:
        print("not read:", SPECS, why, file=sys.stderr)
        found = []
    proposed = [{"repo": SPECS, "sha": "", "kind": "proposal", "number": p["number"], "url": p["html_url"], "date": p["updated_at"][:10], "alpha": False,
                 "about": "a proposal to the specifications of OpenVoiceOS: an open pull request, not decided",
                 "message": f"PROPOSAL, not decided: {p['title']}\n\n{(p.get('body') or '')[:1500]}"}
                for p in found if p["updated_at"][:10] >= since and p["html_url"] not in told]
    return merged + proposed


def tips(ask=get):
    """Repositories from the ideas that have a story: they are not held back as maybe not about OpenVoiceOS."""
    try:
        found = ask(f"{API}emkay-voice/nugget/issues?state=open&labels=drafted")
    except (OSError, ValueError):
        return []
    return [m[1] for i in found for m in [re.search(r"https://github\.com/([\w.-]+/[\w.-]+)", i.get("body") or "")] if m]


def collect(channels, since=None, root=ROOT, ask=get, today=None):
    today = today or datetime.now(timezone.utc).date().isoformat()
    until, printed = last(root)
    draft = waiting(root)      # that one only needs what came after it was written
    stops = str(front(draft).get("news_until") or until) if draft else until
    begins = str(front(draft).get("news_from") or until) if draft else since or until
    since, told = since or stops, text(root)
    shelf = ask(KLONDIKE)
    name = lambda e: "/".join(e["source"].split("/")[3:5])
    others = [e for e in shelf if e["author"] not in OURS and not e.get("archived")]
    alpha = set(channels["channels"]["alpha"].get("names") or [])
    active = [e for e in others if (e.get("pushed_at") or "")[:10] >= since]
    with ThreadPoolExecutor(8) as pool:
        found = [c for some in pool.map(lambda e: commits(e, since, told, alpha, ask), active) for c in some]
    found = [c for c in found if c["repo"] != SPECS] + specs(since, told, ask)
    fresh = [e for e in shelf if (e.get("repo_created_at") or "")[:10] >= begins]
    seen = set(json.loads((root / "data/owners.json").read_text()))
    small = lambda e: {"repo": name(e), "owner": e["author"], "name": e["name"], "type": e.get("component_type") or "", "about": e.get("description") or "",
                       "examples": (e.get("examples") or [])[:4], "languages": len(e.get("languages") or []), "license": e.get("license") or "none"}
    asked = tips(ask)          # a story Andreas has had written is taken without the question
    strange = {name(e) for e in fresh if e["author"] not in OURS} | {name(e) for e in others if e["author"] not in seen}
    held = {repo: why for repo in sorted(strange - set(asked)) if not repo.startswith(SURE) and (why := doubt(repo, ask))}
    active, found = [e for e in active if name(e) not in held], [c for c in found if c["repo"] not in held]
    new = [{**small(e), "readme": readme(name(e), ask)[:4000]} for e in fresh if e["author"] not in OURS and name(e) not in held]
    camp = {}
    for e in others:
        if e["author"] not in seen and name(e) not in held:
            camp.setdefault(e["author"], []).append(small(e))
    # the text of the last two issues, and of what waits, so that nothing is told twice
    before = [p.read_text() for p in [*sorted((root / "_posts").glob("*-issue-*.md"))[-2:], *sorted((root / "_drafts").glob("*.md")), *sorted((root / "stories").glob("*.md"))]]
    before = re.sub(r"\[[^\]]*\]\([^)]*\)", "", "\n".join(before))
    return {"since": since, "begins": begins, "until": today, "printed": printed, "told": before, "commits": [{"id": f"c{i}", **c} for i, c in enumerate(found, 1)],
            "read": len(active), "ours_new": sum(e["author"] in OURS for e in fresh), "claims": new, "camp": camp, "held": held, "board": stories.board(ask, root),
            "stakes": [small(e) for e in active if e.get("description") and f"github.com/{name(e)}" not in told],
            # somebody whose every repository is held back is still new the day they make something for OpenVoiceOS
            "owners": sorted(seen | {e["author"] for e in shelf if name(e) not in held})}


if __name__ == "__main__":
    want = argparse.ArgumentParser()
    want.add_argument("channels")
    want.add_argument("--since")
    given = want.parse_args()
    print(json.dumps(collect(json.loads(Path(given.channels).read_text()), given.since or None), indent=1, ensure_ascii=False))
