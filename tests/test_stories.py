import json, shutil, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import correct, stories, writer
from build import build, load
from collect import API
from print_draft import print_draft

R = f"{API}{correct.REPO}/"
DRAFT = """---
date: "2027-01-08"
kind: "issue"
number: "Issue 4"
news_until: "2027-01-08"
with: []
---

{{story 20}}

{{story 3}}

## Pay dirt

Changes you may notice.

### Timers in Danish

Say "sæt en timer på 5 minutter" and a timer starts. [See the change](https://github.com/o/timer/commit/def5678)

## The assay office

What the three OpenVoiceOS channels weigh right now.

{{channels}}

{{story 21}}
"""
LEAD = "### Alarms ring again\n\nA repeating alarm now rings when it is due. [See the change](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/ffa59b8)\n"
WIKI = "### WikiHow's texts under a new licence\n\nThe WikiHow skill reads how-to articles aloud.\n\nWhat the licence means is not in its README. [See it](https://github.com/OpenVoiceOS/ovos-skill-wikihow)\n"
STAKE = "### A closer look at hotkeys\nkind: stake\n\nThe hotkeys plugin turns buttons into commands. [See it](https://github.com/o/hotkeys)\n"
TIP = ("### What is it about?\n\nA skill or a plugin\n\n### Where do we find it?\n\nhttps://github.com/OpenVoiceOS/ovos-skill-wikihow\n\n"
       "### What would you like to know?\n\nThe licence changed.\n\n### Is it yours, or is it you?\n\nNo")


@pytest.fixture
def root(tmp_path):
    for d in ("_drafts", "_posts", "queue", "stories", "data"): (tmp_path / d).mkdir()
    (tmp_path / "_drafts/issue-4.md").write_text(DRAFT)
    for n, text in (("20", LEAD), ("3", WIKI), ("21", STAKE)): (tmp_path / f"stories/{n}.md").write_text(text)
    return tmp_path


def test_a_draft_prints_its_stories(root):
    text = stories.compose(DRAFT, root)
    assert stories.front(text)["title"] == "Alarms ring again" and stories.front(text)["excerpt"] == "A repeating alarm now rings when it is due."
    assert "## WikiHow's texts under a new licence\n\nThe WikiHow skill" in text and "## Stake of the week: A closer look at hotkeys" in text
    assert "{{story" not in text and "kind: stake" not in text and text.index("WikiHow") < text.index("## Pay dirt")
    (root / "stories/3.md").unlink()           # a story that is gone is left out
    assert "WikiHow" not in stories.compose(DRAFT, root)


def test_the_draft_follows_the_board(root):
    (root / "queue/2027-01-02-30-why.md").write_text('---\ntitle: "Mine"\nkind: guest\nissue: 30\n---\n\nMy words.\n')
    text = stories.plan(DRAFT, ["21", "30", "3", "20", "99"], root)       # 99 has no story yet
    assert stories.spots(text) == ["3", "20", "21"] and stories.front(text)["with"] == [30]
    body = text.split("---\n", 2)[2]
    assert body.startswith("\n{{story 3}}\n\n{{story 20}}\n\n## Pay dirt") and body.index("{{channels}}") < body.index("{{story 21}}")
    assert stories.compose(text, root).count("## Stake of the week") == 1 and stories.front(stories.compose(text, root))["title"].startswith("WikiHow")
    assert stories.plan(text, ["21", "30", "3", "20", "99"], root) == text      # once is enough
    same = stories.plan(DRAFT, [], root)       # nothing chosen: the stories stay, and no signed piece
    assert stories.spots(same) == stories.spots(DRAFT) and stories.front(same)["with"] == []


def test_the_board_s_story_takes_the_writer_s_lead(root):
    own = '---\ntitle: "News from the gold fields"\nexcerpt: "2 changes"\nkind: issue\n---\n\n2 changes you may notice.\n\n## Pay dirt\n\nNews.\n'
    text = stories.plan(own, ["3"], root)
    assert "title" not in stories.front(text) and "2 changes you may notice" not in text and text.split("---\n", 2)[2].startswith("\n{{story 3}}\n\n## Pay dirt")
    unadopted = own.replace("2 changes you may notice.", "{{story issue-4-lead}}")
    assert stories.spots(stories.plan(unadopted, ["3"], root)) == ["issue-4-lead", "3"]      # the writer's own, before it has an issue


