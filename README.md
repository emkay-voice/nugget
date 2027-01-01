# <img src='https://raw.githubusercontent.com/emkay-voice/nugget/main/icon.png' card_color='#1E2735' width='50' height='50' style='vertical-align:bottom'/> OVOS Klondike Nugget

**A paper about OpenVoiceOS** – at **[emkay.ai/nugget](https://emkay.ai/nugget/)**, with
[RSS](https://emkay.ai/nugget/feed.xml). New skills and plugins, changes you may notice, and what moved on
the stable, testing and alpha channels.

It belongs with [OVOS Klondike Mercantile](https://emkay.ai/klondike/), which finds everything made for
OpenVoiceOS, and [OVOS Atlas](https://emkay.ai/atlas/), which reads the code. The name is from the
newspaper of the gold rush: The Klondike Nugget was printed in Dawson City from 1898 to 1903.

## What is in it

| | |
|---|---|
| **The lead story** | the most important news |
| **Pay dirt** | changes you may notice |
| **The assay office** | what moved on OpenVoiceOS' channels – [also every day](https://emkay.ai/nugget/channels.html) |
| **Stop press** | a new stable or testing, or something that breaks, as soon as it is known |
| **Stake of the week** | one skill or plugin, looked at properly |
| **New claims** and **New in camp** | new repos, and a welcome to people who are new here |
| **In your own words** | editorials, guest posts and letters |

## Write for the paper

Fill in [the form](https://github.com/emkay-voice/nugget/issues/new?template=write-for-the-nugget.yml). Your
text is printed as you wrote it, under your name, once the editor has said yes.

Is there a skill, a plugin, a repo or a person you would like to read about?
[Suggest a story](https://github.com/emkay-voice/nugget/issues/new?template=tip.yml). We only write about a person who has said yes.

Something wrong, or would you rather not be mentioned?
[Tell us](https://github.com/emkay-voice/nugget/issues/new?template=wrong.yml).

## Who writes it

The news is written by an AI from the code, the commits and the data in Klondike and Atlas, and every item links to the change itself.
The assay office is counted by a script. Signed pieces are written by the people who sign them.

Every Friday morning `scripts/collect.py` gathers what is new, without any AI. If there is enough to tell (something the editor has put
under This issue on the board, five changes a user would notice, one big story, or four weeks since the last issue), `scripts/writer.py` lets Claude
write a draft, and a second time lets it check each text against the code. A text with a number or a name that its source
does not have is dropped. Claude has no tools and no access to anything here, and no key is stored: GitHub signs in for this repo alone.

The writer knows OpenVoiceOS itself, not only the commit. `scripts/ovos.py` reads it fresh each time, and writes nothing about OVOS
down here: what OVOS is, from [the beta technical manual](https://github.com/OpenVoiceOS/beta-technical-manual), the glossary and list of
[the specifications](https://github.com/OpenVoiceOS/architecture) with how far OVOS follows each, their open proposals, the channels in
[ovos-releases](https://github.com/OpenVoiceOS/ovos-releases) and [the blog](https://blog.openvoiceos.org/). For each story it adds what
[the technical manual](https://github.com/OpenVoiceOS/ovos-technical-manual), the beta, the specifications and
[the messages on the bus](https://github.com/OpenVoiceOS/message_spec) say about that part, and works out where each change stands: in stable,
in testing or in alpha only, merged but not released, in a specification (all of them are drafts) or only proposed. A new proposal or a change
to a specification can be news too. If a source can't be read there is no draft, and when a source seems wrong or old, the report says so.
`python scripts/ovos.py OpenVoiceOS/ovos-skill-alerts <commit>` shows what the writer is told.
Nothing is printed before the editor says yes. While a draft waits, the Friday run adds the latest news to it and leaves
the rest alone, so corrections are safe.

## For the editor

- **[The board](https://github.com/orgs/emkay-voice/projects/3)** decides what goes in. Its columns are Proof, This issue, Next issue,
  Drafted, Ideas and Printed, as Emkay Out Loud's. What stands under This issue, in that order, is what
  [This issue](https://emkay.ai/nugget/this-issue.html) shows and what is printed; the top story is the lead, and a stake of the week stands
  after the assay office. A reader's suggestion lands in Ideas, and moving it is the yes. There is no fixed day: the Friday run makes an issue
  when there is enough to tell, and something under This issue is enough. It takes what is there first, adds the news, and only picks a lead
  story and a stake itself when you haven't. After printing, the cards go to Printed and Next issue moves up.
  `tools/out_loud.py nugget` in [emkay-voice/design](https://github.com/emkay-voice/design) carries the board over to the milestones here
  (`.github/workflows/board.yml`). GitHub tells nobody when a card is moved by hand; the board follows within a quarter of an hour, or at once
  with Run workflow.
- A submission (a signed piece) has a card too, but is only printed as it was sent: it needs `approved` and a place under This issue, and is then
  named in `with:`. `publish now` prints it at once. A text changed after that needs the label again.
- **A story lives in its own issue**, from the idea until it is printed: the lead story, the stake of the week and a story from an idea.
  News (pay dirt, new claims, new in camp) has none; it is corrected on the proof issue. An idea is an issue with the label `idea`,
  and a reader's suggestion (`tip`) is one too. What you write under it before it is written is notes for the writer.
- `write a draft` on an idea has the story written into `stories/12.md` (for issue 12). It stands in the issue, its headline becomes
  the issue's title, with the first title in brackets, and the issue gets `drafted`. After that a comment in the issue puts it right,
  in the same way as on the proof issue. Put the label on again to have it written anew, built on what you have put right.
  A story about a person is only written when the suggestion says it is that person, or you write in the issue that they have said yes.
- A written story goes to Drafted, and into the issue when you move it under This issue. The lead story and the stake the Friday run writes
  itself get an issue and a card each. This issue is not on the front page, in the feed or in search engines. A draft prints a story where it
  has the line `{{story 12}}`, and follows the board.
- The next issue is a draft in `_drafts/`, such as `issue-2.md`. An issue in this repo, "Proof: issue-2", then links to its proof
  on the site; the proof follows within a few minutes of each correction. `publish now` on that issue prints it, dated today.
- To correct it, write what is wrong in a comment on that issue, in any language: "leave out the one about Spotify", or "the
  alarm story is hard to follow, say first what I'll notice". `scripts/correct.py` has Claude change only those words in the draft,
  and answers with what it changed and what it could not. New words are checked as a new text is: a number, a name or a link
  that neither the story, its sources nor the editor has is left out. Only comments from people who can write in this repo change
  anything; others get no answer, and stay there to be read. Signed pieces are never changed, and the assay office is counted
  by a script. Editing the draft by hand works too. The stories in the issue can be corrected there as well.
- Pictures: `python scripts/art.py owner/repo` copies a repo's icon, `owner/repo:docs/screen.png` a picture
  from it, with the credit. Only from repos with an open license. The site prints them in one ink.
- Clip art: [the type case](https://emkay.ai/nugget/art.html) shows the paper's own drawings with the line that puts each in an
  article. They are drawn by `scripts/clipart.py`, so a new one is a few lines there.
- Old photos: `images/photos/`, public domain, shown in the type case too. `data/photos.json` holds what each shows, who made it and
  where it is from, and the paper prints that under it. The writer gives each issue one that has rested, and at most two drawings.
- Pointing at a link to a commit, a repo or a person on GitHub shows a slip about it. `python scripts/slips.py`
  looks them up into `data/slips.json`; the site does it by itself when it is built.
- A change of stable or testing comes as an issue with a drafted *Stop press*. `publish now` prints it, closing the issue drops it.
- An issue is a file in `_posts/`. `scripts/build.py` tells what its front matter can hold. Printing copies the stories' texts into it,
  so what is printed stays as it was, and closes their issues.

## How it is built

`_posts/*.md` is Markdown with front matter, much like [OpenVoiceOS' blog](https://github.com/OpenVoiceOS/ovos-blogs).

```bash
pip install -r requirements.txt pytest
git clone --filter=blob:none https://github.com/OpenVoiceOS/ovos-releases
python scripts/channels.py ovos-releases > channels.json
python scripts/build.py channels.json      # the site is in _site/
python -m pytest tests
```

Everything that makes it this paper is in `site.yaml` and `static/style.css`.

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/nugget/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
Signed pieces belong to the people who wrote them.

The typefaces are Abril Fatface by TypeTogether and Source Serif 4 by Adobe, both under the
[SIL Open Font License](https://openfontlicense.org/).
