"""One story is one file, and has one issue. The paper and the issue both show the file, so a correction is made once.

stories/12.md            the story from issue 12: "### Headline", a line "kind: stake" for the stake of the week, and its text
stories/issue-4-lead.md  a story the writer chose itself, before it has an issue
{{story 12}}             the line in a draft where story 12 is printed; the one before the first ## part is the lead story

News (pay dirt, new claims, new in camp) and signed pieces have no story file: news is corrected on the proof issue, and
signed pieces are printed as they were sent. Printing copies the texts into the post, so what is printed stays as it was.

The board "OVOS Klondike Nugget" decides what goes in, and in which order: tools/out_loud.py in emkay-voice/design carries it
over to the milestones "Issue 4" (This issue) and "Issue 5" (Next issue), with the order in their description, and plan()
makes the draft follow it. The top story under This issue is the lead.

    python scripts/stories.py adopt out issue-4    gives those the writer chose an issue each, and puts their number in the draft
    python scripts/stories.py tell 12 [answer.md]  shows story 12 in its issue, with an answer under it
    python scripts/stories.py plan                 makes the draft follow the board; prints its name when it changed

Only the standard library here: the print job has nothing else.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "emkay-voice/nugget"
THIS = "https://emkay.ai/nugget/this-issue.html"
BOARD = "https://github.com/orgs/emkay-voice/projects/3"
MARK = "<!-- the story as it is now -->"
WRITER = "github-actions[bot]"        # the name the workflows write under
SPOT = re.compile(r"^\{\{story ([a-z0-9-]+)\}\}$", re.M)
KINDS = ("stake",)
IDEAS = {"idea", "tip"}                # a reader's tip is an idea too


def find(name, root=ROOT):
    """The file of a story, or None when it isn't written."""
    if not re.fullmatch(r"[a-z0-9-]+", str(name)):
        return None
    path = root / f"stories/{name}.md"
    return path if path.exists() else None


def parts(text):
    """(headline, kind, text) of a story's file."""
    head, _, body = text.strip().partition("\n")
    kind = re.match(r"kind: (\w+)\n", body.lstrip("\n"))
    return head.removeprefix("### ").strip(), kind[1] if kind else "", (body.lstrip("\n")[kind.end():] if kind else body).strip()


def made(headline, text, kind=""):
    return f"### {' '.join(headline.split())}\n" + (f"kind: {kind}\n" if kind else "") + f"\n{text.strip()}\n"


def spots(text):
    """The stories a draft prints, in order."""
    return SPOT.findall(text)


def front(text):
    """{key: value} of a post's front matter, as the writer and the forms write it: one JSON value, or plain words, on each line."""
    out = {}
    for line in text.split("---\n", 2)[1].splitlines():
        key, _, value = line.partition(":")
        try:
            out[key.strip()] = json.loads(value)
        except ValueError:
            out[key.strip()] = value.strip().strip("'\"")
    return out


def plain(text):
    """The first paragraph without links and pictures, for the line under the headline."""
    first = next((p for p in text.split("\n\n") if p.strip() and not p.startswith("![")), "")
    return " ".join(re.sub(r"\s*\[[^\]]*\]\([^)]*\)", "", first).split())


def first(body):
    """The lead story of a draft's body: the story it begins with, or ""."""
    m = SPOT.match(body.strip())
    return m[1] if m else ""


def compose(text, root=ROOT):
    """The draft with its stories in it. The lead story gives the issue its headline and the line under it."""
    if not spots(text):
        return text
    _, head, body = text.split("---\n", 2)
    lead = first(body)

    def put(m):
        path = find(m[1], root)
        if not path:
            return ""
        headline, kind, story = parts(path.read_text())
        if m[1] == lead:
            put.lead = headline, plain(story)
            return story
        return f"## {'Stake of the week: ' if kind == 'stake' else ''}{headline}\n\n{story}"
    put.lead = None
    body = re.sub(r"\n{3,}", "\n\n", SPOT.sub(put, body)).lstrip("\n")
    if put.lead:
        head = re.sub(r"^(title|excerpt):.*\n", "", head, flags=re.M) + f"title: {json.dumps(put.lead[0], ensure_ascii=False)}\nexcerpt: {json.dumps(put.lead[1], ensure_ascii=False)}\n"
    return f"---\n{head}---\n\n{body}"


