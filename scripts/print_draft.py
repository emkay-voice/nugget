"""Makes a draft a post, dated today. Its top line then says when it came out and how far the news goes.

    python scripts/print_draft.py issue-2 [channels.json]

The channels are kept beside it, so the assay office in an old issue stays as it was.
"""
import re
import shutil
import sys
from datetime import date, datetime, timezone
from pathlib import Path


def span(today, until):
    """A draft can wait for days, so the two are not always the same."""
    out, stop = date.fromisoformat(today), date.fromisoformat(until)
    return f"{out.day} {out:%B %Y}" + (f", with news up to {stop.day} {stop:%B}" if stop < out else "")


def print_draft(name, channels=None, root=Path("."), today=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise SystemExit(f"Not a draft's name: {name}")
    today = today or datetime.now(timezone.utc).date().isoformat()
    draft = root / "_drafts" / f"{name}.md"
    _, front, body = draft.read_text().split("---\n", 2)
    front = re.sub(r"^date:.*\n", "", front, flags=re.M) + f"date: {today}\n"
    until = re.search(r"^news_until: *[\"']?(\d{4}-\d\d-\d\d)", front, flags=re.M)
    if until:
        front = re.sub(r"^week:.*\n", "", front, flags=re.M) + f"week: {span(today, until[1])}\n"
    post = root / "_posts" / f"{today}-{name}.md"
    post.write_text(f"---\n{front}---\n{body}")
    draft.unlink()
    kept = root / "data" / f"proof-{name}.json"
    if kept.exists():
        kept.rename(root / "data" / f"{post.stem}.json")
    elif channels:
        shutil.copy(channels, root / "data" / f"{post.stem}.json")
    return post


if __name__ == "__main__":
    print(print_draft(*sys.argv[1:3]))
