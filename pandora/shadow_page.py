"""Build the portable notebook from the very same modules used by the school."""
import json
from mendel.frankenbolt import ROOT, grow, write, say_back

LAB = ROOT/"docs/frankenbolt"


def build():
    boards = [grow(write(eligibility_ms=ms)) for ms in (900,120)]
    (LAB/"newborn.json").write_text(json.dumps(boards[0])+"\n", encoding="utf-8")
    bundle = dict(boards=boards, cards=[say_back(b) for b in boards])
    package("shadow",bundle,["extended.mjs","shadow-ui.mjs"])


def package(name,bundle,modules):
    html = (LAB/f"{name}.template").read_text(encoding="utf-8")
    home = (LAB/"index.html").read_text(encoding="utf-8").splitlines()
    html = html.replace("<!--home-->", "\n".join(line for line in home if 'id="cc-home-style"' in line or 'class="cc-home"' in line))
    code = ["const specimens="+json.dumps(bundle)+";"]
    for path in ("../sphero/twin.mjs","tissue.mjs","habitat.mjs",*modules):
        module = (LAB/path).read_text(encoding="utf-8")
        if path.endswith("twin.mjs"):
            module = "const createTwin=(()=>{\n"+module+"\nreturn createTwin;})();"
        code.append("\n".join(line.removeprefix("export ") for line in module.splitlines()
                              if not line.startswith("import ")))
    html = html.replace("/*experiment*/", "\n".join(code))
    for filename in ("pyro.js","pyro.css","pin.js","hyper-slice.js","hyper-bench.js"):
        asset = (LAB.parent/"style"/filename).read_text(encoding="utf-8")
        html = html.replace("/*"+filename+"*/", asset.replace("</script>", r"<\/script>"))
    (LAB/f"{name}.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    build()
