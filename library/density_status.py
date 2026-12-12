"""Density status of every shelf part (owner rule 2026-12-08: averaged links, mixed-density schools, tests at ½x, 1x, 2x, 3x).
  python library/density_status.py            table of every ready part and every reference part with its verdict
  python library/density_status.py --all      also parts that are not ready
  python library/density_status.py --write    copy each registry verdict into the matching parts' metadata as a "density" block
  python library/density_status.py --site     rewrite the shelf table on docs/density/index.html (between the status markers)
  python library/density_status.py --check    exit 1 if a ready shelf part, a registry entry or a PARTS.md reference row has no density line
Where the status lives: a part's own metadata may carry  "density": {"verdict": ..., "results": {"0.5": ..., "1": ..., "2": ..., "3": ...},
"seeds": ..., "evidence": [...]}  (new parts: write it there). Older parts are covered by library/density_registry.json (glob matches on the
file stem). Verdicts are listed in the registry. A 'gap' verdict passes the check (the gap is written down) but shows as owed."""
import fnmatch, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "library/parts"
REGISTRY = ROOT / "library/density_registry.json"
PARTS_MD = ROOT / "PARTS.md"


def registry(path=REGISTRY):
    reg = json.loads(path.read_text(encoding="utf-8"))
    for e in reg["parts"] + reg["outside"]:
        if e["verdict"] not in reg["verdicts"]:
            raise ValueError(f"unknown verdict {e['verdict']!r} in {e.get('name') or e.get('id')}")
        if not e["cloud"] and not e.get("why_not_cloud"):
            raise ValueError(f"{e.get('name') or e.get('id')}: not a cloud needs why_not_cloud")
    return reg


def status_for(stem, meta=None, reg=None):
    """The density entry for one library/parts stem, or None."""
    meta = meta if meta is not None else json.loads((PARTS / f"{stem}.json").read_bytes())
    own = meta.get("density")
    if isinstance(own, dict) and own.get("verdict") and "written_by" not in own:
        return dict(own, source="metadata")             # written by the part's school: wins
    for e in (reg or registry())["parts"]:
        if any(fnmatch.fnmatchcase(stem, m) for m in e["match"]):
            return dict({k: v for k, v in e.items() if k != "match"}, source="library/density_registry.json")
    return dict(own, source="metadata") if isinstance(own, dict) and own.get("verdict") else None


TESTED = {"holds": (True, True, True, True), "holds-1x-3x": (False, True, True, True), "1x-only": (False, True, False, False),
          "fails-own-bar": (False, False, False, False), "superseded": (False, True, False, False), "gap": (None, True, None, None),
          "not-a-cloud": (None, True, None, None)}


def block(entry, meta):
    """The metadata "density" block: verdict and numbers (this module) + tested/bar/seeds/source (volumes/door.py stage 2 schema)."""
    tested = entry.get("tested") or dict(zip(("0.5", "1", "2", "3"), TESTED[entry["verdict"]]))
    if entry["verdict"] == "superseded" and not entry.get("results"):
        tested = {"0.5": None, "1": True, "2": None, "3": None}
    out = dict(verdict=entry["verdict"], tested=tested, bar=meta.get("bar") or entry.get("bar") or "its school's bar (see results)",
               seeds=entry.get("seeds", ""), source=(entry.get("evidence") or ["library/density_registry.json"])[0])
    for k in ("results", "fix", "why_not_cloud", "note", "evidence"):
        if entry.get(k): out[k] = entry[k]
    out["written_by"] = "library/density_status.py --write from library/density_registry.json"
    return out


def write(folder=PARTS):
    reg, n = registry(), 0
    for path in sorted(folder.glob("*.json"), key=lambda p: p.name):
        meta = json.loads(path.read_bytes()); own = meta.get("density")
        if isinstance(own, dict) and own.get("verdict") and "written_by" not in own:
            continue                                     # the school wrote its own block: keep it
        meta.pop("density", None)
        e = next((e for e in reg["parts"] if any(fnmatch.fnmatchcase(path.stem, m) for m in e["match"])), None)
        if e is None:
            continue
        meta["density"] = block(e, meta); n += 1
        path.write_text(json.dumps(meta, indent=1) + ("\n" if path.read_text().endswith("\n") else ""))
    print(f"wrote density blocks into {n} part files")


def is_ready(meta):
    return meta.get("ready") is True and not meta.get("held")


def reference_rows(path=PARTS_MD):
    """Rows of the 'Exact and schooled reference parts' table in PARTS.md: (label, text)."""
    rows, inside = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Exact and schooled reference parts"
        elif inside and line.startswith("| ") and not line.startswith("| Part") and not line.startswith("|---"):
            label = re.sub(r"[*\[\]`]|\(.*?\)", "", line.split("|")[1]).replace("Shape ·", "").strip()
            rows.append((label, line))
    return rows


