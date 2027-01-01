"""Builds the paper: _posts/*.md and the channels -> _site/.

    python scripts/build.py [channels.json]

A post is Markdown with front matter, like OpenVoiceOS' blog: title, excerpt, date, kind, author
(a person's name, for signed pieces). A weekly issue (kind: issue) also has:
  week: the dates it covers          with: [7, 12]  the approved submissions it prints, by issue number
  pan: {total, moved, bright, label}  the picture beside the lead story, or
  bars: {title, names: [a, b], rows: [[label, a, b], ...], note}  bars in two parts
A file in _drafts/ (issue-2.md) is a proof: built as proof-issue-2.html, which nothing links to and search
engines are asked to leave out, until scripts/print_draft.py makes it a post. The first draft is also this-issue.html, the issue
being made. A line {{story 12}} in a draft prints stories/12.md there (scripts/stories.py).
In a weekly issue the text before the first ## is the lead story, and {{channels}} is the assay office.
"""
import json
import math
import re
import shutil
import sys
from datetime import date, datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path

import markdown
import nh3
import yaml

import stories

ROOT = Path(__file__).resolve().parent.parent
TAGS = nh3.ALLOWED_TAGS - {"map", "area"}


def load(path):
    text = stories.compose(path.read_text(), path.parent.parent)
    _, front, body = text.split("---\n", 2) if text.startswith("---\n") else (0, "", text)
    post = yaml.safe_load(front) or {}
    day = post["date"] if isinstance(post["date"], date) else date.fromisoformat(str(post["date"])[:10])
    return {**post, "day": day, "slug": path.stem, "body": body.strip(), "kind": post.get("kind", "issue")}


def posts(root):
    """The printed posts, newest first: _posts, and the queued ones a weekly issue has taken in."""
    out = [load(p) for p in (root / "_posts").glob("*.md")]
    taken = {n: p for p in out for n in p.get("with") or []}
    for path in (root / "queue").glob("*.md"):
        post = load(path)
        if post.get("issue") in taken:
            post["day"] = taken[post["issue"]]["day"]
            out.append(post)
    return sorted(out, key=lambda p: (p["day"], p["kind"] == "issue", p["slug"]), reverse=True)


def proofs(root, every):
    """The drafts, each with the approved texts it will print."""
    waiting = [load(p) for p in (root / "queue").glob("*.md")]
    for path in sorted((root / "_drafts").glob("*.md")):
        post = {**load(path), "file": path.name}
        post["slug"] = f"proof-{path.stem}"
        guests = [{**g, "slug": f"proof-{g['slug']}"} for g in waiting if g.get("issue") in (post.get("with") or [])]
        yield post, guests, [*guests, *every]


def html(text):
    """Markdown to clean HTML. Guests' texts go through here too, so no script or style gets by."""
    raw = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "smarty"])
    raw = nh3.clean(raw, tags=TAGS, url_schemes={"http", "https", "mailto"}, link_rel="noopener")
    raw = re.sub(r'<p><img[^>]*src="images/photos/([a-z0-9-]+)\.jpg"[^>]*></p>', photo, raw)
    return raw.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")


def photo(m):
    """An old photo that stands alone in its paragraph: what data/photos.json says about it goes under it."""
    p = json.loads((ROOT / "data/photos.json").read_text()).get(m[1])
    if not p:
        return m[0]
    return (f'<figure class="photo"><img src="images/photos/{m[1]}.jpg" alt="{escape(p["about"])}" width="{p["width"]}" height="{p["height"]}" loading="lazy">'
            f'<figcaption>{escape(p["about"])}, {escape(p["year"])}. <small>{"Somebody has sneaked in. Can you find them? The real photo: " if p.get("guests") else ""}<a href="{escape(p["source"])}">{escape(p["credit"][:1].upper() + p["credit"][1:])}</a></small></figcaption></figure>')


