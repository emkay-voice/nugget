"""Makes a draft a post, dated today.

    python scripts/print_draft.py issue-2 [channels.json]

The channels are kept beside it, so the assay office in an old issue stays as it was.
"""
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def print_draft(name, channels=None, root=Path("."), today=None):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name):
        raise SystemExit(f"Not a draft's name: {name}")
    today = today or datetime.now(timezone.utc).date().isoformat()
    draft = root / "_drafts" / f"{name}.md"
    _, front, body = draft.read_text().split("---\n", 2)
    front = re.sub(r"^date:.*\n", "", front, flags=re.M) + f"date: {today}\n"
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
