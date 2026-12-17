"""Build a standalone viewer from measured rows, no model or network at playback."""
import json
from single import HOME
from ladder import messages, CUBE


def build():
    report = json.loads((HOME/"report.json").read_text())
    rows = json.loads((HOME/"ladder1/raw.json").read_text())["records"]
    d = {}
    for i, (seq, r) in enumerate(report["ladder"].items()):
        if seq == "reset":
            continue
        d[seq] = dict(hit=r["hits"], z=r["logit"], b=r["contrast"]["B"], c=r["contrast"]["C"],
                      text=[messages(seq,x) for x in CUBE], raw=rows[i*8:i*8+8])
    template = (HOME/"viewer.html.in").read_text(encoding="utf-8")
    page = template.replace("/*DATA*/", json.dumps(d).replace("</", "<\\/"))
    docs = HOME.parents[1] / "docs"
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from pandora.ship import refresh_data
    refresh_data("hive/index.html", {"messages": json.dumps(d)})
    pin = (docs/"style/pin.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
    local = page.replace('href="../"', 'href="../../docs/index.html"').replace(
        '<script src="../style/pin.js" data-pin="#answer"></script>',
        '<script data-pin="#answer">' + pin + '</script>')
    (HOME/"Context.html").write_text(local, encoding="utf-8")


if __name__ == "__main__":
    build()
