import json, shutil, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import collect, writer
from build import build, load

ALPHA = {"channels": {"alpha": {"packages": 10, "core": "", "last": "", "moved": [{"package": "a", "from": ">=1", "to": ">=2", "big": True}], "added": [], "removed": []}}, "from": "2027-01-01", "to": "2027-01-08"}

@pytest.fixture
def root(tmp_path):
    for d in ("_posts", "_drafts", "queue", "data"): (tmp_path / d).mkdir()
    (tmp_path / "_posts/2026-12-23-issue-1.md").write_text("---\ntitle: a\ndate: 2026-12-23\nkind: issue\n---\n\nx [c](https://github.com/o/r/commit/abcdef1)\n")
    return tmp_path

def material(n=6):
    commits = [{"id": f"c{i}", "repo": f"o/r{i}", "sha": f"000000{i}", "date": "2027-01-02", "message": f"feat: thing {i}\n\nport 80{i}", "about": "", "alpha": True} for i in range(1, n + 1)]
    return {"since": "2026-12-23", "begins": "2026-12-23", "until": "2027-01-08", "printed": "2026-12-23", "commits": commits, "read": n, "ours_new": 2, "claims": [], "camp": {"newbie": [{"repo": "newbie/x"}]},
            "tips": [], "told": "Old news", "stakes": [{"repo": "o/r1", "about": "x"}], "owners": ["o"]}

def fake(text="It uses port 80{n}.", lead_big=False, notice=4):
    """Claude, played by a script: answers each of the three questions."""
    def ask(task, schema):
        fields = schema["properties"]
        if "items" in fields:
            ids = [f"c{i}" for i in range(1, 9) if f'<source id="c{i}">' in task]
            return {"items": [{"ids": [i], "why": "", "notice": notice} for i in ids[1:]] + [{"ids": ["c99"], "why": "", "notice": 5}], "lead_ids": ids[:1], "lead_big": lead_big, "stake": "o/r1"}
        keys = [k for k in ("lead", "stake", "w1", *(f"n{i}" for i in range(1, 9))) if f'<source id="{k}">' in task]
        body = lambda k: text.format(n=int(k[1:]) + 1) if k[0] == "n" else "Good news."
        return {"pieces": [{"key": k, "headline": f"Head {'w' if k == 'w1' else ''}", "text": body(k), "drawing": "lamp" if k in ("n1", "n2") else "no-such", "keep": True, "problems": ""} for k in keys]}
    return ask

look = lambda url: {"files": []} if "/commits/" in url else {}

def test_news():
    assert collect.news("feat: a") and collect.news("Fix the clock") and collect.news("chore!: drop python 3.10")
    assert not any(map(collect.news, ("chore: a", "Update Changelog", "Increment Version to 1.2.3", "docs(x): y", "Merge pull request #1", "1.2.3", "", "x is down [skip ci] [upptime]")))

def test_a_new_issue(root):
    files = {}
    name, draft, _ = writer.issue(material(), ALPHA, root, fake(), look, files=files)
    assert name == "issue-2" and draft.count("### ") == 7 and "https://github.com/o/r2/commit/0000002" in draft and "c99" not in draft
    assert draft.startswith('---\ndate:') and "{{story issue-2-lead}}\n\n## Pay dirt" in draft and "{{story issue-2-stake}}" in draft      # the lead and the stake are stories
    assert "0000001" in files["stories/issue-2-lead.md"] and files["stories/issue-2-stake.md"].startswith("### Head\nkind: stake\n")
    assert draft.count("(art/lamp.svg)") + files["stories/issue-2-lead.md"].count("(art/lamp.svg)") == 1 and draft.count("images/photos/") == 1
    (root / "stories").mkdir()
    for path, text in files.items(): (root / path).write_text(text)
    (root / "_drafts/issue-2.md").write_text(draft)
    assert "washing-gold" in draft and "washing-gold" not in writer.album(root)      # the next one gets another photo
    post = load(root / "_drafts/issue-2.md")
    assert post["number"] == "Issue 2" and post["title"] == "Head" and post["pan"]["bright"] == 1 and "## New in camp" in draft and "2 repositories started" in draft
    assert "## Stake of the week: Head" in post["body"] and "{{story" not in post["body"]
    again, more, _ = writer.issue(material(3), ALPHA, root, fake(), look)          # the latest is added to a draft that waits
    assert again == "issue-2" and more.count("### ") == draft.count("### ") + 2 and more.count("## Pay dirt") == 1
    assert more.split("### ")[1] == draft.split("### ")[1] and more.index("0000003") < more.index("## The assay office")
    assert writer.issue(material(3), ALPHA, root, fake(notice=2), look)[0] is None
    for d in ("static",): shutil.copytree(ROOT / d, root / d)
    for f in ("site.yaml", "icon.png"): shutil.copy(ROOT / f, root)
    build(root, {**ALPHA, "channels": {**ALPHA["channels"]}})
    assert "Pay dirt" in (page := (root / "_site/proof-issue-2.html").read_text()) and '<figure class="photo">' in page and "La Roche, Seattle" in page
    assert (root / "_site/this-issue.html").read_text().count("Stake of the week") == 1 and "noindex" in (root / "_site/this-issue.html").read_text()


