"""The assay office: what moved on OpenVoiceOS' stable, testing and alpha channels.

Read from the history of the constraints files in OpenVoiceOS/ovos-releases, so nothing has to be
remembered between runs and no AI is involved.

    python scripts/channels.py <clone of ovos-releases>              the channels as JSON
    python scripts/channels.py <clone> --stop-press <folder>         a draft when stable or testing changed
    python scripts/channels.py <clone> --stop-press <folder> <key>   that draft again, however old
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHANNELS = ("stable", "testing", "alpha")
URL = "https://github.com/OpenVoiceOS/ovos-releases"


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


def parse(text):
    """{package: its range} from a constraints file."""
    found = {}
    for line in text.splitlines():
        m = re.match(r"([A-Za-z0-9][\w.-]*)(\[[^\]]*\])?\s*([<>=!~][^#;]*)?", line.split("#")[0].strip())
        if m:
            found[re.sub(r"[-_.]+", "-", m[1]).lower()] = (m[3] or "").strip()
    return found


def step(old, new):
    """True for a bigger step: the first or second number of the lowest version changed."""
    low = lambda s: re.findall(r"\d+", s.split(",")[0])[:2]
    return low(old) != low(new)


def compare(old, new):
    moved = [{"package": k, "from": old[k], "to": new[k], "big": step(old[k], new[k])}
             for k in sorted(new) if k in old and old[k] != new[k]]
    return {"moved": moved, "added": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new))}


def any_change(diff):
    return bool(diff["moved"] or diff["added"] or diff["removed"])


def at(repo, commit, channel):
    try:
        return parse(git(repo, "show", f"{commit}:constraints-{channel}.txt"))
    except subprocess.CalledProcessError:   # the file did not exist yet
        return {}


def last_change(repo, channel):
    """The newest commit that changed a package in the channel, not only the file's comments."""
    for line in git(repo, "log", "--format=%H %cI", "--", f"constraints-{channel}.txt").splitlines():
        commit, when = line.split()
        before = at(repo, f"{commit}^", channel) if git(repo, "rev-list", "--parents", "-n1", commit).count(" ") else {}
        diff = compare(before, at(repo, commit, channel))
        if any_change(diff):
            return {"commit": commit, "date": when[:10], **diff}
    return None


def read(repo, until=None, days=7):
    """Every channel now, and what moved in the last days."""
    until = until or datetime.now(timezone.utc)
    pick = lambda t: git(repo, "rev-list", "-1", f"--before={t.isoformat()}", "HEAD").strip()
    now, then = pick(until), pick(until - timedelta(days=days))
    out = {"from": (until - timedelta(days=days)).date().isoformat(), "to": until.date().isoformat(), "channels": {}}
    for channel in CHANNELS:
        new, last = at(repo, now, channel), last_change(repo, channel)
        out["channels"][channel] = {"packages": len(new), "names": sorted(new), "core": new.get("ovos-core", ""),
                                    "last": last["date"] if last else "",
                                    **compare(at(repo, then, channel) if then else new, new)}
    return out


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def stop_press(repo, posts, key=None, today=None, days=14):
    """A draft for each change of stable or testing that has none yet. Gives the files it wrote."""
    today, wrote = today or datetime.now(timezone.utc).date(), []
    for channel in ("stable", "testing"):
        last = last_change(repo, channel)
        this = f"{channel}-{last['commit'][:7]}" if last else ""
        if not last or (key and this != key) or (not key and (today - datetime.fromisoformat(last["date"]).date()).days > days):
            continue
        if list(Path(posts).glob(f"*-{this}.md")):
            continue
        parts = [plural(len(last["moved"]), "package") + " moved"] if last["moved"] else []
        parts += [f"{len(last[k])} {k}" for k in ("added", "removed") if last[k]]
        core = next((m for m in last["moved"] if m["package"] == "ovos-core"), None)
        title = (f"Stop press: ovos-core moves on {channel}" if core else f"Stop press: the {channel} channel changed")
        text = [f"The **{channel}** channel of OpenVoiceOS changed on {last['date']}: {', '.join(parts)}."]
        if core:
            text.append(f"ovos-core goes from `{core['from']}` to `{core['to']}`.")
        text.append(f"If you follow {channel}, your next update may bring these versions. On the other channels nothing changes.")
        if last["moved"]:
            text.append("| Package | Before | Now |\n|---|---|---|\n" + "\n".join(
                f"| {m['package']} | `{m['from'] or 'any'}` | `{m['to'] or 'any'}` |"
                for m in sorted(last["moved"], key=lambda m: (m["package"] != "ovos-core", not m["big"], m["package"]))))
        text += [f"{k.capitalize()}: {', '.join(last[k])}." for k in ("added", "removed") if last[k]]
        text.append(f"[See the change]({URL}/commit/{last['commit']})")
        head = {"title": title, "excerpt": f"{', '.join(parts).capitalize()} on {channel}.",
                "date": today.isoformat(), "kind": "stop-press"}
        path = Path(posts) / f"{today}-{this}.md"
        path.write_text("---\n" + "\n".join(f"{k}: {json.dumps(v)}" for k, v in head.items())
                        + "\n---\n\n" + "\n\n".join(text) + "\n")
        wrote.append(path)
    return wrote


if __name__ == "__main__":
    if "--stop-press" in sys.argv:
        for path in stop_press(sys.argv[1], *sys.argv[sys.argv.index("--stop-press") + 1:]):
            print(path)
    else:
        print(json.dumps(read(sys.argv[1]), indent=1))
