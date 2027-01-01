"""What the writer must know about OpenVoiceOS itself, and whether a change has reached the reader.

    python scripts/ovos.py                                   shows the basics, as the writer is given them
    python scripts/ovos.py OpenVoiceOS/ovos-skill-alerts [sha ...]    and what it is given about one part

Nothing about OVOS is written down here. It is read fresh each time: the technical manual and its beta, the specifications and
their open pull requests, the messages on the bus, the channels in ovos-releases and the blog. If one of them can't be read,
OvosUnread is raised, and there is no draft rather than a badly informed one.

The basics go with every question: what OVOS is, the glossary, the list of specifications with how far OVOS follows each, the
channels, the open proposals and what the blog has told. The rest is only what the sources say about the parts a story is about.
The beta manual's pages say in a hidden agent-hint block which code they describe (source:), and that is how they are found.

Where a change stands is worked out here, never guessed: the first release that has the commit, and the version each channel
installs. So the writer can tell stable, testing, alpha only, merged but not released, a specification and a proposal apart.
"""
import io
import json
import os
import re
import sys
import tarfile
import urllib.request
from functools import cached_property
from xml.etree import ElementTree

from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version

API = "https://api.github.com/repos/"
RAW = "https://raw.githubusercontent.com/"
BOOKS = {"beta": "OpenVoiceOS/beta-technical-manual", "manual": "OpenVoiceOS/ovos-technical-manual",
         "specs": "OpenVoiceOS/architecture", "messages": "OpenVoiceOS/message_spec"}
SPECS = BOOKS["specs"]
CHANNELS = ("stable", "testing", "alpha")
BLOG = "https://blog.openvoiceos.org/feed.xml"
PAGE, PAGES, SPEC, TAGS = 6000, 2, 8000, 300       # at most so much of one page, so many beta pages about one part, so much of the specifications, so many tags

RULES = """How to tell where a thing stands. Say it when it matters to the reader, who most likely runs stable:
- in stable, in testing, or in alpha only, with the version: what the channels in ovos-releases install. Stable is what most people run.
  A change in alpha only is not on most people's devices yet; say so, such as "coming in the alpha channel first".
- merged, but not released: the code is there, in no release yet, so nobody has it by installing.
- in a specification: every specification is a draft. Being in one does not mean OVOS does it; the adoption table says how far it does.
- proposed: an open pull request. Never write it as decided. Say it is a proposal, and what it would mean for somebody who uses OVOS or makes skills.
When the beta manual and the manual disagree, the channels and the code say who has what."""


class OvosUnread(SystemExit):
    """A source about OVOS could not be read, so there is no draft."""


def fetch(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "klondike-nugget"})
    if url.startswith("https://api.github.com/") and os.environ.get("GH_TOKEN"):
        ask.add_header("Authorization", f"Bearer {os.environ['GH_TOKEN']}")
    with urllib.request.urlopen(ask, timeout=120) as answer:
        return answer.read()


def bare(text):
    """A page's words, without hidden blocks, code, pictures, HTML and addresses."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^```.*?^```\n?", "", text, flags=re.M | re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def hint(text):
    """{covers, source} of a beta manual page's agent-hint block."""
    m = re.search(r"<!--\s*agent-hint\n(.*?)-->", text, re.S)
    return {k: v.strip() for k, v in re.findall(r"^(\w+):(.*)$", m[1], re.M)} if m else {}