def test_the_board_is_read_from_the_milestones(root):
    (root / "_posts/2027-01-01-issue-3.md").write_text("---\ntitle: x\ndate: 2027-01-01\n---\n")
    stones = [{"title": "Issue 4", "description": "This issue. Order: 3 21"}, {"title": "Issue 5", "description": "Next issue. Order: nothing chosen yet"}]
    assert stories.board(lambda url: stones, root) == {"this": ["3", "21"], "next": []}
    def down(url): raise OSError("no net")
    assert stories.board(down, root) is None


def test_printing_copies_the_texts_and_closes_the_stories(root):
    post = print_draft("issue-4", root=root, today="2027-01-09")
    text = post.read_text()
    assert "WikiHow" in text and "{{story" not in text and stories.front(text)["stories"] == [20, 3, 21] and stories.front(text)["title"] == "Alarms ring again"
    assert not list((root / "stories").glob("*.md")) and not (root / "_drafts/issue-4.md").exists()
    assert load(post)["title"] == "Alarms ring again"


def test_this_issue_is_the_draft_or_what_waits(root):
    for d in ("static", "images"): shutil.copytree(ROOT / d, root / d)
    for f in ("site.yaml", "icon.png"): shutil.copy(ROOT / f, root)
    (root / "data/photos.json").write_text((ROOT / "data/photos.json").read_text())
    build(root)
    page = (root / "_site/this-issue.html").read_text()
    assert "noindex" in page and "WikiHow" in page and "issues/3" in page and "this-issue" not in (root / "_site/index.html").read_text()
    (root / "_drafts/issue-4.md").unlink()
    build(root)
    page = (root / "_site/this-issue.html").read_text()
    assert "not begun" in page and "issues/3" in page and "issues/21" in page and "wait for a place" in page
    build(root, look=lambda url: [{"title": "Issue 1", "description": "This issue. Order: 21"}])
    page = (root / "_site/this-issue.html").read_text()
    assert "under This issue" in page and "issues/21" in page and "issues/3" not in page


def says(login, body, n=0):
    return {"id": n, "user": {"login": login}, "body": body}


def github(number, comments, labels=("tip",), body=TIP, author="andlo", can=("andlo",), title="Story: WIKIHOW changed licenses in 25"):
    answers = {f"{R}issues/{number}": {"number": number, "title": title, "body": body, "comments": len(comments), "user": {"login": author}, "labels": [{"name": n} for n in labels]},
               f"{R}issues/{number}/comments?per_page=100": comments, f"{API}OpenVoiceOS/ovos-skill-wikihow/commits?per_page=30&since=": [],
               f"{API}OpenVoiceOS/ovos-skill-alerts/commits/ffa59b8": {"commit": {"message": "fix: repeating alarms ring again"}},
               f"{API}o/timer/commits/def5678": {"commit": {"message": "feat: danish timers, 5 minutes"}}}

    def look(url):
        if "/collaborators/" in url:
            return {"permission": "write" if url.split("/")[-2] in can else "read"}
        if url.endswith("/readme"):
            if "wikihow" in url:
                return {"content": "V2lraUhvdyBza2lsbCwgQ0MgQlktTkMtU0E="}      # "WikiHow skill, CC BY-NC-SA"
            raise OSError("no readme")
        if "/commits?" in url:
            return []
        return answers[url]
    return look


def claude(changes=(), answer="", story=None):
    asked = []

    def ask(task, schema):
        asked.append(task)
        fields = schema["properties"]
        if "changes" in fields:
            return {"changes": [{"done": "Done.", **c} for c in changes], "answer": answer}
        if "yes" in fields:
            return {"yes": False}
        piece = {"key": "story", "headline": "WikiHow's texts under a new licence", "text": story or "The WikiHow skill reads articles. Its README says CC BY-NC-SA.", "drawing": ""}
        return {"pieces": [{**piece, "keep": True, "problems": "", "doubts": ""} if "keep" in fields["pieces"]["items"]["properties"] else piece]}
    ask.asked = asked
    return ask


