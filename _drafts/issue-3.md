---
title: "Whose gold is it?"
excerpt: "Most OVOS repositories say clearly what you may do with them. More than one in four do not, or say it where nobody looks. We counted, and had to start by cleaning our own house. Also: how to add a licence in two minutes, and the food table we nearly left in the ground."
date: 2026-12-23
kind: issue
number: Issue 3
with: []
bars:
  title: What GitHub says about 970 repositories
  names: [everyone else, Emkay and andlo]
  rows:
    - [Apache-2.0, 425, 182]
    - [No licence found, 142, 3]
    - [Not recognized, 100, 36]
    - [MIT, 37, 0]
    - [GPL-3.0, 2, 25]
    - [All others, 13, 5]
  note: Klondike as it should have been on 23 December 2026, before we tidied our own. Counted again on 31 December.
week: News from 23 December 2026 to 25 December 2026
news_from: 2026-12-23
news_until: 2026-12-25
---

When you find gold in OpenVoiceOS' hills, may you take it home? A licence is the answer to that. So we went through the 970 repositories on Klondike's shelves and looked at the signs.

The good news first: **607 of them are Apache-2.0**, the licence OpenVoiceOS itself uses. Use it, change it, build on it, and keep the notices. That is a strong common ground, and it makes most parts easy to put together.

Then there are 281 where GitHub cannot tell. In 136 there is a licence, but not in words GitHub recognizes. In 145 it finds none at all.

We looked closer at the 142 of them that are not ours. **109 of them do name a licence**, tucked away in the package's setup file. One keeps its licences in a folder of their own, and one says it in its README. That leaves 31 that say nothing. So most people did choose. They only put the sign on the inside of the door.

And us? 36 of the unrecognized ones were ours. In 34 of them, the licence file held a short note *about* the Apache licence and not the licence itself. They were mended the same night we counted. We are printing the numbers from before, since that seemed the fair thing to do.

## We missed a quarter of the mine

In our last issue we said that Klondike had 720 repositories on its shelves. It should have been 970.

Klondike finds repositories by searching GitHub, and GitHub shows at most 1000 results of one search. Ours had grown far past that without us noticing. Klondike also walked past many that have neither "ovos" in the name nor a label that says so. About half of HiveMind was missing, for one.

The best part of the mistake: we wrote that everyone else had dug less this year than in 2024. They dug more, 141 new repositories against 119. In what Klondike can see, it is their best year yet. And not every new hole in December was ours. Two of them belong to OpenVoiceOS.

Klondike now gets all the results, and looks through the whole claim of six organisations. Sorry to all of you we walked past.

## Pay dirt

Changes you may notice, from the code of the last weeks. Most of them reach OpenVoiceOS' alpha channel first.

### Repeating alarms ring again and again

A repeating alarm now rings when it is due, also after you missed or dismissed an earlier one. It rings at the time you name. When you cancel it, every copy goes away. [See the change](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/ffa59b8)

### Fewer sentences start music by mistake