def audit(folder=PARTS, include_all=False):
    reg = registry()
    rows, missing = [], []
    for path in sorted(folder.glob("*.json"), key=lambda p: p.name):
        meta = json.loads(path.read_bytes()); st = status_for(path.stem, meta, reg)
        if is_ready(meta) and st is None:
            missing.append(f"library/parts/{path.name}: ready part with no density line")
        if include_all or is_ready(meta):
            rows.append(dict(id=path.stem, job=meta.get("job"), ready=is_ready(meta), verdict=st["verdict"] if st else "MISSING",
                             name=st.get("name", "") if st else "", results=st.get("results") if st else None, seeds=st.get("seeds", "") if st else ""))
    for label, line in reference_rows():
        if "Density:" not in line:
            missing.append(f"PARTS.md reference row '{label}': no 'Density:' line")
    return reg, rows, missing


SITE = ROOT / "docs/density/index.html"
CLASS = {"holds": "ok", "holds-1x-3x": "mix", "1x-only": "fail", "fails-own-bar": "fail", "superseded": "mute", "not-a-cloud": "mute", "gap": "fail"}
SHOW = {"holds": "holds ½×–3×", "holds-1x-3x": "holds 1×–3×, fails ½×", "1x-only": "1× only", "fails-own-bar": "misses its own bar",
        "superseded": "superseded", "not-a-cloud": "not a point cloud", "gap": "gap: never tested"}


def site(path=SITE):
    import html
    reg = registry(); h = html.escape
    ready = {p.stem for p in PARTS.glob("*.json") if is_ready(json.loads(p.read_bytes()))}
    rows = []
    for e in reg["parts"]:
        n_ready = sum(any(fnmatch.fnmatchcase(r, m) for m in e["match"]) for r in ready)
        rows.append((e, f"{n_ready} ready of {sum(1 for p in PARTS.glob('*.json') if any(fnmatch.fnmatchcase(p.stem, m) for m in e['match']))}"))
    rows += [(o, "outside the shelf") for o in reg["outside"]]
    order = list(CLASS)
    rows.sort(key=lambda t: order.index(t[0]["verdict"]))
    out = ['<!-- status:begin (generated by python library/density_status.py --site) -->', '<div class="scroll"><table id="shelftab">',
           '<tr><th>part</th><th>verdict</th><th class="n">½×</th><th class="n">1×</th><th class="n">2×</th><th class="n">3×</th><th>seeds / note</th></tr>']
    for e, where in rows:
        r = e.get("results") or {}
        note = e.get("seeds") or e.get("why_not_cloud") or e.get("note") or ""
        out.append(f'<tr class="{CLASS[e["verdict"]]}"><td>{h(e.get("name") or e.get("id"))} <span class="mute small">({h(where)})</span></td><td>{h(SHOW[e["verdict"]])}</td>'
                   + "".join(f'<td class="n">{h(str(r.get(k, "")))}</td>' for k in ("0.5", "1", "2", "3")) + f'<td class="small">{h(note)}</td></tr>')
    out += ['</table></div>', '<!-- status:end -->']
    text = path.read_text(encoding="utf-8"); a = text.index("<!-- status:begin"); b = text.index("<!-- status:end -->") + len("<!-- status:end -->")
    path.write_text(text[:a] + "\n".join(out) + text[b:], encoding="utf-8"); print(f"wrote {len(rows)} rows into {path.relative_to(ROOT)}")


def main():
    if "--site" in sys.argv:
        site(); return
    if "--write" in sys.argv:
        write(); return
    reg, rows, missing = audit(include_all="--all" in sys.argv)
    if "--check" in sys.argv:
        for m in missing: print("MISSING", m)
        print(f"density check: {len(rows)} ready parts, {len(reg['outside'])} outside entries, {len(missing)} missing")
        sys.exit(1 if missing else 0)
    def res(r): return " | ".join(f"{k}x {r.get(k, '')}" for k in ("0.5", "1", "2", "3")) if r else ""
    for r in rows:
        print(f"{r['id']:26} {r['verdict']:13} {r['name'][:44]:44} {res(r['results'])[:110]}")
    print()
    for o in reg["outside"]:
        print(f"{o['id'][:40]:40} {o['verdict']:13} {res(o.get('results'))[:110] or o.get('why_not_cloud', o.get('note', ''))[:110]}")
    counts = {}
    for v in [r["verdict"] for r in rows] + [o["verdict"] for o in reg["outside"]]: counts[v] = counts.get(v, 0) + 1
    print("\n" + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())), f"| missing {len(missing)}")


if __name__ == "__main__":
    main()
