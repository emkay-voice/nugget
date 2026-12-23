---
title: "A new gold rush"
excerpt: "327 of the OVOS repositories Klondike knows were started this year, more than in the three years before put together. Most of the digging is done by one gang. Also: the program that makes your sound card just work, and a sunken ship that sails again."
date: 2026-12-23
kind: issue
number: Issue 2
with: []
bars:
  title: New OVOS repositories a year
  names: [everyone else, Emkay and andlo]
  rows:
    - [2020, 30, 0]
    - [2021, 56, 1]
    - [2022, 55, 0]
    - [2023, 70, 0]
    - [2024, 105, 1]
    - [2025, 57, 0]
    - [2026, 82, 245]
  note: Counted in Klondike on 23 December 2026, by the year each repository was started.
news_from: 2026-12-01
week: News from 1 December 2026 to 23 December 2026
news_until: 2026-12-23
---

OVOS Klondike Mercantile has 720 repositories on its shelves. **327 of them were started this year.** That is more than in 2023, 2024 and 2025 put together.

Before anyone buys a shovel: 245 of the 327 come from Emkay and andlo, the people behind this paper. It is mostly one gang, digging very fast. December alone has 120 new holes in the ground, and every one of them is ours.

Take us out, and there is still good news. The others started 82 repositories this year, up from 57 last year, though not as many as the 105 in 2024. And of their 471 repositories, 200 have been worked on this month. The old mines are far from empty.