def sections(text, fill=lambda t: t):
    """## parts as sections named after their heading, with each ### in it as an article."""
    out = []
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        head, _, body = part.partition("\n")
        intro, *items = re.split(r"^### ", body, flags=re.M)
        name = re.sub(r"[^a-z]+", "-", head.split(":")[0].lower()).strip("-")
        out.append(f'<section class="w {name}"><h2>{html(head)[3:-4]}</h2>{fill(html(intro))}'
                   + (('<div class="items">' + "".join(f"<article>{fill(html('### ' + i))}</article>" for i in items) + "</div>")
                      if items else "") + "</section>")
    return "".join(out)


def pan(total, moved, bright, label):
    """A gold pan with a grain for each package: bright, other moved, and the rest."""
    grains = []
    for i in range(total):
        r, t = math.sqrt((i + .5) / total), i * 2.39996
        x, y = 260 + r * 204 * math.cos(t), 252 + r * 160 * math.sin(t)
        size, color = (10.5, "#ffd84a") if i < bright else (8.5, "#c48f12") if i < moved else (5, "#7a735f")
        dots = []
        for a in range(7):
            q, m = a / 7 * math.tau + i, size * (.82 + .3 * abs(math.sin(i * 3.1 + a * 2.3)))
            dots.append(f"{x + m * math.cos(q):.1f},{y + m * math.sin(q):.1f}")
        grains.append(f'<polygon points="{" ".join(dots)}" fill="{color}"/>')
    text = lambda y, b, rest: (f'<text x="260" y="{y}" text-anchor="middle" fill="#16130c" font-size="19">'
                               f'<tspan font-weight="700">{escape(b)}</tspan> {escape(rest)}</text>')
    return (f'<svg viewBox="0 0 520 500" role="img" aria-label="{escape(f"A gold pan with {total} grains, one per package. {moved} moved, {bright} of them: {label}.")}">'
            '<ellipse cx="260" cy="262" rx="250" ry="206" fill="#16130c"/><ellipse cx="260" cy="250" rx="250" ry="204" fill="#4b4637"/>'
            '<ellipse cx="260" cy="252" rx="222" ry="178" fill="#2b271d"/>' + "".join(grains)
            + text(30, f"{total} grains,", "one per package on alpha")
            + text(488, f"Bright: {bright}", f"{label} · Dark gold: {moved - bright} others moved") + "</svg>")


def bars(title, names, rows, note=""):
    """A bar in two parts for each row, with the sum after it."""
    most = max(a + b for _, a, b in rows)
    part = lambda n, kind: f'<i class="{kind}" style="width:{n / most * 100:.2f}%"></i>' if n else ""
    line = lambda label, a, b: (f'<tr><th scope="row">{escape(str(label))}</th><td><span>{part(a, "a")}{part(b, "b")}</span></td>'
                                f'<td>{a + b}<span class="sr"> ({a} {escape(names[0])}, {b} {escape(names[1])})</span></td></tr>')
    return (f'<figure class="bars"><figcaption><b>{escape(title)}</b><br><i class="a"></i> {escape(names[0])} <i class="b"></i> {escape(names[1])}</figcaption>'
            f'<table><tbody>{"".join(line(*row) for row in rows)}</tbody></table>{f"<small>{escape(note)}</small>" if note else ""}</figure>')


def day(d):
    return f"{d.day} {d:%B %Y}"


def core(spec):
    m = re.match(r">=(\d+\.\d+)[\w.]*,<(\d+)\.(\d+)", spec)
    if not m:
        return ""
    low, high = m[1], f"{m[2]}.{m[3]}"
    return f"ovos-core {low}.x" if int(high.split(".")[1]) == int(low.split(".")[1]) + 1 else f"ovos-core {low} and up, below {high}"