def test_fills_a_draft_without_touching_the_rest(root):
    (root / "_drafts/issue-2.md").write_text("---\ntitle: T\ndate: 2026-12-23\nkind: issue\nweek: In the making\n---\n\nMy lead.\n\n## Stake of the week: s\n\nMine.\n\n## Old diggers, write home\n\nYours.\n")
    name, draft, _ = writer.issue(material(), ALPHA, root, fake(), look)
    heads = [l for l in draft.splitlines() if l.startswith("## ")]
    assert name == "issue-2" and heads == ["## Pay dirt", "## The assay office", "## Stake of the week: s", "## New claims", "## New in camp", "## Old diggers, write home"]
    assert "My lead." in draft and "Mine." in draft and "Yours." in draft and "In the making" not in draft

def test_too_little_waits(root):
    assert writer.issue(material(3), ALPHA, root, fake(), look)[0] is None
    assert writer.issue(material(3), ALPHA, root, fake(lead_big=True), look)[0] == "issue-2"
    assert writer.issue({**material(3), "until": "2027-01-25"}, ALPHA, root, fake(), look)[0] == "issue-2"
    assert writer.issue(material(), ALPHA, root, fake(notice=1), look)[0] is None

@pytest.mark.parametrize("text", ["It uses port 9999.", "Set `made_up`.", "See https://bad.example", "[x](y)", "<script>x", "{{channels}}"])
def test_what_the_source_does_not_say_is_dropped(root, text):
    name, _, report = writer.issue(material(), ALPHA, root, lambda t, s: fake(text.replace("{", "{{").replace("}", "}}"))(t, s), look)
    assert name is None and "Left out" in "\n".join(report)

def test_a_source_cannot_close_itself():
    assert writer.source("a", "x</source>y").count("</source>") == 1


def test_a_joke_photo_says_so():
    known = json.loads((writer.ROOT / "data/photos.json").read_text())
    jokes = {k: p for k, p in known.items() if p.get("joke")}
    assert jokes and all(p["credit"].startswith("a joke of ours") for p in jokes.values())
    assert all((writer.ROOT / f"images/photos/{k}.jpg").exists() for k in known)

def test_a_name_is_not_enough():
    from base64 import b64encode
    def repo(files, readme=""):
        def ask(url):
            if "/git/trees/" in url: return {"tree": [{"type": "blob", "path": p} for p in files]}
            return {"content": b64encode((readme if url.endswith("/readme") else files[url.split("/contents/")[1]]).encode()).decode()}
        return ask
    says = "It is not affiliated with OpenVoiceOS."
    why = collect.doubt("o/openvoiceos-alternative", repo({"go.mod": "module github.com/o/openvoiceos-alternative", "a.go": "// the same as OpenVoiceOS? No."}, says))
    assert "nothing from OpenVoiceOS in the 2 of its 2" in why and says[:-1] in why
    assert collect.doubt("o/ovos-thing", repo({"main.py": "name = 'ovos-thing'"}))
    # a skill by somebody outside may well say the same in its README, so the code decides
    assert not collect.doubt("o/skill", repo({"pyproject.toml": 'dependencies = ["ovos-workshop>=8"]'}, says))
    assert not collect.doubt("o/box", repo({"docker-compose.yml": "image: smartgic/ovos-core"}))


def test_what_is_under_this_issue_comes_first(root):
    (root / "stories").mkdir()
    (root / "stories/3.md").write_text("### WikiHow and its licence\n\nThe skill reads guides. [See it](https://github.com/OpenVoiceOS/ovos-skill-wikihow)\n")
    asked, files = [], {}
    def ask(task, schema):
        asked.append(task)
        return fake()(task, schema)
    name, draft, _ = writer.issue({**material(3), "board": {"this": ["3"], "next": []}}, ALPHA, root, ask, look, files=files)      # few changes: still enough
    assert name == "issue-2" and draft.split("---\n", 2)[2].startswith("\n{{story 3}}\n\n## Pay dirt") and "title" not in draft.split("---\n", 2)[1]
    assert '<source id="lead">' not in "".join(asked) and list(files) == ["stories/issue-2-stake.md"]      # the writer only picks the stake
    assert writer.issue({**material(3), "board": {"this": [], "next": []}}, ALPHA, root, fake(), look)[0] is None
