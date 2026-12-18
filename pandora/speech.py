"""Single-turn, local Windows speech I/O for Pandora's existing catalog."""
import json
import os
from pathlib import Path
import subprocess
import sys
from . import growth

PROMPTS = ["hello", "what can I do", "how does Pandora work", "tools",
           "find fly", "show the first one", "show the second one"]


def arguments(sub):
    p = sub.add_parser("speech", help="Talk to the offline catalog (Windows desktop English)")
    p.add_argument("--check", action="store_true", help="Synthetic loopback, no mic or speakers")
    p.add_argument("--guided", action="store_true", help="Recognize just the listed phrases")
    p.add_argument("--voice", help="Exact installed desktop voice name")
    p.add_argument("--quiet", action="store_true", help="Show replies without speaking them")


def bridge(mode, **fields):
    if sys.platform != "win32":
        raise RuntimeError("Desktop speech requires Windows. Try python -m pandora chat.")
    ps = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    code = Path(__file__).with_name("desktop_speech.ps1").read_text(encoding="utf-8-sig")
    try:
        # Only the fixed bridge is code. JSON is ASCII, even for non-ASCII questions.
        child = subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command", code],
                               input=(json.dumps(dict(mode=mode, **fields))+"\n").encode("ascii"),
                               stdout=subprocess.PIPE, timeout=45)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("Windows speech unavailable or timed out.") from exc
    if child.returncode:
        raise RuntimeError("Check desktop speech, audio devices and microphone permissions.")
    return json.loads(child.stdout.decode("utf-8-sig"))


def turn(entries, message, previous=(), *, practice=True):
    # No command dispatch, route teaching, or raw Needs observation.
    reply = growth.interact if practice else growth.reply
    answer, choices = reply(entries, message, previous)
    spoken = answer.splitlines()[0][:220].replace(" | ", ". ").replace(" -> ", " leads to ")
    if spoken.startswith("pandora. Owner request and catalog"):
        spoken = "I search my local catalog and suggest a route, or tell you what is missing."
    if choices:
        spoken = spoken.rstrip(".") + ". First option, " + Path(choices[0]).stem[:80]
    return answer, choices, spoken


def check(entries, devices):
    print(json.dumps(devices))
    good = True
    for voice in devices["voices"]:
        for guided in (False, True):
            for text in ("what can I do", "how does Pandora work", "find fly"):
                got = bridge("probe", voice=voice, text=text, phrases=PROMPTS if guided else [])
                heard = got["text"].casefold().rstrip(".?!")
                exact = heard == text.casefold()
                print(json.dumps(dict(voice=voice, guided=guided, target=text, heard=heard,
                                      exact=exact, confidence=round(got["confidence"], 3))))
                if guided:
                    good &= exact
        silent = bridge("probe", voice=voice, text="hello", silent=True, phrases=PROMPTS)
        good &= not silent["text"]
        _, menu, _ = turn(entries, "tools", practice=False)
        follow = bridge("probe", voice=voice, text="show the first one", phrases=PROMPTS)
        selected = turn(entries, follow["text"], menu, practice=False)[0] if follow["text"] else ""
        good &= bool(menu) and selected == growth.reply(entries, menu[0])[0]
        print(json.dumps(dict(follow=follow["text"], selected=selected.splitlines()[:1])))
        heard = bridge("probe", voice=voice, text="how does Pandora work", phrases=PROMPTS)
        if not heard["text"]:
            return 1
        answer, _, spoken = turn(entries, heard["text"], practice=False)
        rendered = bridge("render", voice=voice, text=spoken)
        good &= answer.startswith("pandora |") and rendered["bytes"] > 1000
        print(json.dumps(dict(silence=silent["text"], answer=spoken, rendered=rendered["bytes"])))
    return int(not good)


def conversation(entries, opts, read=input, audio=bridge):
    previous = []
    print("Pandora | English offline catalog. Press Enter to listen once, type a question, or /quit.")
    if opts.guided:
        print("Guided phrases: " + ", ".join(PROMPTS))
    while True:
        message = read("> ").strip()
        if message == "/quit":
            return 0
        if not message:
            try:
                heard = audio("listen", phrases=PROMPTS if opts.guided else [])
            except RuntimeError as exc:
                print(exc, "Type instead or retry.")
                continue
            if not heard["text"].strip():
                print("No speech recognized.")
                continue
            print("Heard:", heard["text"])
            edit = read("Enter to ask, type a correction, /skip or /quit: ").strip()
            if edit == "/quit":
                return 0
            if edit == "/skip":
                continue
            message = edit or heard["text"]
        try:
            answer, previous, spoken = turn(entries, message, previous)
        except ValueError as exc:
            print(exc)
            continue
        print(answer)
        for i, name in enumerate(previous, 1):
            print(i, name)
        if not opts.quiet:
            try:
                audio("speak", voice=opts.voice, text=spoken)
            except RuntimeError as exc:
                print(exc, "Reply shown above.")


def run(entries, opts):
    try:
        devices = bridge("devices")
        if "en-US" not in devices["languages"] or (not devices["voices"] and (opts.check or not opts.quiet)):
            raise RuntimeError("Missing US English desktop speech. Try python -m pandora chat.")
        if opts.voice and opts.voice not in devices["voices"]:
            raise RuntimeError("Choose a voice from " + ", ".join(devices["voices"]))
        if opts.check:
            # Synthetic tests must never teach a preference to the operator's catalog.
            return check(entries, devices)
        if not opts.voice and "Microsoft Zira Desktop" in devices["voices"]:
            opts.voice = "Microsoft Zira Desktop"
        return conversation(entries, opts)
    except (KeyboardInterrupt, EOFError):
        return 0
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
        return 1
