"""An approved submission issue becomes a post. Reads the event file GitHub
gives the workflow, so the text is the one the editor approved, and never
passes through a shell."""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LABELS = {"kind": "What is it?", "headline": "Headline", "summary": "In one or two sentences",
          "byline": "Name to print", "ai": "Help from AI", "terms": "Before you send",
          "text": "Your text"}
KINDS = {"Guest post": "guest", "Letter to the editor": "letter", "Editorial": "editorial"}


PICTURE = re.compile(r"https://github\.com/user-attachments/assets/[\w-]+")
KNOWN = {b"\x89PNG": "png", b"\xff\xd8\xff": "jpg", b"GIF8": "gif", b"RIFF": "webp"}
BIG = 8 * 1024 * 1024


class Refused(Exception):
    """Said back to the editor in the issue."""


def fields(body):
    """The form's answers. The text comes last, so its own ### headings stay in it."""
    body, out, at = body.replace("\r\n", "\n"), {}, 0
    keys = list(LABELS)
    for n, key in enumerate(keys):
        head = re.compile(rf"^### {re.escape(LABELS[key])}[ ]*$", re.M).search(body, at)
        if not head:
            raise Refused(f"The part “{LABELS[key]}” is missing. Was the form changed by hand?")
        at = head.end()
        end = None
        if n + 1 < len(keys):
            end = re.compile(rf"^### {re.escape(LABELS[keys[n + 1]])}[ ]*$", re.M).search(body, at)
        value = body[at:end.start() if end else None].strip()
        out[key] = "" if value == "_No response_" else value
    return out


def post(event, today):
    issue, f = event["issue"], fields(event["issue"]["body"] or "")
    kind = KINDS.get(f["kind"])
    if not kind:
        raise Refused("I do not know that kind of post.")
    if kind == "editorial" and issue["author_association"] not in ("OWNER", "MEMBER", "COLLABORATOR"):
        raise Refused("Editorials are for the paper's editors. Change it to Guest post, "
                      "then take the label off and put it on again.")
    for key in ("headline", "summary", "text"):
        if not f[key]:
            raise Refused(f"“{LABELS[key]}” is empty.")
    if len(re.findall(r"^- \[[xX]\] ", f["terms"], re.M)) < 2:
        raise Refused("Both boxes under “Before you send” must be ticked.")
    user = issue["user"]["login"]
    line = lambda s: " ".join(s.split())
    head = {"title": line(f["headline"]), "excerpt": line(f["summary"]), "date": today, "kind": kind,
            "author": {"name": line(f["byline"]) or user, "url": f"https://github.com/{user}",
                       "picture": f"https://github.com/{user}.png"},
            "issue": issue["number"]}
    if f["ai"]:
        head["ai"] = line(f["ai"])
    front = "\n".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in head.items())  # JSON is YAML
    slug = re.sub(r"[^a-z0-9]+", "-", head["title"].lower()).strip("-")[:60].strip("-") or "post"
    return f"{today}-{issue['number']}-{slug}.md", f"---\n{front}\n---\n\n{f['text']}\n"


def fetch(url):
    with urllib.request.urlopen(url, timeout=60) as answer:
        return answer.read(BIG + 1)


def pictures(text, number, get=fetch):
    """The pictures dropped in the issue, copied into images/<number>/ so the paper owns what it shows."""
    for n, url in enumerate(dict.fromkeys(PICTURE.findall(text)), 1):
        try:
            data = get(url)
        except OSError as why:
            raise Refused(f"I could not fetch picture {n} ({why}). Try the label once more.")
        kind = next((k for head, k in KNOWN.items() if data.startswith(head)), None)
        if not kind or len(data) > BIG:
            raise Refused(f"Picture {n} must be PNG, JPEG, GIF or WebP, and at most 8 MB.")
        path = Path(f"images/{number}/{n}.{kind}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        text = re.sub(re.escape(url) + r"(?![\w-])", str(path), text)
    return text


def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    now = event["label"]["name"] == "publish now"
    try:
        name, text = post(event, datetime.now(timezone.utc).date().isoformat())
        text = pictures(text, event["issue"]["number"])
    except Refused as why:
        say, ok = f"Not taken in yet. {why}", False
    else:
        # one file per issue, wherever it was before: approving again takes the newer text
        for old in [*Path("queue").glob(f"*-{event['issue']['number']}-*.md"),
                    *Path("_posts").glob(f"????-??-??-{event['issue']['number']}-*.md")]:
            old.unlink()
        folder = Path("_posts" if now else "queue")
        folder.mkdir(exist_ok=True)
        (folder / name).write_text(text)
        say = ("Printed. It is on the site in a few minutes. Thank you!" if now else
               "Taken in for the next issue. Thank you! If you change the text here, "
               "the editor has to approve it again.")
        ok = True
    Path("say.txt").write_text(say)
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"ok={'true' if ok else 'false'}\n")


if __name__ == "__main__":
    sys.exit(main())
