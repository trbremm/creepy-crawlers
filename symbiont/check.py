"""Independent truth table, changed demonstration and persistent lifecycle."""
from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
from .core import Gene, HOSTS, Host, grow, run, exchange, teach, calibrate


class ReversedTeacher(Host):
    def show(self, pair, address):
        return pair[1-address]


def checks():
    organ, _ = teach(HOSTS["A"])
    changed, _ = teach(ReversedTeacher(False, False))
    assert organ.reader == "indexed" and changed.reader == "opposite"
    assert run(grow(changed),(1,0),0)["read"] == 0
    assert run(grow(organ),(1,0),0)["read"] == 1
    for name,host in HOSTS.items():
        g, profile = calibrate(host,organ)
        assert [len(r["surviving"]) for r in profile] == [2,1]
        # Independent direct fit from two accept bits. No access to the selected genome.
        reply = int(not profile[1]["accepted"])
        address = int(not profile[0]["accepted"]) ^ reply
        program = grow(g)
        for a,b,q,c in product(range(2),repeat=4):
            answer = exchange(host,program,(a,b),q,c)
            expected = (a if q==0 else b) != c
            assert answer["decision"] == expected
            assert answer["wire"] == ((a,b)[answer["raw"] ^ address] ^ reply)
            assert answer["state"]["index"] == q
            for i in (0,1):
                edit = (a^(i==0), b^(i==1))
                alt = exchange(host,program,edit,q,c)
                assert (alt["decision"] != expected) == (i==q)
            other = exchange(host,program,(a,b),q,1-c)
            assert other["decision"] != expected and other["wire"] == answer["wire"]
        for field,value in dict(reader="opposite",retention=False,assist="never",
                                request_flip=not g.request_flip,reply_flip=not g.reply_flip).items():
            mutant = grow(replace(g,**{field:value}))
            assert any(exchange(host,mutant,(1,0),q,0)["decision"] != 1-q for q in (0,1))
    # Process boundaries force the only retained payload to come from disk.
    with TemporaryDirectory() as temp:
        root = Path(temp)/"first"
        def call(*args):
            return json.loads(subprocess.check_output(
                [sys.executable,"-m","symbiont.individual",str(root),*args]))
        call("new")
        a = call("connect","A")
        call("write","1","0")
        assert call("read","0","0")["decision"] == 1
        call("write","0","1")
        assert call("read","0","0")["decision"] == 0
        call("forget")
        assert call("read","1","0")["status"] == "unaided"
        call("write","1","0")
        call("disconnect")
        assert not (root/"memory.json").exists()
        assert call("read","0","0")["status"] == "disconnected"
        assert call("export") == dict(reader="indexed",retention=True)
        b = call("connect","B")
        assert "teaching" not in b and b["gene"]["request_flip"]
        assert call("read","0","0")["status"] == "unaided"
        call("write","1","0")
        assert call("read","0","0")["decision"] == 1
        back = call("restore","1")
        assert back["gene"] == a["gene"] and back["parent"] == 1
        assert call("read","0","0")["status"] == "unaided"
        call("write","1","0")
        assert call("read","0","0")["decision"] == 1
        history = call("inspect")
        assert len(history)==5
        return history


if __name__ == "__main__":
    history = checks()
    Path(__file__).with_name("ancestry.json").write_text(json.dumps(history,indent=2)+"\n")
    print("Teacher, dial, cell, private challenge, five genes and A -> B -> A passed")
