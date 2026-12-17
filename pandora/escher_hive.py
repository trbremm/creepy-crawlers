"""Optional local translation for the Escher studio. Run as a standalone process."""
import argparse
import json
import re
import subprocess
import threading
import webbrowser
from http.server import ThreadingHTTPServer
from pathlib import Path

from escher.role_review import review
from . import hive
from .lexicon import Shelf
from .server import Handler

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ROLE = """Translate a picture request into a few very short drawing instructions.
Preserve counts, colours, sides, direction and object relationships.
Use the nearest drawable shape for a metaphor. Choose a simple silhouette
and describe its decoration. Omit unsupported details. No extra objects.
Examples:
A crimson streamer meanders like a river, bearing five suns -> Draw a red wavy ribbon with 5 gold stars down the center.
A purple feeler hooks left with four little cups on its right flank -> Draw a purple tentacle curling left with 4 suckers on the right.
A blossom crowns a stalk -> Draw a green stem. Draw a gold flower at the tip.
A golden coin beside a black box -> Draw a gold circle on the left. Draw a black square on the right."""
GRAMMAR = r'''
root ::= item (" " item)? (" " item)? (" " item)?
item ::= "Draw a " size? color? (body | shape) position? "."
size ::= "small " | "large "
color ::= ("red" | "green" | "blue" | "gold" | "yellow" | "orange" | "purple" | "brown" | "black" | "white" | "teal" | "pink") " "
body ::= ("thin " | "thick ")? ("tapering ")? ("wavy " | "straight ")? axis curve? marks?
axis ::= "tentacle" | "tube" | "vine" | "stem" | "ribbon" | "branch" | "feather" | "leaf"
curve ::= (" bending" | " curling") (" left" | " right")
shape ::= "circle" | "oval" | "triangle" | "square" | "rectangle" | "star" | "flower" (" with " count " petals")?
position ::= " on the left" | " on the right" | " in the middle" | " at the tip" | " at the base"
marks ::= " with " group (" and " group)?
group ::= count " " color? ("suckers" | "leaves" | "spikes" | "dots" | "spots" | "rings" | "stripes" | "veins" | "stars") side?
side ::= " on the left" | " on the right" | " on both sides" | " down the center"
count ::= [1-9] | [1-3] [0-9] | "4" [0-8]
'''.strip()


def locate():
    """Use the shared dish installation in a linked worktree, without copying weights."""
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


def translate(text):
    if not isinstance(text, str) or not text.strip() or len(text) > 1200 or "<|" in text or "\0" in text:
        raise ValueError("Invalid description")
    answer = hive.consult(ROLE, text.strip()+" ->", 150, grammar=GRAMMAR, timeout=120)
    if not answer.startswith("Draw a ") or not answer.endswith(".") or len(answer)>1200:
        raise ValueError("Incomplete draft")
    return answer


# A sketch uses the same clarify / question convention as Pandora's intake.
# Keep the original question and the owner's resolution separate.
CHOICES = [
    (r"\b(?:on the )?(?:left|right)(?: side)?,? facing (?:the )?fish on the (?:left|right)\b",
     "Which side should carry the marks? The fish is a reference only.", ["left", "right"]),
    (r"\b(?:the )?side facing (?:the )?fish\b",
     "Where is the fish relative to the shape? I can use its side as a reference.", ["left", "right"]),
    (r"\b(?:left or right|right or left|one side|either side|which side)\b",
     "Which side should I use?", ["left", "right"]),
    (r"\b(?:several|some|a few|many|how many)\b(?= (?:\w+ ){0,2}(?:spots|dots|suckers|cups|leaves|stars|spikes|petals|rings|stripes)\b)",
     "How many marks should I draw per row?", []),
    (r"\b(?:it|this|that)\b(?=[.!? ]*$)", "What should I draw?", []),
]
NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()


def intake(original, answers, ask=translate):
    if not isinstance(original, str) or not original.strip() or len(original)>1200:
        raise ValueError("Describe a picture first.")
    if not isinstance(answers, list) or len(answers)>8:
        raise ValueError("Start a new description.")
    text = original.strip()
    if re.search(r"\b(?:not|without|never|avoid|don.t|no)\b", text, re.I):
        return dict(status="error",question="I may lose a negative instruction. Please describe only what should appear.")
    for i in range(len(answers)+1):
        for pattern, question, options in CHOICES:
            match = re.search(pattern, text, re.I)
            if match:
                break
        else:
            match = re.search(r"\b(\w+) or (\w+)\b", text, re.I)
            if match:
                options = list(match.groups())
                question = "Which should I use?"
        if not match:
            if i != len(answers):
                raise ValueError("The request changed. Start again.")
            break
        if i == len(answers):
            return dict(status="clarify", question=question, options=options,
                        phrase=match.group(), request=text)
        answer = answers[i]
        if not isinstance(answer, str) or not answer.strip() or len(answer)>100:
            raise ValueError("Please give a short answer.")
        answer = answer.strip()
        if options and answer not in options:
            raise ValueError("Choose one of the alternatives.")
        if question.startswith("How many") and not re.fullmatch(r"[1-9]|[1-3]\d|4[0-8]", answer):
            raise ValueError("Enter a number from 1 to 48.")
        if match.group().lower().endswith("side"):
            answer += " side"
        text = text[:match.start()] + answer + text[match.end():]
    draft = ask(text)
    tokens = re.findall(r"\b\w+\b", text.lower())
    counts = [str(NUMBERS.index(t)) if t in NUMBERS else t for t in tokens
              if t.isdigit() or t in NUMBERS]
    missing = []
    output = draft.lower().split()
    output = [t.rstrip(".") for t in output]
    for word in counts + [t for t in tokens if t in ("left", "right")]:
        if word in output:
            output.remove(word)
        else:
            missing.append(word)
    # Surface differences only. A synonym may be a faithful translation.
    defaults = [w for w in output if w not in tokens and w not in
                ("draw","a","on","the","with","in","at","down","and")]
    return dict(status="review", draft=draft, request=text, missing=missing, defaults=defaults)