def package(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def parse(text):
    """{package: its range} from a constraints file."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"([A-Za-z0-9][\w.-]*)(\[[^\]]*\])?\s*([<>=!~][^#;]*)?", line.split("#")[0].strip())
        if m:
            found[package(m[1])] = (m[3] or "").strip()
    return found


def version(tag):
    try:
        return Version(re.sub(r"^(?:release[-/])?[vV]", "", tag))
    except InvalidVersion:
        return None


class Ovos:
    """Everything is read once per run, the first time it is needed. read(url) gives bytes."""

    def __init__(self, read=fetch):
        self.read = read

    def get(self, url):
        try:
            return self.read(url)
        except (OSError, ValueError) as why:
            raise OvosUnread(f"What the writer must know about OpenVoiceOS could not be read: {url}: {why}")

    def json(self, url):
        return json.loads(self.get(url))

    @cached_property
    def books(self):
        """{book: {path: text}} of the Markdown in each repository, from one download each."""
        out = {}
        for name, repo in BOOKS.items():
            with tarfile.open(fileobj=io.BytesIO(self.get(f"https://codeload.github.com/{repo}/tar.gz/HEAD"))) as tar:
                out[name] = {m.name.split("/", 1)[1]: tar.extractfile(m).read().decode("utf-8", "replace")
                             for m in tar.getmembers() if m.isfile() and m.name.endswith(".md")}
            if not out[name]:
                raise OvosUnread(f"{repo} had no pages")
        return out

    @cached_property
    def channels(self):
        """{channel: {package: range}}"""
        return {c: parse(self.get(f"{RAW}OpenVoiceOS/ovos-releases/HEAD/constraints-{c}.txt").decode()) for c in CHANNELS}

    @cached_property
    def proposals(self):
        """The open pull requests to the specifications, newest first."""
        found = self.json(f"{API}{SPECS}/pulls?state=open&per_page=100")
        return [{"number": p["number"], "title": p["title"], "url": p["html_url"], "opened": p["created_at"][:10], "updated": p["updated_at"][:10],
                 "body": (p.get("body") or "")[:2500]} for p in found]

    @cached_property
    def blog(self):
        """[(day, title, what it says)] of the newest posts on the blog."""
        root = ElementTree.fromstring(self.get(BLOG))
        items = root.iter("item") if root.find("channel") is not None else root.iter("{http://www.w3.org/2005/Atom}entry")
        out = []
        for item in list(items)[:8]:
            text = lambda *tags: next((e.text or "" for t in tags if (e := item.find(t)) is not None), "")
            said = bare(text("description", "{http://www.w3.org/2005/Atom}summary"))
            out.append((text("pubDate", "{http://www.w3.org/2005/Atom}published", "{http://www.w3.org/2005/Atom}updated")[:16],
                        text("title", "{http://www.w3.org/2005/Atom}title"), " ".join(said.split())[:300]))
        return out

    def page(self, book, path):
        text = self.books[book].get(path, "")
        return bare(text)[:PAGE] if text else ""

    def specs(self):
        """The list of specifications, from the specifications' README."""
        text = self.books["specs"].get("README.md", "")
        m = re.search(r"^## Specifications\n(.*?)(?=^## )", text, re.M | re.S)
        return bare(m[1] if m else text)

    def basics(self):
        """What the writer knows whatever the story is about."""
        beta = self.books["beta"]
        overview = next((p for p in ("docs/architecture-overview.md", "docs/index.md") if p in beta), None)
        glossary = next((p for p in self.books["specs"] if p.upper() == "GLOSSARY.MD"), None)
        if not overview or not glossary:
            raise OvosUnread("The overview in the beta manual or the glossary of the specifications is missing")
        cores = {c: self.channels[c].get("ovos-core", "") for c in CHANNELS}
        parts = [RULES,
                 "WHAT OVOS IS, from the beta technical manual:\n" + self.page("beta", overview),
                 "THE GLOSSARY of the specifications:\n" + bare(self.books["specs"][glossary]),
                 "THE SPECIFICATIONS, all of them drafts:\n" + self.specs(),
                 "HOW FAR OVOS FOLLOWS EACH SPECIFICATION (appendix/adoption.md):\n" + bare(self.books["specs"].get("appendix/adoption.md", "")),
                 "THE CHANNELS today, from ovos-releases: " + "; ".join(f"{c} has {len(self.channels[c])} packages, ovos-core {cores[c] or 'not listed'}" for c in CHANNELS),
                 "OPEN PROPOSALS to the specifications (pull requests, not decided):\n" + "\n".join(f"- #{p['number']} {p['title']} (opened {p['opened']})" for p in self.proposals),
                 "WHAT THE OVOS BLOG HAS TOLD lately:\n" + "\n".join(f"- {d}: {t}" for d, t, _ in self.blog)]
        return "\n\n".join(parts)

    def tags(self, repo):
        """[(version, tag)], oldest first."""
        out = []
        for n in range(1, TAGS // 100 + 1):
            some = self.json(f"{API}{repo}/tags?per_page=100&page={n}")
            out += [(v, t["name"]) for t in some if (v := version(t["name"]))]
            if len(some) < 100:
                break
        return sorted(out)

    def has(self, repo, tag, sha):
        """True when the tag holds the commit."""
        return self.json(f"{API}{repo}/compare/{sha}...{tag}")["status"] in ("ahead", "identical")

    def released(self, name):
        """{version: when it came out on PyPI, in UTC}. What the channels install comes from there; a stable release often has no tag."""
        try:
            found = self.json(f"https://pypi.org/pypi/{name}/json")["releases"]
        except OvosUnread:
            return {}
        return {v: min(f.get("upload_time_iso_8601", f["upload_time"])[:19] for f in files) for t, files in found.items() if files and (v := version(t)) and not all(f.get("yanked") for f in files)}

    def installs(self, name, versions):
        """{channel: the version it installs, or None when nothing fits, or "" when the package is not on its list}"""
        out = {}
        for c in CHANNELS:
            if name not in self.channels[c]:
                out[c] = ""
                continue
            try:
                allowed = SpecifierSet(self.channels[c][name])
            except InvalidSpecifier:
                out[c] = None
                continue
            fits = [v for v in versions if allowed.contains(v, prereleases=c == "alpha")]
            out[c] = max(fits) if fits else None
        return out

    def first(self, repo, sha, tags):
        """The first tagged release that holds the commit, or None; "" when the tags can't tell."""
        if not tags or not self.has(repo, tags[-1][1], sha):
            return ""
        low, high = 0, len(tags) - 1
        while low < high:
            mid = (low + high) // 2
            low, high = (low, mid) if self.has(repo, tags[mid][1], sha) else (mid + 1, high)
        return tags[low][0]

    def status(self, repo, sha):
        """Where one commit stands, in words for the writer."""
        name = package(repo.split("/")[1])
        out, when = self.released(name), self.json(f"{API}{repo}/commits/{sha}")["commit"]["committer"]["date"][:19]
        day = when[:10]
        tags, where = self.tags(repo), self.installs(name, out)
        lines = ", ".join(f"{c} installs {v} from {out[v][:10]}" if v else f"{c} does not list it" if v == "" else f"{c} has no release that fits" for c, v in where.items())
        if not out:
            return f"not on PyPI, so in no channel (merged on {day})"
        first = self.first(repo, sha, tags)
        if first:
            # a higher number that came out before the first release with the change is from another line, and doesn't have it
            got = [c for c in CHANNELS if where[c] and where[c] >= first and out[where[c]] >= out.get(first, "")]
            word = "released as " + str(first)
        else:
            newest = max(out, key=lambda v: out[v])
            if out[newest] < when:
                return f"merged on {day}, but not released: the newest release, {newest}, came out on {out[newest][:10]} ({lines})"
            got = [c for c in CHANNELS if where[c] and out[where[c]] >= when]
            word = f"merged on {day}; judged by when the releases came out, since its tags can't tell"
        if not any(where.values()):
            return f"{word}, but in no channel ({lines})"
        for c, said in (("stable", "in stable"), ("testing", "in testing, not yet in stable"), ("alpha", "in alpha only")):
            if c in got:
                return f"{said}: {word} ({lines})"
        return f"{word}, but in no channel yet ({lines})"

    def pages(self, repo):
        """[(title, words)] of what the books say about one part."""
        name, out = repo.split("/")[1], []
        beta = [(p, t) for p, t in self.books["beta"].items() if re.search(rf"(^|[\s,]){re.escape(repo)}(:|,|$)", hint(t).get("source", ""), re.I)]
        share = lambda t: (lambda src: src.count(repo.lower() + ":") / max(1, src.count(",") + 1))(hint(t).get("source", "").lower())
        beta.sort(key=lambda pt: (share(pt[1]), name in pt[0]), reverse=True)        # the pages most about this part first
        out += [(f"The beta technical manual, {p} – {hint(t).get('covers', '')}", bare(t)[:PAGE]) for p, t in beta[:PAGES]]
        for book, what in (("manual", "The technical manual"), ("messages", "The messages on the bus")):
            found = sorted(((t.count(name), p, t) for p, t in self.books[book].items() if t.count(name) >= 3 or package(name) == package(p.rsplit("/", 1)[-1][:-3])),
                           key=lambda x: (package(name) == package(x[1].rsplit("/", 1)[-1][:-3]), x[0]), reverse=True)
            out += [(f"{what}, {p}", bare(t)[:PAGE]) for _, p, t in found[:1]]
        return out

    def spec_of(self, repo):
        """What the specifications say about the roles one part plays: its rows in the adoption table and their entries in the changelog."""
        name, text = repo.split("/")[1], self.books["specs"].get("appendix/adoption.md", "")
        roles = [line for line in text.splitlines() if f"`{name}`" in line]
        ids = sorted({m for line in roles for m in re.findall(r"\b([A-Z]+(?:-[A-Z]+)*-\d)\b", line)})
        rows = [line for line in text.splitlines() if any(f"OVOS-{i} " in line or f"OVOS-{i}|" in line.replace(" ", "") for i in ids)]
        log = self.books["specs"].get("CHANGELOG.md", "")
        entries = [m[0][:3000] for i in ids for m in re.finditer(rf"^## OVOS-{re.escape(i)} .*?(?=^## |\Z)", log, re.M | re.S)]
        return "\n".join(roles + rows + entries)[:SPEC]

    def about(self, repo, shas=()):
        """What the sources say about one part, and where each of its changes stands."""
        out = [f"ABOUT {repo}"]
        name = package(repo.split("/")[1])
        if repo.lower() == SPECS.lower():
            return "\n\n".join(out + ["These are the specifications. A change merged here is a change to a draft specification, not to what OVOS does."])
        where = self.installs(name, self.released(name))
        out.append("On the channels: " + "; ".join(f"{c} {'installs ' + str(v) if v else 'does not list it' if v == '' else 'has no release that fits'}" for c, v in where.items()))
        for sha in shas:
            try:
                out.append(f"The change {sha}: {self.status(repo, sha)}")
            except OvosUnread as why:
                out.append(f"The change {sha}: where it stands could not be read ({why})")
        if spec := self.spec_of(repo):
            out.append("In the specifications (drafts):\n" + spec)
        out += [f"{title}:\n{words}" for title, words in self.pages(repo)]
        return "\n\n".join(out)

    def proposal(self, number):
        """What an open proposal says, and what it changes."""
        p = next((p for p in self.proposals if p["number"] == number), None)
        if not p:
            return ""
        files = self.json(f"{API}{SPECS}/pulls/{number}/files?per_page=50")
        diff = "\n".join(f"--- {f['filename']}\n{(f.get('patch') or '')[:2500]}" for f in files[:8])[:8000]
        return f"A PROPOSAL, an open pull request to the specifications: not decided.\n#{number} {p['title']}, opened {p['opened']}\n\n{p['body']}\n\n{diff}"


if __name__ == "__main__":
    know = Ovos()
    print(know.about(sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else know.basics())
