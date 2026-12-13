import json
import tempfile
import sqlite3
import unittest
from pathlib import Path

from agent_shelf.workflow import audit, select, stamp, ledger, packet
from agent_shelf.treasury import setup, status, settle, measure


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.times = [f"2026-12-13T10:0{i}:00Z" for i in range(4)]

    def record(self, values):
        rows = [dict(payload=dict(timestamp=self.times[0], id="a", cwd=str(self.root)))]
        for i, v in enumerate(values):
            u = dict(input_tokens=v, cached_input_tokens=v//2, output_tokens=2,
                     reasoning_output_tokens=1)
            rows.append(dict(timestamp=self.times[i+1], type="event_msg",
                             payload=dict(type="token_count", info=dict(total_token_usage=u))))
        (self.root / "rollout-a.jsonl").write_text("\n".join(map(json.dumps, rows)), encoding="utf8")

    def test_accounting(self):
        self.record([10, 10, 40])
        a, b, c, d = map(stamp, self.times)
        self.assertFalse(audit(self.root, self.root / "other", a, b))
        x = audit(self.root, self.root, a, b)["main"]
        self.assertEqual((x["updates"], x["uncached"], x["output"]), (2, 20, 2))
        self.assertFalse(audit(self.root, self.root, c, d, True))
        y = audit(self.root, self.root, c, stamp("2026-12-13T10:04:00Z"), True)["main"]
        self.assertEqual((y["cached"], y["uncached"], y["output"]), (15, 15, 0))

    def test_reset(self):
        self.record([10, 4])
        with self.assertRaises(ValueError):
            audit(self.root, self.root, stamp(self.times[0]), stamp(self.times[3]))

    def test_retrieval(self):
        f = self.root / "log" / "note.md"
        f.parent.mkdir()
        f.write_text("Seed 1\nSeed 2 won\n", encoding="utf8")
        x = select(f, ["seed", "won", "score"], self.root)
        self.assertEqual(x["lines"], {1: "Seed 1", 2: "Seed 2 won"})
        self.assertEqual(x["missing"], ["score"])
        with self.assertRaises(ValueError):
            select(self.root / "outside.md", ["seed"], self.root)

    def test_batch_and_stale_receipt(self):
        db = ledger(":memory:")
        folder = self.root / "log"
        folder.mkdir()
        f, g = folder/"a.md", folder/"b.md"
        f.write_text("Seed 1\nSeed 2 won\n")
        g.write_text("Seed 1\n")
        requests = [[f, "seed"], [g, "seed", "absent"], [f, "won"]]
        def read(ticket=None, reader="one"):
            return json.loads(packet(db, self.root, requests, "j", ticket, reader))
        first = read()
        self.assertEqual(len(first["records"]), 2)
        self.assertEqual(first["records"][1]["missing"], ["absent"])
        self.assertEqual(first["records"][0]["lines"], {"1":"Seed 1","2":"Seed 2 won"})
        with self.assertRaises(ValueError):
            read(first["receipt"], "two")
        f.write_text("Seed 3\nSeed 2 won\n")
        g.write_text("empty\n")
        again = read(first["receipt"])["records"]
        self.assertEqual(again[0]["unchanged"], [2])
        self.assertEqual(again[0]["lines"], {"1":"Seed 3"})
        self.assertEqual(again[1]["missing"], ["seed","absent"])
        self.assertEqual(read()["records"][0]["lines"]["2"], "Seed 2 won")

    def test_ledger(self):
        db = ledger(":memory:")
        setup(db)
        db.execute("INSERT INTO charges VALUES('build','','t',?)",
                   (json.dumps(dict(cached=10,uncached=5,output=2)),))
        (self.root/"log").mkdir()
        f = self.root/"log"/"note.md"
        f.write_text("a")
        def run(job):
            packet(db,self.root,[[f,"a"]],job)
        run("build")
        run("p")
        self.assertFalse(status(db)["token_payback"])
        with self.assertRaises(ValueError):
            settle(db,"build",[20,20,20],[1,1,1],"pass","log/test")
        settle(db,"p",[20,20,20],[1,1,1],"pass","log/test")
        self.assertTrue(status(db)["token_payback"])
        with self.assertRaises(sqlite3.IntegrityError):
            settle(db,"p",[20,20,20],[1,1,1],"pass","log/repeat")
        run("q")
        settle(db,"q",[5,5,5],[1,1,2],"fail","log/fail")
        self.assertEqual(status(db)["net"]["output"],15)
        self.assertFalse(status(db)["token_payback"])
        run("r")
        settle(db,"r",None,None,"unmatched","log/unknown")
        self.assertEqual(status(db)["unmatched"],1)
        self.assertEqual(status(db)["net"]["output"],15)
        with self.assertRaises(ValueError):
            run("r")

    def test_charge_window_and_child(self):
        folder = self.root/"sessions"/"2026"/"12"/"13"
        folder.mkdir(parents=True)
        def event(kind,i,tokens=None):
            p = dict(type=kind,turn_id="turn")
            if tokens:
                p["info"]=dict(total_token_usage=dict(input_tokens=tokens,
                    cached_input_tokens=2,output_tokens=1))
            return dict(timestamp=self.times[i],type="event_msg",payload=p)
        def write(key,parent,events):
            path = folder / f"rollout-{key}.jsonl"
            meta = dict(payload=dict(cwd=str(self.root),id=key,parent_thread_id=parent,
                                     timestamp=self.times[1]))
            path.write_text("\n".join(map(json.dumps,[meta]+events)))
            return path
        path=write("main",None,[event("task_started",0),event("token_count",1,10),
                                event("task_complete",2),event("token_count",3,100)])
        write("child","main",[event("token_count",1,8)])
        write("other",None,[event("token_count",1,90)])
        self.assertEqual(measure(path,"turn"),(dict(cached=4,uncached=14,output=2),True))
