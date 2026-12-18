"""Assemble the Escher consolidation candidate without checking out other branches."""
import argparse
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import webbrowser
import zipfile

from pandora.escher_hive import studio

ROOT = Path(__file__).resolve().parents[1]
MAIN = "44a2a38514b280f4ea5a3203dfc24237864f489c"
COUNCIL = "0153bc94fe51291133d9a3d4065cb18f0d57819c"
LAYOUT = "argiope/instruments/site-escher.tpl"
GENOME = "experiments/site/site-escher.json"
EXTRA = ["consult.js", "patterns.js", "inverse.js", "discover.js", "core.js",
         "families.js", "pattern-studio.js"]


def unpack(dest, revision, *paths):
    raw = subprocess.check_output(["git", "archive", "--format=zip", revision, *paths], cwd=ROOT)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        archive.extractall(dest)


def insert(text, marker, content):
    if text.count(marker) != 1:
        raise ValueError(f"Expected exactly one {marker!r}")
    return text.replace(marker, content + marker)


def build(dest):
    unpack(dest, MAIN, LAYOUT, GENOME, "docs/recursive-hive/core.js",
           "docs/recursive-hive/discover.js", "docs/escher", "escher/ears/exam.json",
           "argiope/site.py", "argiope/capture.py", "argiope/render.py",
           "mendel/page.py", "mendel/experiment.py", "pandora/ship.py")
    unpack(dest, COUNCIL, "docs/pattern-garden/patterns.js", "docs/pattern-garden/inverse.js",
           "genesis/plate.js", *[f"genesis/{f.format(n)}" for n in (11, 29, 47)
             for f in ("night/{}.json.gz", "results/{}.json.gz", "night/{}-descriptions.json")])
    page = dest / "docs/escher"
    local = ROOT / "docs/escher"
    for path in local.glob("*.js"):
        if (page/path.name).exists() and path.name not in ("description.js", "requests.js"):
            if path.read_text("utf8") != (page/path.name).read_text("utf8"):
                raise ValueError(f"Review divergence in {path.name}")
        shutil.copy(path, page)
    style = dest / "docs/style"
    style.mkdir()
    for name in ("pyro.js", "site.js", "pin.js", "site.css", "pyro.css"):
        shutil.copy(ROOT/"docs/style"/name, style)
    for path in (dest/"docs/pattern-garden").glob("*.js"):
        shutil.copy(path, page)
    for path in (dest/"docs/recursive-hive").glob("*.js"):
        shutil.copy(path, page)
    for name in ("families.js","pattern-studio.js"):
        shutil.copy(ROOT/"escher"/name, page)
    html = (local/"index.html").read_text("utf8")
    shelf = html[html.index('<section hidden id="pandoraSketch">'):html.index('<output id="response"')]
    scripts = "".join(f'<script src="{s}"></script>\n' for s in EXTRA)

    def overlay(text):
        text = insert(text, '#request{width', '#patternWords,#draft,#answer,')
        text = insert(text, '<output id="response"', shelf)
        text = insert(text, '<div class="cc-toy">', (ROOT/"escher/pattern-panel.html").read_text("utf8"))
        return insert(text, '<script src="../style/pin.js"', scripts)

    layout = dest / LAYOUT
    layout.write_text(overlay(layout.read_text("utf8")), "utf8")
    genome = dest / GENOME
    g = json.loads(genome.read_bytes())
    g["scripts"][-1:-1] = EXTRA
    genome.write_text(json.dumps(g, ensure_ascii=False, indent=2)+"\n", "utf8")
    index = page / "index.html"
    expected = overlay(index.read_text("utf8"))
    subprocess.run([sys.executable, "-B", "-S", "-c", """
from pathlib import Path
from argiope.site import express, Writer, load
g = load(Path('experiments/site/site-escher.json'))
layout = Path('argiope/instruments/site-escher.tpl').read_text('utf8')
html = express(g, 'escher/index.html', layout)
assert Writer(html, scan_only=True).scripts == g['scripts']
Path('docs/escher/index.html').write_text(html, 'utf8')
"""], cwd=dest, check=True)
    assert index.read_text("utf8") == expected, "Generated page differs from the intended overlay"


def main(dest, args):
    build(dest)
    if args.play:
        with studio(docs=dest/"docs") as server:
            url = "http://" + server.host + "/escher/#patterns"
            print(url, flush=True)
            webbrowser.open(url)
            server.serve_forever()
    else:
        from .rehearsal_checks import check
        check(dest, args.record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="keep the generated candidate in a fresh directory")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--play", action="store_true")
    group.add_argument("--record", action="store_true")
    options = parser.parse_args()
    if options.out:
        options.out.mkdir(parents=True)
        main(options.out.resolve(), options)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            main(Path(tmp), options)