def placed(root=ROOT):
    """The stories some draft prints."""
    return {n for p in (root / "_drafts").glob("*.md") for n in spots(p.read_text())}


def waiting(root=ROOT):
    """The stories with an issue that are written and in no draft yet, oldest first."""
    there = placed(root)
    return sorted((p.stem for p in (root / "stories").glob("*.md") if p.stem.isdigit() and p.stem not in there), key=int)


def coming(root=ROOT):
    """The number of the next issue."""
    return 1 + max((int(m[1]) for p in (root / "_posts").glob("*-issue-*.md") if (m := re.search(r"issue-(\d+)$", p.stem))), default=0)


def board(look, root=ROOT):
    """{"this": ["12", "7"], "next": [...]}: the issues under This issue and Next issue, in the board's order. None when GitHub can't be read."""
    try:
        stones = look(f"https://api.github.com/repos/{REPO}/milestones?state=open&per_page=100")
    except (OSError, ValueError) as why:
        print("the board not read:", why, file=sys.stderr)
        return None
    order = lambda n: next((re.findall(r"\d+", (m.get("description") or "").partition("Order:")[2]) for m in stones if m.get("title") == f"Issue {n}"), [])
    return {"this": order(coming(root)), "next": order(coming(root) + 1)}


def queued(order, root=ROOT):
    """The signed pieces under This issue that are approved, in the board's order."""
    there = {front(p.read_text()).get("issue") for p in (root / "queue").glob("*.md")} if (root / "queue").exists() else set()
    taken = {n for p in (root / "_posts").glob("*.md") for n in front(p.read_text()).get("with") or []}
    return [int(n) for n in order if int(n) in there and int(n) not in taken]


def plan(text, order, root=ROOT):
    """The draft with the stories and signed pieces under This issue, in the board's order. The first story that is no stake is the lead, unless
    the writer's own is there before it has an issue; a stake of the week stands after the assay office, the others after the lead. With nothing
    chosen the stories stay as they are."""
    _, head, body = text.split("---\n", 2)
    head = re.sub(r"^with:.*\n", "", head, flags=re.M) + f"with: {json.dumps(queued(order, root))}\n"
    mine = [n for n in order if find(n, root)]
    if mine:
        body = re.sub(r"\n{3,}", "\n\n", SPOT.sub(lambda m: m[0] if not m[1].isdigit() else "", body)).strip() + "\n"
        lead, *rest = re.split(r"(?m)^## ", body, maxsplit=1)
        rest = rest[0] if rest else ""
        stakes = [n for n in mine if parts(find(n, root).read_text())[1] == "stake"]
        if not SPOT.fullmatch(lead.strip()):        # the board's top story leads, and gives the headline; a stake only when there is nothing else
            top = next((n for n in mine if n not in stakes), mine[0])
            head = re.sub(r"^(title|excerpt):.*\n", "", head, flags=re.M)
            lead, mine, stakes = f"{{{{story {top}}}}}", [n for n in mine if n != top], [n for n in stakes if n != top]
        line = lambda names: "".join(f"{{{{story {n}}}}}\n\n" for n in names)
        body = f"{lead.strip()}\n\n{line([n for n in mine if n not in stakes])}" + (f"## {rest}" if rest else "")
        assay = re.search(r"^## The assay office\n.*?(?=^## |^\{\{story |\Z)", body, re.M | re.S)
        at = assay.end() if assay else len(body)
        body = body[:at].rstrip("\n") + "\n\n" + line(stakes) + body[at:].lstrip("\n")
        body = "\n" + body.rstrip("\n") + "\n"
    return f"---\n{head}---\n{body}"


def raw(text, sha):
    """Pictures as GitHub can show them in an issue."""
    return re.sub(r"\]\((art/[\w-]+\.svg|images/photos/[\w-]+\.jpg)\)", lambda m: f"](https://raw.githubusercontent.com/{REPO}/{sha}/{'static/' if m[1].startswith('art/') else ''}{m[1]})", text)


