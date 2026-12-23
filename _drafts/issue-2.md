---
title: "Issue 2 is being dug out"
excerpt: "The program that makes your sound card just work, a sunken ship from 2019 that sails again, and more to come."
date: 2026-12-23
kind: issue
number: Issue 2
week: In the making
with: []
---

This is a proof. The lead story, the changes you may notice and the new claims come when there is enough to tell.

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

Seven years later the ship sails again. [The sunken ship](https://github.com/emkay-voice/ovos-adventure-plugin-sunken-ship) comes from Emkay, the people behind this paper. It is the same wreck with the same puzzles, now with a picture of every room and in 14 languages. The engine built to play it, [ovos-skill-adventure](https://github.com/emkay-voice/ovos-skill-adventure), has since carried a whole shelf of other adventures. It could be done because Åke gave his game a free licence, so others could build on it.

Thank you, Åke. It is still a fine ship.

## Old diggers, write home

Were you here in the Mycroft days, or in the first years of OpenVoiceOS? Did you make a skill, fix a bug at two in the morning, or answer questions for people who were stuck?

We would love to hear from you. Tell us what you made, what you remember, or what you do now. It does not have to be long. [Write to the paper here](https://github.com/emkay-voice/nugget/issues/new?template=write-for-the-nugget.yml), and it is printed as you wrote it.

The camp fire is still burning, and there is always room for one more.
