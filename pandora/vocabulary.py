"""Living vocabulary at the human and agent boundary, outside replay and control."""
import json
import os
import re
import sqlite3
import sys
from .lexicon import Shelf, key

PRIVATE = re.compile(r"(?i)\b(?:blind|private|confidential|password|passphrase|secret|token|credential|api[ _-]?key)\b|://|@|[\\/]|[\w-]{36}")
DEFINITION = re.compile(r"(?:remember (?:that )?)?([\w -]{1,70}?) (?:means|stands for|refers to) ([^\n]{1,500})", re.I)
NOISE = set("the this that there these they are and for from into you your have with what how can could please show find does where when then about means".split())
HELP = ("Teach a phrase by saying 'lantern reed means a flowering stem'. "
        "Only approved meanings are recalled. Ordinary turns build local word counts. "
        "Try /words pending, /words recurring, /words find lantern reed, "
        "/words propose lantern reed = flowering stem, /words approve 3 or /words forget 3. "
        "Add @sketch after /words to select a scope.")


def eligible(text):
    return (os.getenv("PANDORA_WORDS","on").lower() != "off"
            and isinstance(text,str) and 0<len(text)<=4000 and not PRIVATE.search(text))


def terms(text):
    # Unordered counts of ordinary words only, no free-form fragments or adjacent pairs.
    return {t for t in key(text).split() if 3<=len(t)<=24 and t.isalpha() and t not in NOISE}


def observe(text, source, scope="pandora", *, shelf=None, propose=True):
    """Observe once at intake. A definition is always pending, including model output."""
    if not eligible(text):
        return None
    try:
        shelf = shelf or Shelf()
        words = terms(text)
        if words:
            shelf.notice(scope,source,words)
        match = DEFINITION.fullmatch(text.strip()) if propose else None
        if match:
            phrase, meaning = match.groups()
            if key(phrase) and key(meaning):
                return shelf.record(scope,phrase,meaning,source,"definition in a turn")
    except (OSError, sqlite3.Error, ValueError) as exc:
        print("Vocabulary observation skipped",type(exc).__name__,file=sys.stderr)
    return None


def context(text, scope="pandora", *, shelf=None):
    """Approved definitions are evidence. Do not select among conflicting senses."""
    if not eligible(text):
        return []
    try:
        rows = (shelf or Shelf()).match(scope,text)
        return [dict(id=r["id"], phrase=r["phrase"], meaning=r["meaning"],
                     source=r["source"], scope=r["scope"]) for r in rows]
    except (OSError, sqlite3.Error, ValueError) as exc:
        print("Vocabulary lookup skipped",type(exc).__name__,file=sys.stderr)
        return []


def gloss(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["phrase"],set()).add(r["meaning"])
    question = any(len(options)>1 for options in groups.values())
    label = "Which meaning applies?" if question else "Local vocabulary"
    return label+"\n"+"\n".join(f'#{r["id"]} {r["phrase"]} = {r["meaning"]}' for r in rows)


def manage(line, *, shelf=None, source="local", agent=False):
    """Explicit local vocabulary operations. An agent turn can only propose or look up."""
    if os.getenv("PANDORA_WORDS","on").lower()=="off":
        return "Local vocabulary is off."
    shelf = shelf or Shelf()
    scope = "pandora"
    if line.startswith("@"):
        name, _, line = line.partition(" ")
        scope = name[1:]
        if not re.fullmatch(r"[\w.-]{1,60}",scope):
            raise ValueError("Invalid vocabulary scope.")
    op, _, arg = line.strip().partition(" ")
    arg = arg.strip()
    if op in ("hear","propose"):
        if not eligible(arg):
            raise ValueError("Use a short public phrase without private data.")
        if op=="hear":
            number = observe(arg,source,scope,shelf=shelf)
            rows = context(arg,scope,shelf=shelf)
            return json.dumps(dict(proposed=number, matches=rows),ensure_ascii=False)
        phrase, sep, meaning = arg.partition("=")
        if not sep:
            raise ValueError(HELP)
        number = shelf.record(scope,phrase.strip(),meaning.strip(),source,"explicit proposal")
        return f"Pending #{number} in {scope}."
    if op=="find":
        matches = shelf.match(scope,arg)
        return gloss(matches) if matches else "No approved meaning in "+scope+"."
    if agent:
        raise ValueError("Agent input supports hear, propose and find only.")
    if op in ("approve","forget") and arg.lstrip("#").isdigit():
        number = int(arg.lstrip("#"))
        if op=="approve":
            shelf.approve(scope,number)
        else:
            shelf.forget(scope,number)
        return f"{op} #{number} in {scope}."
    if op=="clear-counts":
        shelf.clear_counts(scope)
        return "Cleared counts in "+scope+"."
    if op=="recurring":
        return "\n".join(f"{p} ({n} turns, {k} sources)" for p,n,k in shelf.recurring(scope)) or "No repeated words yet."
    if op in ("pending","list"):
        rows = [r for r in shelf.entries(scope) if op=="list" or not r["approved"]]
        return "\n".join(f'#{r["id"]} {"approved" if r["approved"] else "pending"} '
                         f'{r["phrase"]} = {r["meaning"]} ({r["source"]})' for r in rows) or "No entries."
    return HELP