There are new faces too. Of the 50 other owners in Klondike, 12 put up their first OVOS repository this year. There is room for more: [here is how to get yours on the shelf.](https://emkay.ai/klondike/for-maintainers.html)

*Klondike only sees what is on GitHub today. Repositories that were deleted are not counted, and a few are older than OpenVoiceOS itself, from the Mycroft days.*

## Pay dirt

Changes you may notice, from the code of the last weeks. Most of them reach OpenVoiceOS' alpha channel first.

### Weather for the city you name

Ask about another city and you now get that city's forecast. In the `units` setting, `fahrenheit` now works, and it also changes wind and rain units. With `time_format` set to `full`, you hear 24-hour times. The daily high and low now name the day. [See the change](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/c21c656) [and here](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/e4f245e) [and here](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/d8441e4)

### Stop now clears waiting speech too

When `ovos-audio` gets a stop, it now drops speech and sounds that were still waiting to play. When you stop one skill, `ovos-core` sends the audio stop first. This way, you still hear the skill's spoken reply. [See the change](https://github.com/OpenVoiceOS/ovos-audio/commit/eb17c6a) [and here](https://github.com/OpenVoiceOS/ovos-core/commit/213c605)

### More to find in the control panel

Skills with `settingsmeta` and no page of their own now get a settings page under Skill settings, in the Advanced menu. The Skills page has a search box. Star a page to keep it at the top. You can also back up everything, except downloads, models and caches, with a passphrase. Keep it safe, because the file cannot be opened without it. [See the change](https://github.com/OpenVoiceOS/ovos-control-panel/commit/6d1313b) [and here](https://github.com/OpenVoiceOS/ovos-control-panel/commit/f1aa088) [and here](https://github.com/OpenVoiceOS/ovos-control-panel/commit/9aa8b29)

### Satellite screens now get their own pages

A HiveMind satellite with a screen can now show pages from the weather, DuckDuckGo, Wolfram Alpha and wikiHow skills. The device that runs the GUI service needs `ovos-gui>=1.6.0a1`. Older versions show the satellite's page on the local screen. [See the change](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/7a59139) [and here](https://github.com/OpenVoiceOS/ovos-skill-ddg/commit/080b652) [and here](https://github.com/OpenVoiceOS/ovos-skill-wolfie/commit/813f7ee)

### Revoked HiveMind clients are now disconnected

Revoke a client, and HiveMind also closes its open connection, at its next message or keepalive. The same happens when its access key changes, so give it the new key. Commands that cannot save a change to a client now show an error. [See the change](https://github.com/JarbasHiveMind/HiveMind-core/commit/11ac2e2) [and here](https://github.com/JarbasHiveMind/HiveMind-core/commit/862fab1) [and here](https://github.com/JarbasHiveMind/HiveMind-core/commit/b7c8bf5)

### New Mark II driver and boot logo

The installer now uses `mycroft-sj201-dkms` for sound, buttons and lights on the Mark II and DevKit, and the DevKit fan. With the GUI on, a Mark II shows the OVOS logo while starting. Reboot after installing. The logo has not been tried on a real Mark II yet. [See the change](https://github.com/OpenVoiceOS/ovos-installer/commit/b65fb91) [and here](https://github.com/OpenVoiceOS/ovos-installer/commit/ebdb0b3) [and here](https://github.com/OpenVoiceOS/ovos-installer/commit/a2db51d)

### Load several skills at once

OVOS can now load several skills at the same time, which can shorten startup. To try it, set `skills.parallel_load_workers` in `mycroft.conf` to a number such as `4`. The default is `1`. Measure with your own skills, because not all gain time. [See the change](https://github.com/OpenVoiceOS/ovos-core/commit/5ea542f)

### From the old album

![A group of prospectors](images/photos/prospectors.jpg)

### Six more skills learn Norwegian Bokmål

The skills for alerts, date and time, volume, Wikipedia and naptime now have Norwegian Bokmål, `nb-NO`. So does the one that answers when OVOS does not understand you. The texts were translated by machine. [See the change](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/df514bc) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/aefcccf) [and here](https://github.com/OpenVoiceOS/ovos-skill-volume/commit/73880f6) [and here](https://github.com/OpenVoiceOS/ovos-skill-wikipedia/commit/5124b83) [and here](https://github.com/OpenVoiceOS/ovos-skill-naptime/commit/245fc5b) [and here](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown/commit/f22ee92)

### HiveMind satellites get easier to set up

HiveMind voice-sat now continues after pairing by sound. Voice-relay installs its wake word plugin, the terminal client connects to scanned servers, and mic-satellite sends the `--siteid` site to the server. Setting identity by hand? Use `hivemind-client --app voice-sat set-identity`, or `--app voice-relay`. [See the change](https://github.com/JarbasHiveMind/HiveMind-voice-sat/commit/00ade2c) [and here](https://github.com/JarbasHiveMind/HiveMind-voice-relay/commit/8fa444d) [and here](https://github.com/JarbasHiveMind/HiveMind-cli/commit/b9494c4) [and here](https://github.com/JarbasHiveMind/HiveMind-voice-sat/commit/2440eb1) [and here](https://github.com/JarbasHiveMind/hivemind-mic-satellite/commit/55725b7)

### Better answers about dates and hours

Ask the date and time skill in the past tense about a holiday or 29 February, and you get the last one. The next leap year is the first after this year. Questions like "in two hours" now count real hours when clocks change. [See the change](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/b28b356) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/a95115c) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/2eabe26)

### WikiHow reads you the steps

When the WikiHow skill handles your how-to request directly, it now reads the steps, and you can ask it to stop. A question from another session no longer removes the how-to that is waiting for you. [See the change](https://github.com/OpenVoiceOS/ovos-skill-wikihow/commit/c572d7d) [and here](https://github.com/OpenVoiceOS/ovos-skill-wikihow/commit/e79cf6b)

### Fewer snags on the music trail

With mplayer, radio no longer ends at the first title. With mpv on the older `ovos-audio`, some live streams no longer time out while playing. With the older `ovos-audio`, Chromecast now reports stops from the Cast app, and errors end the track. The `ovos-media-plugin-cli` player no longer stops a newer track by mistake. [See the change](https://github.com/OpenVoiceOS/ovos-media-plugin-mplayer/commit/ed6c31c) [and here](https://github.com/OpenVoiceOS/ovos-media-plugin-mpv/commit/96dde3b) [and here](https://github.com/OpenVoiceOS/ovos-media-plugin-chromecast/commit/dc4b7c3) [and here](https://github.com/OpenVoiceOS/ovos-media-plugin-cli/commit/fdd83db)

## The assay office

What the three OpenVoiceOS channels weigh right now.

{{channels}}

## Stake of the week: the program that makes your sound card just work

Put a sound HAT on a Raspberry Pi, start OpenVoiceOS, and it talks. Behind that is a small script that most people never hear about: **[ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound)**.

When the Pi starts, the script looks for a sound card on the board's I2C bus. It knows the Mark 1 and Mark 2, the ReSpeaker boards, Google's AIY Voice Bonnet, and cards from HiFiBerry and Adafruit, among others. When it finds one, it sets up the driver and the sound levels, and writes down what it found, so other programs can ask.

The script is part of the raspOVOS image, so if you run raspOVOS, you already have it.

Two people have carried it. [j1nx](https://github.com/j1nx) wrote the first one in May 2021, as a part of OpenVoiceOS' [Buildroot image](https://github.com/OpenVoiceOS/ovos-buildroot). In December 2023 [builderjer](https://github.com/builderjer) gave it a repository of its own, and he has looked after it since: 64 of the 66 commits there are his. The latest, from 5 December this year, repairs how the Mark 2 is found and gets its driver. [See the change](https://github.com/OpenVoiceOS/ovos-i2csound/commit/2f1dbe3)

So the next time your Pi says hello through the right speaker, you know whom to thank.

## Gold that still shines: the sunken ship

*“You're trapped inside a sunken ship. You need to get out.”*

That is how it begins. In September 2019, [Åke Forslund](https://github.com/forslund), who worked on Mycroft's core for years, wrote [Underwater Adventure](https://github.com/forslund/underwater-adventure), a small text adventure. Two weeks later he had started on [a Mycroft skill](https://github.com/forslund/underwater-adventure-skill), so you could play it by talking. A wreck, a handful of puzzles, and a few verbs: take, go, use, look.

It turned out to be a very good fit. A voice assistant cannot show you much, but it can tell you that the corridor is dark and wait for you to say what you do.

![A river steamboat](art/steamboat.svg)

Seven years later the ship sails again. [The sunken ship](https://github.com/emkay-voice/ovos-adventure-plugin-sunken-ship) comes from Emkay, the people behind this paper. It is the same wreck with the same puzzles, now with a picture of every room and in 14 languages. The engine built to play it, [ovos-skill-adventure](https://github.com/emkay-voice/ovos-skill-adventure), has since carried a whole shelf of other adventures. It could be done because Åke gave his game a free licence, so others could build on it.

Thank you, Åke. It is still a fine ship.

## New claims

Klondike lists 120 repositories started since 1 December 2026. All of them come from Emkay and andlo, the people behind this paper, so weigh our enthusiasm accordingly. Started something yourself? [Here is how to get it on the shelf.](https://emkay.ai/klondike/for-maintainers.html)

## Old diggers, write home

![A coffee pot over the camp fire](art/coffee.svg)

Were you here in the Mycroft days, or in the first years of OpenVoiceOS? Did you make a skill, fix a bug at two in the morning, or answer questions for people who were stuck?

We would love to hear from you. Tell us what you made, what you remember, or what you do now. It does not have to be long. [Write to the paper here](https://github.com/emkay-voice/nugget/issues/new?template=write-for-the-nugget.yml), and it is printed as you wrote it.

The camp fire is still burning, and there is always room for one more.