def assay(data):
    """The three channels side by side."""
    cells = []
    for name, c in data["channels"].items():
        big = [m["package"] for m in c["moved"] if m["big"]]
        n = len(c["moved"]) + len(c["added"]) + len(c["removed"])
        says = [f"{len(c[k])} {k}: {', '.join(c[k])}." for k in ("added", "removed") if c[k]]
        if big:
            says.append(f"Bigger steps: {', '.join(big)}.")
        if core(c["core"]):
            says.append(core(c["core"]) + ".")
        if not n and c["last"]:
            says.append(f"Last changed {day(date.fromisoformat(c['last']))}.")
        cells.append(f"<div><h3>{name.capitalize()}</h3><b>{f'{n} moved' if n else 'No change'}</b>"
                     f"<p>{escape(' '.join(says))}</p></div>")
    return (f'<div class="assay">{"".join(cells)}</div><p class="s">Counted from the channel lists in '
            f'<a href="https://github.com/OpenVoiceOS/ovos-releases">OpenVoiceOS/ovos-releases</a>, '
            f'{day(date.fromisoformat(data["from"]))} to {day(date.fromisoformat(data["to"]))}.</p>')


def content(post, site, every, root, channels=None):
    kind = site["kinds"].get(post["kind"], "")
    if post["kind"] != "issue":
        who = post.get("author") or {}
        name = escape(who.get("name", ""))
        by = (f'By <a href="{escape(who["url"])}">{name}</a> · ' if str(who.get("url", "")).startswith("https://github.com/")
              else f"By {name} · " if name else "")
        ai = f'<p class="s">Help from AI: {escape(post["ai"])}</p>' if post.get("ai") else ""
        made = '<p class="s">Written by a template from the channel lists.</p>' if post["kind"] == "stop-press" else ""
        return (f'<article class="w plain"><p class="s">{by}{kind} · {day(post["day"])}</p><h1>{escape(post["title"])}</h1>'
                f'<p><strong>{escape(post.get("excerpt", ""))}</strong></p>{html(post["body"])}{ai}{made}</article>')
    lead, _, rest = post["body"].partition("\n## ")
    kept = root / "data" / f"{post['slug']}.json"     # an issue keeps the channels as they were
    office = assay(json.loads(kept.read_text())) if kept.exists() else assay(channels) if channels else ""
    fill = lambda t: t.replace("<p>{{channels}}</p>", office)
    picture = pan(**post["pan"]) if post.get("pan") else bars(**post["bars"]) if post.get("bars") else ""
    own = [p for p in every if p.get("issue") in (post.get("with") or [])]
    return (f'<div class="w date"><span>{escape(str(post.get("number", kind)))}</span><span>{escape(str(post.get("week", day(post["day"]))))}</span>'
            f'<span>Written by AI from code and data</span></div>'
            f'<div class="lead"><div class="w{" has-pan" if picture else ""}"><div><h1>{escape(post["title"])}</h1>{html(lead)}</div>'
            f'{f"<div>{picture}</div>" if picture else ""}</div></div>{sections("## " + rest, fill) if rest else ""}'
            + (f'<section class="w"><h2>In your own words</h2>{cards(own, site)}</section>' if own else ""))


def cards(some, site):
    return '<ul class="cards">' + "".join(
        f'<li><span class="s">{site["kinds"].get(p["kind"], "")} · {day(p["day"])}</span><h3><a href="{p["slug"]}.html">{escape(p["title"])}</a></h3>'
        f'<p>{escape(p.get("excerpt", ""))}</p></li>' for p in some) + "</ul>"