Asking "what song is this" no longer starts a search. Asking to turn the TV off now means stop. Some everyday Spanish and Italian sentences are no longer taken as play requests. With only a radio provider, "tell me a joke" is left alone too. [See the change](https://github.com/OpenVoiceOS/ovos-media-classifier/commit/e2bade5) [and here](https://github.com/OpenVoiceOS/ovos-media-classifier/commit/283e588) [and here](https://github.com/OpenVoiceOS/ovos-media-classifier/commit/07653bf) [and here](https://github.com/OpenVoiceOS/ovos-media-classifier/commit/6c2fe17) [and here](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin/commit/e5cba88) [and here](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin/commit/4baf9e6)

### Stop now works during a search

Say stop while OVOS is still searching, and the search is cancelled. The music no longer starts after you said stop. This works for the search in the same session as your stop. [See the change](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin/commit/64addf3)

### Pairing by sound keeps secrets at home

HiveMind-core (in its `presence` extra) and HiveMind-voice-sat now ask for `hivemind-ggwave` `0.0.6a1` or newer. Older versions could send the pairing password or access key to a public web service when `ggwave-cli` was missing. To pair by sound, server and satellite both need `ggwave-rx` and `ggwave-cli`. [See the change](https://github.com/JarbasHiveMind/HiveMind-core/commit/fa4422d) [and here](https://github.com/JarbasHiveMind/HiveMind-voice-sat/commit/e1b3c42)

### Name the music service in your request

You can say "play Queen on Spotify" or "groove salad on soma fm". The SomaFM, pyradios, Spotify, YouTube, SoundCloud, Bandcamp and Music Assistant providers now search without the service name. When you do not name YouTube, other providers that have it go first. [See the change](https://github.com/OpenVoiceOS/ovos-media-provider-somafm/commit/118346d) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios/commit/890bd20) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-spotify/commit/c56a94d) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-youtube/commit/5cf03ac) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-soundcloud/commit/4a6d8f0) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-bandcamp/commit/96f9a6a) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-mass/commit/c7ecfc1)

### Satellites hold on when the link drops

HiveMind voice satellite, voice relay and mic satellite keep running when the link to the server drops. What you say then does not reach the server. The voice satellite plays an error sound. If the server refuses a satellite for good, it stops. [See the change](https://github.com/JarbasHiveMind/HiveMind-voice-sat/commit/765acd3) [and here](https://github.com/JarbasHiveMind/HiveMind-voice-relay/commit/2319ca1) [and here](https://github.com/JarbasHiveMind/hivemind-mic-satellite/commit/37c58f2)

### You get the news you ask for

"News in spanish" and "world news" now get what you asked for. A request like "TSF Jazz radio" no longer gets a news feed. Your language variant chooses the first feed: `en-GB` gets the BBC. You can set your own with `default_feed`. [See the change](https://github.com/OpenVoiceOS/ovos-media-provider-news/commit/f62f4e6) [and here](https://github.com/OpenVoiceOS/ovos-media-provider-news/commit/3c3c2b3)

### Say "fahrenheit" and the weather follows

Say "fahrenheit" in your weather question and the answer uses it, also for forecasts of several days. Persian now has the right word for it. Saying "celsius" does not change the unit. [See the change](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/22ae1bb)

## The assay office

What the three OpenVoiceOS channels weigh right now.

{{channels}}

## The law of the camp: no licence is not a free licence

![An assayer's scales](art/scales.svg)

It is easy to think that code lying open on GitHub is free to use. It is not. When nothing is said, [the ordinary rules of copyright apply](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository): the one who made it keeps all the rights. Others on GitHub may look at it and fork it there, and not much more.

So the kind person who shares a skill, and forgets the licence, has in fact said *look, but don't touch*. Nobody can safely build on it, translate it or carry it on when its maker moves to other hills.

**It takes two minutes to put right:**

1. Open your repository on GitHub, choose *Add file* and *Create new file*, and call it `LICENSE`.
2. A button for licence templates turns up. Pick one, and save.
3. Write the same name in `pyproject.toml`: `license = "Apache-2.0"`.
4. Mention it at the end of your README, so people see it too.

Which one? For something that is to live among OpenVoiceOS' parts, Apache-2.0 is the easy choice. [Choose a License](https://choosealicense.com/) explains the others in plain words. If other people have written parts of your code, ask them first, because it is theirs too.

Pictures, sounds and data need a licence as well. There, one of the [Creative Commons licences](https://creativecommons.org/share-your-work/) usually fits better than one made for code.

Take Mark 1 and Mark II. Mycroft shared the designs of both, so we could make our own picture of them. A photo that somebody else took of the very same machines still belongs to the one who took it.

![Mark 1 and Mark II on 2nd Avenue, Dawson City](images/photos/marks-in-dawson.jpg)

*This is a newspaper, not a lawyer, and the rules differ from country to country.*

## Three books of tales that crossed the sea

What does a licence do on an ordinary day? Here is one from our own claim.

This summer andlo, who is also behind this paper, made skills that read old fairy tales aloud. In September, three of them turned up in Montréal: the tales of [Andrew Lang](https://github.com/thalovant/ovos-skill-andrew-lang-tales), [Bechstein](https://github.com/thalovant/ovos-skill-bechstein-tales) and [Cosquin](https://github.com/thalovant/ovos-skill-cosquin-tales). [goldyfruit](https://github.com/goldyfruit) uses them in the Story Time hubs of [Thalovant](https://thalovant.com/hubs/), the hosted assistant he makes, and he keeps the copies unchanged and in the open.

He didn't ask first, and he didn't have to. The skills came with the GPL-3.0 licence, and it had already said yes: use it, copy it and pass it on, as long as it stays under the same licence. He told andlo about it, though, and that made andlo both proud and glad.

So a licence saves people from asking. A friendly word is still worth sending.

*The skills themselves moved to Apache-2.0 in November, like the rest of Emkay. The copies are from before that, so they are still GPL-3.0.*

## From the mine: the food table we nearly left in the ground

Emkay has a [Cooking Teacher](https://github.com/emkay-voice/ovos-skill-cooking-teacher). Ask it what has the most protein, and it should answer with the numbers from your own country. Many countries have such a table, made with public money and open for all to look at. But may you put it in a package and pass it on?

For Sweden, France and the United Kingdom the answer was easy to find. For Denmark it was not. The table is called Frida, and its website said that the numbers could be used if you named the source. That is friendly, but it is not a licence.

![A gold pan with nuggets](art/pan.svg)

A single number is a fact, and nobody owns how much protein there is in a carrot. A whole collection is another matter. In the EU, the one who put great work into [making a database](https://europa.eu/youreurope/business/running-business/intellectual-property/database-protection) can have a right to it for 15 years, even when each number in it is free.

So [the Danish package](https://github.com/emkay-voice/ovos-teacher-data-food-dk) was made with everything but the food. The shelves were there, and they were empty.

The day after, the answer turned up. The university behind Frida had put the newest edition in [its data archive](https://doi.org/10.11583/DTU.32312844) half a year before, with **CC BY 4.0** written beside the file: use it, and say where it is from. The gold was free all along. The sign stood one website away.

Several other countries' tables are still waiting for a clear answer. If you make something you want people to use, do them a kindness: put the licence where they find the gold.

## New claims

Klondike lists 6 repositories started since 23 December 2026. All of them come from Emkay and andlo, the people behind this paper, so weigh our enthusiasm accordingly. Started something yourself? [Here is how to get it on the shelf.](https://emkay.ai/klondike/for-maintainers.html)