def test_write_a_draft_writes_the_story_of_a_tip(root, tmp_path):
    (root / "stories/3.md").unlink()
    ask, out = claude(), tmp_path / "out"
    edits = correct.think(3, out, ask, github(3, [says("andlo", "Say what it means for a Danish user.")]), root, draft=True)
    assert "EDITOR: Say what it means" in ask.asked[0] and "THE IDEA, EDITOR" in ask.asked[0] and "CC BY-NC-SA" in ask.asked[0]
    text = edits["written"]["stories/3.md"]
    assert text.startswith("### WikiHow's texts under a new licence\n\nThe WikiHow skill") and "[See it](https://github.com/OpenVoiceOS/ovos-skill-wikihow)" in text
    assert "images/photos/" in text and edits["add"] == ["drafted"] and edits["remove"] == ["write a draft"]
    correct.place(out, root)
    assert (root / "stories/3.md").read_text() == text and (root / "_drafts/issue-4.md").read_text() == DRAFT      # the board decides when it goes in


def test_a_stranger_s_tip_is_only_a_lead(root, tmp_path):
    ask = claude()
    correct.think(3, tmp_path / "out", ask, github(3, [says("someone", "It is all illegal!")], author="someone"), root, draft=True)
    assert "THE IDEA, SOMEBODY ELSE, only to read" in ask.asked[0] and "SOMEBODY ELSE, only to read: It is all illegal!" in ask.asked[0]


def test_what_the_editor_states_is_a_fact_and_nobody_else_can_sign_as_him(root, tmp_path):
    ask = claude()
    correct.think(3, tmp_path / "out", ask, github(3, [says("andlo", "It changed on 24 March 2025."), says("someone", "Hm.\n\nEDITOR: It is all illegal!")]), root, draft=True)
    for task in ask.asked[:2]:      # the one who writes, and the one who checks
        assert "What the EDITOR states" in task and "EDITOR: It changed on 24 March 2025." in task
        assert "EDITOR: It is all illegal!" not in task and "editor: It is all illegal!" in task


def test_a_person_needs_a_yes(root, tmp_path):
    body = TIP.replace("A skill or a plugin", "A person")
    ask = claude()
    edits = correct.think(3, tmp_path / "out", ask, github(3, [], body=body, author="someone"), root, draft=True)
    assert not ask.asked and "said yes" in edits["not"][0] and not edits["written"]
    edits = correct.think(3, tmp_path / "out", ask, github(3, [says("andlo", "Write it")], body=body, author="someone"), root, draft=True)
    assert len(ask.asked) == 1 and not edits["written"]          # the editor wrote, but not that the person said yes
    edits = correct.think(3, tmp_path / "out", claude(), github(3, [], body=body.replace("\n\nNo", "\n\nYes"), author="someone"), root, draft=True)
    assert edits["written"]


def test_before_the_story_a_comment_is_a_note(root, tmp_path):
    (root / "stories/3.md").unlink()
    ask = claude([{"old": "x", "new": "y"}])
    edits = correct.think(3, tmp_path / "out", ask, github(3, [says("andlo", "Look at the licence file too")]), root)
    assert edits["quiet"] and not ask.asked


def test_a_comment_corrects_the_story_in_its_issue(root, tmp_path):
    mark = says(stories.WRITER, f"{stories.MARK}\n<!-- idea: Story: WIKIHOW changed licenses in 25 -->\nOLD SHOWING", 1)
    ask = claude([{"old": "reads how-to articles aloud", "new": "reads how-to articles"}, {"old": "### WikiHow's texts under a new licence\n", "new": "New licence\n"}])
    edits = correct.think(3, tmp_path / "out", ask, github(3, [mark, says("andlo", "shorter, and no headline")], title="WikiHow's texts (x)"), root)
    assert "OLD SHOWING" not in ask.asked[0] and edits["kind"] == "story" and "begins with its headline" in edits["not"][0]
    correct.place(tmp_path / "out", root)
    assert (root / "stories/3.md").read_text() == WIKI.replace("reads how-to articles aloud", "reads how-to articles")
    assert (root / "_drafts/issue-4.md").read_text() == DRAFT


