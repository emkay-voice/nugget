import json, os, subprocess, sys
from pathlib import Path
import pytest, yaml
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from submission import LABELS, KINDS, Refused, post

def event(label="approved", who="NONE", number=7, **new):
    f = {"kind": "Guest post", "headline": 'My "radio": a story', "summary": "One.\nTwo.", "byline": "_No response_",
         "ai": "_No response_", "terms": "- [X] a\n- [X] b", "text": "Hi `$(id)`\n\n### Headline\n\nmine\n\n---\nend"} | new
    return {"label": {"name": label}, "issue": {"number": number, "author_association": who, "user": {"login": "ann"},
            "body": "\r\n\r\n".join(f"### {LABELS[k]}\r\n\r\n{f[k]}" for k in LABELS)}}

def test_form_and_script_agree():
    form = yaml.safe_load((ROOT / ".github/ISSUE_TEMPLATE/write-for-the-nugget.yml").read_text())
    parts = [p for p in form["body"] if p["type"] != "markdown"]
    assert {p["id"]: p["attributes"]["label"] for p in parts} == LABELS and [p["id"] for p in parts] == list(LABELS)
    assert set(parts[0]["attributes"]["options"]) == set(KINDS)

def test_the_text_is_kept_as_written():
    name, text = post(event(), "2027-01-01")
    _, front, body = text.split("---\n", 2)
    head = yaml.safe_load(front)
    assert name == "2027-01-01-7-my-radio-a-story.md" and head["title"] == 'My "radio": a story'
    assert head["excerpt"] == "One. Two." and head["author"]["name"] == "ann" and "ai" not in head
    assert body.strip() == "Hi `$(id)`\n\n### Headline\n\nmine\n\n---\nend"

@pytest.mark.parametrize("new", [{"kind": "Editorial"}, {"terms": "- [X] a\n- [ ] b"}, {"text": "_No response_"}])
def test_refused(new):
    with pytest.raises(Refused): post(event(**new), "2027-01-01")

def test_editor_may_write_an_editorial():
    assert 'kind: "editorial"' in post(event(kind="Editorial", who="MEMBER"), "2027-01-01")[1]

def run(tmp, ev):
    (tmp / "e.json").write_text(json.dumps(ev))
    subprocess.run([sys.executable, ROOT / "scripts/submission.py"], cwd=tmp, check=True,
                   env={**os.environ, "GITHUB_EVENT_PATH": str(tmp / "e.json"), "GITHUB_OUTPUT": str(tmp / "o")})

def test_queue_again_then_print(tmp_path):
    run(tmp_path, event()); run(tmp_path, event(headline="New name")); run(tmp_path, event(number=17))
    assert sorted(p.name.split("-", 3)[3] for p in (tmp_path / "queue").iterdir()) == ["17-my-radio-a-story.md", "7-new-name.md"]
    run(tmp_path, event("publish now"))
    assert len(list((tmp_path / "queue").iterdir())) == 1 and len(list((tmp_path / "_posts").iterdir())) == 1
