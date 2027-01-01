---
date: "2027-01-01"
kind: "issue"
number: "Issue 4"
week: "News from 25 December 2026 to 1 January 2027"
news_from: "2026-12-25"
news_until: "2027-01-01"
pan: {"total": 174, "moved": 38, "bright": 0, "label": "bigger steps"}
with: []
---

{{story 18}}

{{story 3}}

{{story 19}}

{{story 20}}

{{story 21}}

## Pay dirt

Changes you may notice, from the code of the last weeks. Most of them reach OpenVoiceOS' alpha channel first.

### Pick your wake word in the installer

The `ovos-installer` now lets you choose Hey Mycroft (the default), Hey Scout, Hey Kit or Sheila, on every profile with a microphone. To change it on an existing install, run the installer again. The wake word models were measured with synthetic voices only. This change is merged. [See the change](https://github.com/OpenVoiceOS/ovos-installer/commit/b0544ec)

### Cancel one alarm, keep the others

![A coffee pot over the camp fire](art/coffee.svg)

Ask to cancel an alarm by its clock time, and other alarms now stay. If you do not say morning or evening and both have one, it asks which. This is in alpha only, in `ovos-skill-alerts` `0.14.13a1`. Stable still has `0.1.28`. [See the change](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/a5f1587) [and here](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/30591f7) [and here](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/96566aa) [and here](https://github.com/OpenVoiceOS/ovos-skill-alerts/commit/f73daa5)

### Weather times that are easier to trust

A forecast for a clock time with a length now uses that clock time. The current weather screen shows the local time of the place you asked about. On the 12-hour clock you may now hear "noon" and "midnight". All this is in alpha only, up to `1.5.23a1`. [See the change](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/ac663fc) [and here](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/bf56afd) [and here](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/53f7567) [and here](https://github.com/OpenVoiceOS/ovos-skill-weather/commit/aac7e63)

### Times and dates sound more natural

Spanish, Catalan, Galician, Portuguese and Italian now use the right verb for one o'clock. German and Danish dates sound better. Asking how far away today's date is no longer gets "in zero seconds". This is in alpha only, up to `ovos-skill-date-time` `1.14.14a1`. [See the change](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/5656239) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/fb17069) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/62158cb) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/fa9be47) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/ea8e61a) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/ebcba81) [and here](https://github.com/OpenVoiceOS/ovos-skill-date-time/commit/293178e)

### Less waiting when skills have no answer

With Common Query, a skill that says it has no answer now counts as having replied. The wait can end once all skills have replied. A silent skill still means the full wait. This is merged but not released, so installing does not give it to you yet. [See the change](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/commit/90c4b74)

### From the old album

![Washing for gold with a pan](images/photos/washing-gold.jpg)

### More spoken clock times are understood

The `chronologia` library now reads more times correctly, for example in Russian, Polish, German, Dutch and Italian. In English, "every friday 7 to 9 pm" means 19:00 to 21:00. These are alpha releases, up to `0.94.44a1`, and no OVOS channel lists the library. [See the change](https://github.com/TigreGotico/chronologia/commit/56cbd3a) [and here](https://github.com/TigreGotico/chronologia/commit/a7d1b68) [and here](https://github.com/TigreGotico/chronologia/commit/8d6b7da) [and here](https://github.com/TigreGotico/chronologia/commit/0400d20) [and here](https://github.com/TigreGotico/chronologia/commit/089d11e) [and here](https://github.com/TigreGotico/chronologia/commit/bea2244) [and here](https://github.com/TigreGotico/chronologia/commit/ba1e4fe)

### Better numbers in more languages

`ovos-number-parser` now reads numbers in Korean, Latvian, Swahili and Vietnamese, and reads and speaks Luxembourgish with its own word list. In Lithuanian, 100000 is no longer said as 100. With Luxembourgish, the camera skill now takes the picture, and the volume skill no longer breaks down. All of this is in alpha only. [See the change](https://github.com/OpenVoiceOS/ovos-number-parser/commit/b700bae) [and here](https://github.com/OpenVoiceOS/ovos-number-parser/commit/50db269) [and here](https://github.com/OpenVoiceOS/ovos-number-parser/commit/987de3f) [and here](https://github.com/OpenVoiceOS/ovos-skill-volume/commit/d11f5a6) [and here](https://github.com/OpenVoiceOS/ovos-skill-camera/commit/283b8e9) [and here](https://github.com/OpenVoiceOS/ovos-skill-number-facts/commit/19b85ff)

### Location lookup has backup services

![A log cabin with smoke from the chimney](art/cabin.svg)

If one service cannot find your location, `ovos-PHAL-plugin-ipgeo` now tries the next. The default list uses only HTTPS. You need to do nothing, but you can set `providers` and `timeout`. This is in alpha only, in `0.2.0a1`. [See the change](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo/commit/6c18d6a)

## The assay office

What the three OpenVoiceOS channels weigh right now.

{{channels}}

{{story 33}}

## New claims

When we counted on 1 January 2027, Klondike listed 39 repositories started since 25 December 2026. 37 came from Emkay and andlo, the people behind this paper, so weigh our enthusiasm accordingly. Started something yourself? [Here is how to get it on the shelf.](https://emkay.ai/klondike/for-maintainers.html)

### ovos-stt-plugin-tinyasr

This plugin turns speech into text on your own device, without internet, and can tell which language is spoken. Its `en-ru-uk` model is about 37 MiB. It suits people with little memory to spare. You need to build one library and download the models first. [See it](https://github.com/foresmirnov-dev/ovos-stt-plugin-tinyasr)

### ovos-tts-plugin-gmicloud

This plugin lets OVOS speak with voices from GMI Cloud, an online service. It covers Inworld, MiniMax and Chatterbox models, though Chatterbox is not yet tested live through the plugin. It suits people who want to try cloud voices. You need a GMI Cloud API key. Only `en-us` is offered for now. [See it](https://github.com/Jayanng/ovos-tts-plugin-gmicloud)

## New in camp

### Welcome, foresmirnov-dev

A warm welcome to you. You made `ovos-stt-plugin-tinyasr`, a very light speech-to-text plugin for OpenVoiceOS. It works offline and can also tell which language is being spoken. It is good for people who want their words turned into text on their own device. We are glad to have it here. [foresmirnov-dev on GitHub](https://github.com/foresmirnov-dev)

### Welcome, Jayanng

A warm welcome to you. You made `ovos-tts-plugin-gmicloud`, a text-to-speech plugin that connects OpenVoiceOS to GMI Cloud. It is good for people who want their assistant to answer with voices from an online service. It gives OVOS users one more way to choose how their assistant sounds. We are glad to have it here. [Jayanng on GitHub](https://github.com/Jayanng)

### Welcome, Anmol-M-0

A warm welcome to you. You made VirindaAI, a conversational assistant for the Linux desktop, built on OpenVoiceOS. It is designed to work local-first, which means your own computer comes first. It keeps its state in a SQLite database. It is good for people who want to talk with an assistant at their desk. We are glad to have it here. [Anmol-M-0 on GitHub](https://github.com/Anmol-M-0)
