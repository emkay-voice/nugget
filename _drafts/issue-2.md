---
title: "Issue 2 is being dug out"
excerpt: "The program that makes your sound card just work, and more to come."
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

Two people have carried it. [j1nx](https://github.com/j1nx) wrote the first one in May 2021, as a part of OpenVoiceOS' [Buildroot image](https://github.com/OpenVoiceOS/ovos-buildroot). In December 2023 [builderjer](https://github.com/builderjer) gave it a repository of its own, so it could be used on other systems too, and he has looked after it since: 64 of the 66 commits there are his. The latest, from 5 December this year, repairs how the Mark 2 is found and gets its driver. [See the change](https://github.com/OpenVoiceOS/ovos-i2csound/commit/2f1dbe3)

So the next time your Pi says hello through the right speaker, you know whom to thank.