def slip(link, s, number):
    """What a reader sees when pointing at a link to GitHub: scripts/slips.py looked it up."""
    row = lambda name, value: f"<dt>{name}</dt><dd>{escape(str(value))}</dd>" if value else ""
    text = f"<p>{escape(s['text'])}</p>" if s.get("text") else ""
    if s["kind"] == "commit":
        head, stamp = "Assay slip", s["done"]
        rest = text + f"<dl>{row('Dug from', s['repo'])}{row('Weighed', day(date.fromisoformat(s['date'])))}{row('Mark', s['sha'])}</dl>"
    elif s["kind"] == "repo":
        head, stamp = "Claim deed", s["type"] or "Claim"
        rest = text + f"<dl>{row('Lies at', s['repo'])}{row('Languages', s['languages'])}{row('Licence', s['license'])}{row('Staked in', s['since'])}</dl>"
    else:
        head, stamp = ("Company papers", "Outfit") if s.get("group") else ("Miner’s licence", "Digger")
        more = f" and {s['count'] - len(s['shelf'])} more" if s["count"] > len(s["shelf"]) else ""
        rest = (f"<dl>{row('Known as', s['login'] if s['login'] != s['title'] else '')}"
                f"{row('On Klondike’s shelf', ', '.join(s['shelf']) + more)}"
                f"{row('In this paper', ', '.join(s['here']) if not s['shelf'] else '')}</dl>")
    return (f'<div class="slip {s["kind"]}" id="slip-{number}" role="tooltip" hidden><div><small>{head}</small><strong>{escape(s["title"])}</strong>'
            f'{rest}<b class="stamp">{escape(stamp)}</b><small>Click to open it on GitHub</small></div></div>')


def with_slips(body, slips):
    """The body with its GitHub links tied to their slips, and the slips after it."""
    made = {}

    def tie(m):
        if m[1] not in slips:
            return m[0]
        made.setdefault(m[1], len(made) + 1)
        return f'<a href="{m[1]}" data-slip="slip-{made[m[1]]}" aria-describedby="slip-{made[m[1]]}"'

    body = re.sub(r'<a href="(https://github\.com/[^"]+)"', tie, body)
    return body, "".join(slip(u, slips[u], n) for u, n in made.items()) + ('<script src="slips.js" defer></script>' if made else "")


def masthead(site):
    """The title, with its first part small above the rest when site.yaml asks for it."""
    over = site.get("over", "")
    if not over or not site["title"].startswith(over + " "):
        return escape(site["title"])
    return f'<small>{escape(over)}</small> {escape(site["title"][len(over) + 1:])}'


def page(site, title, body, about="", path="", proof=""):
    body, slips = with_slips(body, site.get("slips", {}))
    full = site["title"] if not title else f"{title} – {site['title']}"
    about = escape(about or site["description"])
    links = "".join(f'<a href="{escape(u)}">{escape(n)}</a>' for n, u in site["links"].items())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(full)}</title>{'<meta name="robots" content="noindex">' if proof else ""}<meta name="description" content="{about}">