# Typed vocabulary adapted from Chomsky's a95d0463 role assay.
ROLE_WORDS = {
    "show a barbell":"scene=barbell", "draw a barbell":"scene=barbell",
    "with light from the":"lamp=from", "light from the":"lamp=from",
    "with lighting":"lamp=from", "and":"join=and", "release the":"verb=release",
    "weight":"object=weight", "do not":"negative=not", "left":"side=left",
    "right":"side=right",
}


def rig_review(text, answers, shelf):
    scope = "escher.roles"
    records = shelf.match(scope,text)
    records += [dict(scope=scope,id=-i,phrase=p,meaning=m,source="Chomsky",
                     evidence="a95d0463") for i,(p,m) in enumerate(ROLE_WORDS.items(),1)]
    report = review(scope,text,records)
    if report["status"]=="ask":
        if report["reason"] not in ("missing_release","missing_light"):
            return dict(status="error",question=report["question"])
        if not answers:
            return dict(status="clarify",phrase=report["reason"].split("_")[1],
                        options=["left","right"],question=report["question"],request=text)
        if answers not in (["left"],["right"]):
            raise ValueError("Invalid side")
        plan=report["candidates"][int(answers[0]=="right")]
    else:
        plan=report["candidates"][0]
    draft="Draw a barbell"
    if "light" in plan:
        draft+=" with light from the "+plan["light"]
    if "release" in plan:
        draft+=" and release the "+plan["release"]+" weight"
    return dict(status="review",request=text,draft=draft+".",rig=True,
                missing=[],defaults=["ink"],evidence=report["evidence"])


class Studio(Handler):
    def do_GET(self):
        if not self.authorized():
            return
        path = self.path.split("?")[0]
        if path in ("/", "/escher/"):
            path = "/escher/index.html"
        if not re.fullmatch(r"/(?:escher/(?:index\.html|[\w-]+\.js)|style/[\w-]+\.(?:js|css))", path):
            return self.send_error(404)
        file = DOCS / path[1:]
        if not file.is_file():
            return self.send_error(404)
        mime = {".js":"text/javascript", ".html":"text/html", ".css":"text/css"}[file.suffix]
        data = file.read_bytes()
        if file.suffix == ".css":
            data = b"".join(line for line in data.splitlines(True) if not line.startswith(b"@import url('https://"))
        if file.suffix == ".html":
            data = data.replace(b'<html lang="en">', b'<html lang="en" data-pandora="local">')
        self.send(data, mime)

    def do_POST(self):
        if not self.authorized():
            return
        if (self.path != "/draft" or self.headers.get("Origin") != "http://"+self.server.host
                or self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        if not self.server.busy.acquire(False):
            return self.send_error(429)
        try:
            n = int(self.headers.get("Content-Length", 0))
            if not 0 < n <= 12000:
                return self.send_error(400)
            self.connection.settimeout(10)
            body = json.loads(self.rfile.read(n))
            if not isinstance(body, dict):
                return self.send_error(400)
            shelf = self.server.shelf
            op = body.get("op","draft")
            if op == "draft":
                text = body.get("original")
                answers = body.get("answers", [])
                if re.search(r"\bbarbell\b",text,re.I):
                    result = rig_review(text,answers,shelf)
                else:
                    result = intake(text,answers,self.server.ask)
            elif op == "find":
                result = shelf.review("sketch",body["text"])
            elif op in ("save","list","forget"):
                if op == "save":
                    shelf.record("sketch",body["name"],body["meaning"],"studio approval",
                                 body["original"],approved=True)
                if op == "forget":
                    shelf.forget("sketch",int(body["id"]))
                result = dict(rows=shelf.entries("sketch")[:100])
            else:
                return self.send_error(400)
        except (ValueError, TypeError, KeyError, AttributeError):
            result = dict(status="error", question="Check the answer or simplify the description. Counts run from 1 to 48.")
        except (OSError, RuntimeError, subprocess.SubprocessError):
            result = dict(status="error", question="Local hive unavailable. Use Draw for a direct sketch.")
        finally:
            self.server.busy.release()
        self.send(json.dumps(result).encode(), "application/json")

    def log_message(self, *args):
        pass


class LocalHTTP(ThreadingHTTPServer):
    request_queue_size = 32


def studio(ask=translate, shelf=None):
    server = LocalHTTP(("127.0.0.1", 0), Studio)
    server.host = "127.0.0.1:"+str(server.server_port)
    server.network = None
    server.busy = threading.Lock()
    server.ask = ask
    server.shelf = shelf or Shelf()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    locate()
    with studio() as server:
        url = "http://"+server.host+"/escher/#describe"
        print(url, flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        server.serve_forever()
