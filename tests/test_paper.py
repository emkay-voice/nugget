import json, subprocess, sys
from datetime import date
from pathlib import Path
import pytest
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import channels, submission
from build import build, html

def test_parse_and_step():
    assert channels.parse("# x\novos-core[mycroft]>=1.3.1,<1.4.0 # why\nOVOS_utils\n") == {"ovos-core": ">=1.3.1,<1.4.0", "ovos-utils": ""}
    assert channels.step(">=0.1.3a2", ">=0.2.0a1") and not channels.step(">=0.1.3a2", ">=0.1.4a1")

@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "rel"; r.mkdir()
    git = lambda *a: subprocess.run(["git", "-C", r, "-c", "user.name=a", "-c", "user.email=a@b", *a], check=True, capture_output=True)
    git("init", "-q")
    for text in ("ovos-core>=1.3.1,<1.4.0\nold>=1\n", "ovos-core>=2.1.0,<3.0.0\nnew>=1\n", "# a note\novos-core>=2.1.0,<3.0.0\nnew>=1\n"):
        (r / "constraints-stable.txt").write_text(text); git("add", "."); git("commit", "-qm", "x")
    return r

def test_stop_press_once(repo, tmp_path):
    posts = tmp_path / "p"; posts.mkdir()
    wrote = channels.stop_press(repo, posts)
    assert len(wrote) == 1 and "from `>=1.3.1,<1.4.0` to `>=2.1.0,<3.0.0`" in wrote[0].read_text()
    assert "Added: new." in wrote[0].read_text() and channels.stop_press(repo, posts) == []
    again = tmp_path / "q"; again.mkdir()
    late = date(2099, 1, 1)
    assert channels.stop_press(repo, again, today=late) == [] and channels.stop_press(repo, again, "stable-0000000") == []
    assert len(channels.stop_press(repo, again, "-".join(wrote[0].stem.split("-")[3:]), today=late)) == 1

def test_nothing_harmful_gets_by():
    out = html('<script>x</script><img src=x onerror=y> [a](javascript:z)\n\n<style>b</style>')
    assert "script" not in out and "onerror" not in out and "style" not in out