<link rel="canonical" href="{site['url']}{path}"><link rel="icon" href="icon.png">
<meta property="og:title" content="{escape(full)}"><meta property="og:description" content="{about}"><meta property="og:image" content="{site['url']}preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta property="og:url" content="{site['url']}{path}">
<link rel="alternate" type="application/rss+xml" title="{escape(site['title'])}" href="feed.xml"><link rel="stylesheet" href="style.css"></head><body>{proof}
<header class="w"><div class="mast"><a class="name" href="./">{masthead(site)}</a><p>{escape(site['motto'])}</p></div>
<nav><a href="./">Latest issue</a><a href="channels.html">The assay office</a><a href="archive.html">Old papers</a><a href="{escape(site['write'])}">Write for the paper</a><a href="{escape(site['tip'])}">Suggest a story</a><a href="feed.xml">RSS</a></nav></header>
<main>{body}</main>
<footer><div class="w"><h3>How this paper is made</h3><p>OVOS Klondike Mercantile finds what is new, OVOS Atlas reads the code, and an AI writes it up. Links in the text go to the change itself. Signed pieces are written by the people who sign them.</p>
<p>Something wrong about your work, or would you rather not be mentioned? <a href="{escape(site['wrong'])}">Tell us</a> and we will put it right in print.</p><nav>{links}<a href="{site['repo']}">Source</a></nav></div></footer>{slips}</body></html>
"""


def feed(site, every):
    full = lambda h: re.sub(r'(src|href)="(?!https?:|mailto:|#)', rf'\1="{site["url"]}', h)
    when = lambda d: format_datetime(datetime(d.year, d.month, d.day, 6, tzinfo=timezone.utc))
    items = "".join(f"<item><title>{escape(p['title'])}</title><link>{site['url']}{p['slug']}.html</link>"
                    f"<guid>{site['url']}{p['slug']}.html</guid><pubDate>{when(p['day'])}</pubDate>"
                    f"<category>{escape(site['kinds'].get(p['kind'], ''))}</category><description>{escape(full(html(p['body'].replace('{{channels}}', ''))))}</description></item>"
                    for p in every[:30])
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{escape(site["title"])}</title>'
            f'<link>{site["url"]}</link><description>{escape(site["description"])}</description><language>en</language>'
            f'<atom:link href="{site["url"]}feed.xml" rel="self" type="application/rss+xml"/>{items}</channel></rss>\n')


def channel_page(data):
    parts = []
    for name, c in data["channels"].items():
        rows = "".join(f"<tr><td>{escape(m['package'])}</td><td><code>{escape(m['from'] or 'any')}</code></td><td><code>{escape(m['to'] or 'any')}</code></td></tr>"
                       for m in sorted(c["moved"], key=lambda m: (not m["big"], m["package"])))
        if rows:
            parts.append(f'<h2>Moved on {name}</h2><p>The bigger steps come first.</p><div class="scroll"><table><thead><tr><th>Package</th><th>Before</th><th>Now</th></tr></thead><tbody>{rows}</tbody></table></div>')
    return (f'<section class="w"><h2>The assay office</h2><p>What OpenVoiceOS\' three channels weigh right now. This page is made every day from the channel lists, without any AI.</p>{assay(data)}</section>'
            + (f'<section class="w">{"".join(parts)}</section>' if parts else ""))


def album(joke):
    known = json.loads((ROOT / "data/photos.json").read_text())
    return '<div class="album">' + "".join("<div>" + html(f"![{p['about']}](images/photos/{name}.jpg)") + f"<code>![{escape(p['about'])}](images/photos/{name}.jpg)</code></div>"
                                           for name, p in known.items() if p.get("joke", False) == joke) + "</div>"


def type_case(root):
    """Every picture in static/art with the line that puts it in an article."""
    shown = []
    for path in sorted((root / "static/art").glob("*.svg")):
        about = re.search(r"<title>(.*?)</title>", path.read_text())[1]
        shown.append(f'<li><img src="art/{path.name}" alt="{about}"><p>{about}</p><code>![{about}](art/{path.name})</code></li>')
    return (f'<section class="w"><h2>The type case</h2><p>The pictures this paper prints with. They are our own drawings, under the same licence as the rest of the paper. '
            f'Put the line under a picture in an article, and it stands beside the text.</p><ul class="cards case">{"".join(shown)}</ul></section>'
            + '<section class="w"><h2>The old album</h2><p>Photos and prints from the years of the gold rush, from Wikimedia Commons and the University of Calgary, where they are marked as public domain. '
            'Mark 1, Mark II or the OVOS egg has sneaked into each of them. The link under a picture leads to the real one. '
            'Put the line in a paragraph of its own, and the caption and the credit come by themselves.</p>' + album(False) + "</section>"
            + '<section class="w"><h2>The album that never was</h2><p>Jokes of our own, and they say so under the picture.</p>' + album(True) + "</section>")


def told(post, root, site):
    """Where to correct a proof: the news on its proof issue, or in the file; each story in its own issue."""
    own = " · ".join(f'<a href="{site["repo"]}/issues/{n}">{escape(stories.parts((root / f"stories/{n}.md").read_text())[0])}</a>'
                     for n in stories.spots((root / "_drafts" / post["file"]).read_text()) if n.isdigit() and stories.find(n, root))
    return (f'<a href="{site["repo"]}/issues?q=is%3Aopen+label%3Aproof">Correct the news on its proof issue</a> · <a href="{site["repo"]}/edit/main/_drafts/{post["file"]}">or in the file</a>'
            + (f"<br>Each story is corrected in its own issue: {own}" if own else "") + f' · <a href="{stories.BOARD}">The board</a> decides what goes in')


def waiting_page(root, site, chosen=None):
    """This issue before it is begun: what is under This issue on the board, or, when the board can't be read, the stories that are written."""
    board = f'<a href="{stories.BOARD}">the board</a>'
    names = [n for n in chosen if stories.find(n, root)] if chosen is not None else stories.waiting(root)
    rows = "".join(f'<li><a href="{site["repo"]}/issues/{n}">{escape(stories.parts((root / f"stories/{n}.md").read_text())[0])}</a></li>' for n in names)
    says = "These stories are under This issue on " + board if chosen is not None else "These stories are written, and wait for a place on " + board
    return (f'<section class="w"><h2>This issue is not begun</h2><p>The next issue is put together when there is enough to tell.'
            + (f' {says}:</p><ul>{rows}</ul>' if rows else f' Nothing is chosen for it yet on {board}.</p>') + "</section>")