def shown(text, sha):
    headline, kind, story = parts(text)
    return f"## {'Stake of the week: ' if kind == 'stake' else ''}{headline}\n\n{raw(story, sha)}\n"


def gh(*args, body=None):
    done = subprocess.run(["gh", "api", *args, *(["--input", "-"] if body is not None else [])], input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"GitHub said no: {done.stderr[:300]}")
    return json.loads(done.stdout) if done.stdout.strip() else None


def named(headline, idea):
    """The issue's title: the story's own, and what it was called as an idea, so that it can still be found."""
    idea = re.sub(r"^Story:\s*", "", idea).strip()
    same = lambda text: re.sub(r"\W+", " ", text).strip().lower()
    return headline if not idea or same(headline) == same(idea) else f"{headline[:180]} ({idea[:70]})"


def tell(number, answer="", root=ROOT, ask=gh):
    """The story in one comment that is kept up to date, its headline as the issue's title, and the answer in a comment of its own, so that somebody is told."""
    sha = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "main"
    where = f"repos/{REPO}/issues/{number}/comments"
    if path := find(number, root):
        text, issue = path.read_text(), ask(f"repos/{REPO}/issues/{number}")
        old = next((c for c in ask(f"{where}?per_page=100") if c["body"].startswith(MARK) and c["user"]["login"] == WRITER), None)
        kept = re.search(r"^<!-- idea: (.*) -->$", old["body"], re.M) if old else None
        idea = kept[1] if kept else issue["title"].replace("--", "–")
        title = named(parts(text)[0], idea)
        if title != issue["title"]:
            ask("-X", "PATCH", f"repos/{REPO}/issues/{number}", body={"title": title})
        body = (f"{MARK}\n<!-- idea: {idea} -->\n✍️ **From the writer**\n\n{shown(text, sha)}\n---\n*Something to change? Write it here in your own words.* · "
                f"[This issue]({THIS}) · [The board]({BOARD})")
        if old:
            ask("-X", "PATCH", f"repos/{REPO}/issues/comments/{old['id']}", body={"body": body})
        else:
            ask(where, body={"body": body})
    if answer.strip():
        ask(where, body={"body": answer})


def adopt(out, name, ask=gh):
    """The writer's own stories get an issue, and the draft their number. The numbers."""
    draft, numbers = out / f"_drafts/{name}.md", []
    text, mine = draft.read_text(), sorted((out / "stories").glob(f"{name}-*.md"))
    # in the issue's milestone, so that the board puts them under This issue
    which = next((m["number"] for m in ask(f"repos/{REPO}/milestones?state=open&per_page=100") if m["title"] == name.replace("issue-", "Issue ")), None) if mine else None
    for path in mine:
        headline, kind, _ = parts(path.read_text())
        issue = ask(f"repos/{REPO}/issues", body={"title": headline, "labels": ["idea", "drafted"], **({"milestone": which} if which else {}),
                                                  "body": f"The writer chose this {'stake of the week' if kind == 'stake' else 'lead story'} itself, for {name}."})
        number = str(issue["number"])
        path.rename(path.with_name(f"{number}.md"))
        text = text.replace(f"{{{{story {path.stem}}}}}", f"{{{{story {number}}}}}")
        numbers.append(number)
    draft.write_text(text)
    return numbers


if __name__ == "__main__":
    if sys.argv[1] == "adopt":
        print(*adopt(Path(sys.argv[2]), sys.argv[3]))
    elif sys.argv[1] == "plan":
        from slips import get
        chosen = board(get)
        for draft in sorted((ROOT / "_drafts").glob("issue-*.md"))[:1] if chosen is not None else []:
            if (after := plan(draft.read_text(), chosen["this"])) != draft.read_text():
                draft.write_text(after)
                print(draft.stem)
    else:
        tell(sys.argv[2], Path(sys.argv[3]).read_text() if len(sys.argv) > 3 and Path(sys.argv[3]).exists() else "")
