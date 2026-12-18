"""Frozen WordNet 3.0 source. The extraction is separate from all experiments."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import zipfile

URL = "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/wordnet.zip"
SHA = "cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59"
ROOT = Path(__file__).resolve().parents[1]/"genesis"


def extract(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected archive")
    with zipfile.ZipFile(path) as z:
        data = z.read("wordnet/data.noun")
        license_text = z.read("wordnet/LICENSE").decode("ascii")
    nodes = {}
    for line in data.decode("ascii").splitlines():
        if line.startswith(" "):
            continue
        spec, gloss = line.split("|", 1)
        fields = spec.split()
        if fields[1] != "06":
            continue
        end = 4+2*int(fields[3], 16)
        pointers = [fields[i:i+4] for i in range(end+1, end+1+4*int(fields[end]), 4)]
        parents = [b for a,b,c,d in pointers if a in ("@", "@i")]
        children = [b for a,b,c,d in pointers if (a,c,d)==("~","n","0000")]
        nodes[fields[0]] = dict(id=fields[0], lemma=fields[4], definition=gloss.strip(),
                               parents=parents, children=children,
                               direct=[b for a,b,c,d in pointers if (a,c,d)==("@","n","0000")])
    def key(i):
        return nodes[i]["lemma"].casefold(), i
    families, used = [], set()
    for i in sorted(nodes, key=key):
        if key(i)[0] in used:
            continue
        names = {key(i)[0]}
        group = []
        for j in sorted(set(nodes[i]["children"]) & nodes.keys(), key=key):
            name = key(j)[0]
            if nodes[j]["direct"] == [i] and nodes[j]["parents"] == [i] and name not in used|names:
                group.append(j)
                names.add(name)
            if len(group) == 6:
                break
        if len(group) < 6:
            continue
        used |= names
        def sense(k):
            return {f:nodes[k][f] for f in ("id","lemma","definition")}
        families.append(dict(parent=sense(i), members=list(map(sense,group))))
        if len(families) == 4:
            break
    assert len(families)==4
    obj = dict(version="Princeton WordNet 3.0", source=URL, archive_sha256=SHA,
               archive_bytes=path.stat().st_size, noun_bytes=len(data),
               noun_sha256=sha256(data).hexdigest(), relation="noun.artifact ~", families=families)
    (ROOT/"LICENSE").write_bytes(("\n".join(s.rstrip() for s in license_text.splitlines()).strip()+"\n").encode())
    (ROOT/"slice.json").write_bytes((json.dumps(obj,indent=2)+"\n").encode())


if __name__ == "__main__":
    extract(Path(sys.argv[1]))