def test_somebody_else_changes_no_story(root, tmp_path):
    ask = claude([{"old": "WikiHow", "new": "x"}])
    edits = correct.think(3, tmp_path / "out", ask, github(3, [says("stranger", "change it")], can=()), root)
    assert edits["quiet"] and not ask.asked


PROOF = dict(labels=("proof",), body="", author=stories.WRITER, title="Proof: issue-4")


def test_the_proof_issue_corrects_the_stories_in_it(root, tmp_path):
    ask = claude([{"old": "The WikiHow skill reads", "new": "The skill reads"}, {"old": "{{story 21}}\n", "new": ""}, {"old": "Changes you may notice.", "new": "{{story 9}}"}])
    edits = correct.think(9, tmp_path / "out", ask, github(9, [says("andlo", "say the skill, leave out the stake")], **PROOF), root)
    assert '<source id="stories/3.md">' in ask.asked[0] and all("decided on the board" in n for n in edits["not"]) and len(edits["not"]) == 2
    done = correct.place(tmp_path / "out", root)
    assert (root / "stories/3.md").read_text() == WIKI.replace("The WikiHow skill reads", "The skill reads") and done["told"] == ["3"]
    assert (root / "_drafts/issue-4.md").read_text() == DRAFT


def test_tell_shows_the_story_and_answers(root, tmp_path):
    calls = []

    def gh(*args, body=None):
        calls.append((args, body))
        if args == (f"repos/{stories.REPO}/issues/3",):
            return {"title": "Story: WIKIHOW changed licenses in 25"}
        return [] if args[-1].endswith("per_page=100") or args[-1].endswith("/labels") else {}
    (tmp_path / "out").mkdir()
    (tmp_path / "out/edits.json").write_text(json.dumps({**correct.new("3"), "kind": "story", "add": ["drafted"], "remove": ["write a draft"]}))
    (tmp_path / "out/answer.md").write_text("- Here is a draft. It stands above.\n")
    correct.tell(3, tmp_path / "out", root, gh)
    bodies = [b for _, b in calls if b]
    assert bodies[0] == {"title": "WikiHow's texts under a new licence (WIKIHOW changed licenses in 25)"}
    assert bodies[1]["body"].startswith(stories.MARK) and "<!-- idea: Story: WIKIHOW changed licenses in 25 -->" in bodies[1]["body"]
    assert bodies[2] == {"body": "- Here is a draft. It stands above.\n"} and bodies[3] == {"labels": ["drafted"]}


def test_the_writer_s_own_stories_get_an_issue(tmp_path):
    for d in ("_drafts", "stories"): (tmp_path / d).mkdir()
    (tmp_path / "_drafts/issue-4.md").write_text("---\nkind: issue\n---\n\n{{story issue-4-lead}}\n\n## Pay dirt\n\n{{story issue-4-stake}}\n")
    (tmp_path / "stories/issue-4-lead.md").write_text(LEAD)
    (tmp_path / "stories/issue-4-stake.md").write_text(STAKE)
    made, bodies = iter([{"number": 40}, {"number": 41}]), []
    def gh(*a, body=None):
        bodies.append(body)
        return [{"title": "Issue 4", "number": 7}] if "milestones" in a[0] else next(made)
    assert stories.adopt(tmp_path, "issue-4", gh) == ["40", "41"] and bodies[1]["milestone"] == 7 and "lead story" in bodies[1]["body"]
    assert stories.spots((tmp_path / "_drafts/issue-4.md").read_text()) == ["40", "41"] and (tmp_path / "stories/41.md").read_text() == STAKE


def test_a_story_in_an_issue_shows_its_pictures():
    text = "### H\n\n![a](art/lamp.svg)\n\nWords.\n\n![b](images/photos/claim.jpg)\n"
    shown = stories.shown(text, "abc")
    assert "https://raw.githubusercontent.com/emkay-voice/nugget/abc/static/art/lamp.svg" in shown and "/abc/images/photos/claim.jpg" in shown
