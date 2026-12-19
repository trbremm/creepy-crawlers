"""Pandora's explicit offline Hive 4 research interface."""
import argparse
import json
from pathlib import Path
import sys
from ouroboros.intake import Memory


def main(args=None):
    cli = argparse.ArgumentParser(prog="python -m pandora hive4", description=__doc__)
    cli.add_argument("--memory",type=Path,help="Local .ouro.gz file outside Git")
    sub = cli.add_subparsers(dest="action",required=True)
    eat = sub.add_parser("eat", help="Consume explicitly selected UTF-8 documents")
    eat.add_argument("files",nargs="+",help="File paths or - for stdin. Memory contains vocabulary and fragments.")
    stream = sub.add_parser("stream", help="Consume a deliberate UTF-8 pipe, one document per line")
    stream.add_argument("--every",type=int,default=128,help="Checkpoint every N new documents")
    sub.add_parser("demo",help="Try the synthetic reader in RAM, without a memory file")
    ask = sub.add_parser("recall",help="Inspect likely continuations without learning")
    ask.add_argument("phrase")
    ask.add_argument("--before",action="store_true")
    match = sub.add_parser("similar",help="Compare two-sided word contexts, not synonyms")
    match.add_argument("word")
    sub.add_parser("status")
    sub.add_parser("school",help="Replay synthetic scope school without using personal memory")
    english = sub.add_parser("english",help="Infer and test a small inherited English reader")
    english.add_argument("--sentence")
    english.add_argument("--subject")
    english.add_argument("--from-card",help="Cold seed 127 reader, without the discovery corpus")
    english.add_argument("--expanded",action="store_true",help="Add four unlabeled examples")
    english.add_argument("--swap",action="store_true",help="Exchange only inherited orientation")
    english.add_argument("--express",nargs=3,choices=("never","always"),
                         help="Request the modifiers for moth, bird and fox in that order")
    english.add_argument("--card",action="store_true",help="Show the seed 127 developmental card")
    a = cli.parse_args(args)
    if a.action == "english":
        from ouroboros.inheritance import run
        return run(a)
    if a.action == "school":
        from ouroboros.scope import run
        return run()
    if a.action == "demo":
        brain = Memory()
        for noun in ("moon","sun","moon","sun","moon","sun"):
            brain.absorb(["the",noun,"moth","rests" if noun=="moon" else "flies"])
        for phrase in ("the moon moth","the sun moth"):
            print(phrase,brain.suggest(phrase)[-1])
        return
    if not a.memory:
        cli.error("specify --memory PATH. No background collection.")
    path = a.memory.resolve()
    if not path.name.endswith(".ouro.gz") or any((d/".git").exists() for d in path.parents):
        cli.error("choose a .ouro.gz file outside Git")
    if a.action == "stream":
        if sys.stdin.isatty() or a.every < 1:
            cli.error("stream requires a pipe and a positive checkpoint interval")
        brain = Memory.load(path) if path.exists() else Memory()
        added = 0
        for line in sys.stdin.buffer:
            raw = line.rstrip(b"\r\n")
            if raw.strip() and brain.feed(raw):
                added += 1
                if added % a.every == 0:
                    brain.save(path)
                    print(json.dumps(dict(added=added,tokens=brain.roots[0].total)),flush=True)
        if added % a.every:
            brain.save(path)
        result = dict(added=added, **brain.summary())
    elif a.action == "eat":
        brain = Memory.load(path) if path.exists() else Memory()
        added = 0
        for name in a.files:
            added += brain.feed(sys.stdin.buffer.read() if name=="-" else Path(name).read_bytes())
        if added:
            brain.save(path)
        result = dict(added=added, **brain.summary())
    else:
        brain = Memory.load(path)
        result = brain.summary()
        if a.action=="recall":
            result = brain.suggest(a.phrase,a.before)
        if a.action=="similar":
            result = brain.neighbours(a.word.casefold())
    print(json.dumps(result,ensure_ascii=True,indent=2))


if __name__ == "__main__":
    main()