def test_pictures(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    u = "https://github.com/user-attachments/assets/ab-1"
    assert submission.pictures(f"![a]({u}) {u}2", 7, lambda _: b"\x89PNG..") == "![a](images/7/1.png) images/7/2.png"
    with pytest.raises(submission.Refused): submission.pictures(u, 7, lambda _: b"<svg")

def test_a_queued_text_waits_for_an_issue(tmp_path):
    import shutil
    for d in ("static", "_posts", "data"): shutil.copytree(ROOT / d, tmp_path / d)
    for f in ("site.yaml", "icon.png"): shutil.copy(ROOT / f, tmp_path)
    (tmp_path / "queue").mkdir()
    (tmp_path / "queue/2027-01-01-7-hi.md").write_text('---\ntitle: "Hi"\ndate: 2027-01-01\nkind: guest\nissue: 7\n---\n\nhello')
    before = len(build(tmp_path))
    (tmp_path / "_posts/2027-01-08-issue-x.md").write_text('---\ntitle: "X"\ndate: 2027-01-08\nkind: issue\nwith: [7]\n---\n\nlead\n\n## Pay dirt\n\n### a\n\nb')
    assert len(build(tmp_path)) == before + 2
    assert 'href="2027-01-01-7-hi.html"' in (tmp_path / "_site/index.html").read_text()

def test_art_asks_first():
    import art
    one = {"source": "https://github.com/a/b", "icon": "https://raw.githubusercontent.com/a/b/main/i.png", "license": None}
    assert "ask before" in art.take("a/b", {"a/b": one})
    assert "somewhere else" in art.take("a/b", {"a/b": {**one, "license": "MIT", "icon": "https://cdn.example/i.svg"}})

def test_slips():
    import slips
    c = lambda message: slips.commit("a/b", {"sha": "3246341aa", "commit": {"message": message, "committer": {"date": "2026-12-22T10:00:00Z"}}})
    one = c("fix(x)!: the <b>mic</b> starts (#27)\n\nIt said\nnothing before.\n\nCo-Authored-By: x")
    assert (one["done"], one["title"], one["text"], one["sha"]) == ("Repaired", "The <b>mic</b> starts", "It said nothing before.", "3246341")
    many = c("feat: max_hops bounds it (#3)\n\n* feat: one\n\nold story\n\n* fix: two")
    assert many["text"] == "" and c("feat: max_hops bounds it")["title"] == "max_hops bounds it"
    from build import with_slips
    body, after = with_slips('<a href="https://github.com/a/b/commit/3246341">x</a>', {"https://github.com/a/b/commit/3246341": one})
    assert 'data-slip="slip-1"' in body and "&lt;b&gt;mic" in after and "<b>mic" not in after
    assert slips.look_up("https://github.com/orgs", {}) is None 
    ake = slips.look_up("https://github.com/forslund", {}, lambda _: {"login": "forslund", "name": "Åke Forslund", "type": "User"},
                        ["https://github.com/forslund/underwater-adventure", "https://github.com/a/b"])
    assert ake["title"] == "Åke Forslund" and ake["here"] == ["underwater-adventure"]
    _, after = with_slips('<a href="https://github.com/forslund">x</a>', {"https://github.com/forslund": ake})
    assert "In this paper" in after and "forslund" in after and "Klondike" not in after

def test_a_draft_is_a_proof_until_printed(tmp_path):
    import shutil
    from print_draft import print_draft
    for d in ("static", "_posts", "data"): shutil.copytree(ROOT / d, tmp_path / d)
    for f in ("site.yaml", "icon.png"): shutil.copy(ROOT / f, tmp_path)
    for d in ("queue", "_drafts"): (tmp_path / d).mkdir()
    (tmp_path / "queue/2099-01-01-7-hi.md").write_text('---\ntitle: "Hi"\ndate: 2099-01-01\nkind: guest\nissue: 7\n---\n\nhello')
    (tmp_path / "_drafts/issue-2.md").write_text('---\ntitle: "Two"\ndate: 2000-01-01\nkind: issue\nwith: [7]\n---\n\nlead\n\n## Pay dirt\n\n### a\n\nb')
    build(tmp_path)
    site = tmp_path / "_site"
    proof = (site / "proof-issue-2.html").read_text()
    assert "noindex" in proof and "_drafts/issue-2.md" in proof and (site / "proof-2099-01-01-7-hi.html").exists()
    assert not any("proof-" in (site / f).read_text() for f in ("index.html", "archive.html", "feed.xml"))
    assert print_draft("issue-2", root=tmp_path, today="2099-01-08").name == "2099-01-08-issue-2.md"
    build(tmp_path)
    assert "Two" in (site / "index.html").read_text() and not (site / "proof-issue-2.html").exists() and (site / "2099-01-01-7-hi.html").exists()
    with pytest.raises(SystemExit): print_draft("../x", root=tmp_path)

def test_a_printed_issue_says_when_it_came_out_and_how_far_the_news_goes(tmp_path):
    from print_draft import print_draft
    for d in ("_posts", "_drafts"): (tmp_path / d).mkdir()
    for until, line in (("2026-12-25", "1 January 2027, with news up to 25 December"), ('"2027-01-01"', "1 January 2027")):
        (tmp_path / "_drafts/issue-3.md").write_text(f"---\nkind: issue\nweek: News from then to now\nnews_until: {until}\n---\n\nlead\n")
        text = print_draft("issue-3", root=tmp_path, today="2027-01-01").read_text()
        assert f"\nweek: {line}\n" in text and "News from" not in text and "news_until: " in text


def test_every_issue_builds_whole():
    for p in build():
        assert "{{" not in (ROOT / "_site" / f"{p['slug']}.html").read_text()
