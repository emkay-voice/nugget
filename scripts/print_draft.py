"""Makes a draft a post, dated today. Its top line then says when it came out and how far the news goes.

    python scripts/print_draft.py issue-2 [channels.json]      prints the post's path, and on the next line the issues of its stories

The channels are kept beside it, so the assay office in an old issue stays as it was. The stories' texts are copied into the
post, so what is printed stays as it was, and their files go: their issues are closed by .github/workflows/proof.yml.
"""
import json
import re
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import stories


def span(today, until):
    """A draft can wait for days, so the two are not always the same."""
    out, stop = date.fromisoformat(today), date.fromisoformat(until)
    return f"{out.day} {out:%B %Y}" + (f", with news up to {stop.day} {stop:%B}" if stop < out else "")


def print_draft(name, channels=None, root=Path("."), today=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise SystemExit(f"Not a draft's name: {name}")
    today = today or datetime.now(timezone.utc).date().isoformat()
    draft = root / "_drafts" / f"{name}.md"
    text = draft.read_text()
    told = stories.spots(text)
    _, front, body = stories.compose(text, root).split("---\n", 2)
    if told:
        front += f"stories: {json.dumps([int(n) if n.isdigit() else n for n in told])}\n"
    front = re.sub(r"^date:.*\n", "", front, flags=re.M) + f"date: {today}\n"
    until = re.search(r"^news_until: *[\"']?(\d{4}-\d\d-\d\d)", front, flags=re.M)
    if until:
        front = re.sub(r"^week:.*\n", "", front, flags=re.M) + f"week: {span(today, until[1])}\n"
    post = root / "_posts" / f"{today}-{name}.md"
    post.write_text(f"---\n{front}---\n{body}")
    draft.unlink()
    for story in told:
        (root / "stories" / f"{story}.md").unlink(missing_ok=True)
    kept = root / "data" / f"proof-{name}.json"
    if kept.exists():
        kept.rename(root / "data" / f"{post.stem}.json")
    elif channels:
        shutil.copy(channels, root / "data" / f"{post.stem}.json")
    return post


if __name__ == "__main__":
    post = print_draft(*sys.argv[1:3])
    print(post)
    print(*(n for n in stories.front(post.read_text()).get("stories") or [] if str(n).isdigit()))