def build(root=ROOT, channels=None, out=None, look=None):
    site, every = yaml.safe_load((root / "site.yaml").read_text()), posts(root)
    known = root / "data/slips.json"
    site["slips"] = json.loads(known.read_text()) if known.exists() else {}
    out = out or root / "_site"
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(root / "static", out)
    shutil.copy(root / "icon.png", out)
    if (root / "images").exists():
        shutil.copytree(root / "images", out / "images")
    write = lambda name, text: (out / name).write_text(text)
    for p in every:
        write(f"{p['slug']}.html", page(site, p["title"], content(p, site, every, root), p.get("excerpt", ""), f"{p['slug']}.html"))
    this = None
    for post, guests, all_of_them in proofs(root, every):
        note = f'<p class="proof"><b>Proof</b> Not printed yet. {told(post, root, site)}</p>'
        for p in (post, *guests):
            write(f"{p['slug']}.html", page(site, p["title"], content(p, site, all_of_them, root, channels), p.get("excerpt", ""), f"{p['slug']}.html", note))
        if this is None:
            this = post
            write("this-issue.html", page(site, "This issue", content(post, site, all_of_them, root, channels), post.get("excerpt", ""), "this-issue.html",
                                          f'<p class="proof"><b>This issue</b> Not printed yet. {told(post, root, site)}</p>'))
    if this is None:
        chosen = stories.board(look, root) if look else None
        write("this-issue.html", page(site, "This issue", waiting_page(root, site, chosen and chosen["this"]), path="this-issue.html", proof='<p class="proof"><b>This issue</b> Not begun yet</p>'))
    now = next((p for p in every if p["kind"] == "issue"), None)
    fresh = [p for p in every if p is not now and now and p["day"] >= now["day"]]
    rest = [p for p in every if p is not now and p not in fresh]
    front = content(now, site, every, root) if now else ""
    if fresh:
        front = f'<section class="w"><h2>Just in</h2>{cards(fresh, site)}</section>' + front
    if rest:
        front += f'<section class="w"><h2>Earlier</h2>{cards(rest[:6], site)}</section>'
    write("index.html", page(site, "", front))
    write("archive.html", page(site, "Old papers", f'<section class="w"><h2>Old papers</h2>{cards(every, site)}</section>', path="archive.html"))
    write("channels.html", page(site, "The assay office", channel_page(channels) if channels else
                                '<section class="w"><h2>The assay office</h2><p>Closed right now.</p></section>', path="channels.html"))
    write("feed.xml", feed(site, every))
    write("art.html", page(site, "The type case", type_case(root), "The clip art of the paper, free to use.", "art.html"))
    return every


if __name__ == "__main__":
    from slips import get
    print(len(build(channels=json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else None, look=get)), "posts")