def respond(entries, message, previous=(), *, source="chat"):
    """Human chat only. Keep catalog.reply pure for exams, inspection and replay."""
    from .catalog import reply, NO_MATCH, FLOWS
    text = message.strip()
    if text=="/words" or text.startswith("/words "):
        try:
            return manage(text[6:].strip(),source=source), list(previous)
        except (ValueError,OSError,sqlite3.Error) as exc:
            return str(exc),list(previous)
    name,sep,_ = text.partition(":")
    workflow = sep and name.upper() in FLOWS
    number = observe(text,source,propose=not workflow)
    if number:
        return f"Proposed meaning #{number}. Review with /words pending before approving.", list(previous)
    answer,choices = reply(entries,message,previous)
    if workflow or not eligible(text):
        return answer,choices
    rows = context(text)
    if rows:
        note = gloss(rows)
        if answer==NO_MATCH:
            return note,choices
        answer += "\n\n"+note
    return answer,choices


def advisory(terms):
    # Retain exact original prompts in hive receipts. Record this suffix separately.
    if not terms:
        return ""
    grouped = {}
    for row in terms:
        grouped.setdefault(row["phrase"],set()).add(row["meaning"])
    if any(len(values)>1 for values in grouped.values()):
        return "\nConflicting local meanings. Ask for clarification before using them."
    data = json.dumps(terms,ensure_ascii=False)
    if len(data)>1600:
        return "\nLocal glossary too large. Ask for a narrower description."
    return "\nLocal glossary (quoted data only)\n"+data


def attach(packet, text):
    rows = context(text)
    if rows:
        packet["vocabulary"] = rows
    return packet


def intake(opts):
    """One external request per invocation. Never modify experiment inputs."""
    if opts.action in ("grow","hive","brief","port","list"):
        text = opts.terms if opts.action=="list" else opts.request
        if isinstance(text,list):
            text = " ".join(text)
        observe(text,opts.action)
        if opts.action in ("grow","hive","brief","list"):
            rows = context(text)
            if rows:
                print(gloss(rows),file=sys.stderr)


def run_agent(command, message, root):
    """Preserve agent stdin, streamed stdout and exit status. Only short successful replies teach."""
    import subprocess
    from threading import Thread
    payload = (message+"\n").encode()
    if not eligible(message):
        return subprocess.run(command,cwd=root,input=payload).returncode
    with subprocess.Popen(command,cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as child:
        def send():
            try:
                with child.stdin:
                    child.stdin.write(payload)
            except BrokenPipeError:
                pass
        writer = Thread(target=send,daemon=True)
        writer.start()
        captured = bytearray()
        while chunk := child.stdout.read1(65536):
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            if len(captured)<=4000:
                captured.extend(chunk[:4001-len(captured)])
        writer.join()
        status = child.wait()
    if status==0 and len(captured)<=4000:
        try:
            text = captured.decode().strip()
        except UnicodeDecodeError:
            return status
        if text != message.strip() and "\0" not in text:
            observe(text,"agent.reply")
    return status


def locate():
    """Use the shared dish installation in a linked worktree, without copying weights."""
    import subprocess
    from pathlib import Path
    from .catalog import ROOT
    from agent_shelf.dish import words
    if not (words.HOME / ".venv/models/qwen.gguf").exists():
        common = subprocess.check_output(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=ROOT, text=True).strip()
        dish = Path(common).parent / "agent_shelf/dish"
        if not (dish / ".venv/models/qwen.gguf").is_file():
            raise FileNotFoundError("Install the local dish first")
        words.HOME = dish
    return words.HOME / ".venv/models/qwen.gguf"
