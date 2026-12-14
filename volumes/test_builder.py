"""Compare the packed brains with fresh builds, their readers and downstream ports."""
import hashlib
import subprocess
import unittest

from . import artifacts as api, builder, engine, shelves

ROOT = builder.HERE.parent


class BuilderTests(unittest.TestCase):
    def test_clock_alignment(self):
        board = ROOT/"brains/listening.json"
        if not board.exists():
            board = builder.HERE/"robots/listening.compiled.json"
        subprocess.run(["node", "sphero/check_clock_alignment.mjs", board],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)

    def test_body_profiles(self):
        subprocess.run(["node", str(builder.HERE/"check_bodies.cjs")],
                       check=True, stdout=subprocess.DEVNULL)

    def test_examples(self):
        for key in builder.RECIPES:
            with self.subTest(key=key):
                artifact = builder.make(key)
                api.verify(artifact)
                if (ROOT/"manifest.json").exists():
                    copy = api.read(ROOT/"brains"/(key+".json"))
                    api.verify(copy)
                    self.assertEqual(copy["sha256"], artifact["sha256"])
        for key in ("fly", "relay"):
            drawing = builder.HERE/"examples"/(key+".diagram")
            drawn = builder.make(str(drawing))["payload"]
            original = builder.make(key)["payload"]
            for case in original["cases"]:
                rows = [tick["inputs"] for tick in case["ticks"]]
                self.assertEqual(list(api.stream(drawn,rows)), list(api.stream(original,rows)))

    def test_shelf(self):
        self.assertIn("relay_avg_s3", {p["id"] for p in shelves.inventory()["parts"]})
        if (ROOT/"manifest.json").exists():
            for path, digest in api.read(ROOT/"manifest.json")["sha256"].items():
                self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(), digest, path)

    def test_readouts(self):
        tables = builder.readouts()
        self.assertEqual(set(tables), {f"{task}_{s}" for s in (11,29,47)
                                      for task in ("life","highlife","counter","alternate")})
        # References from ca/ca.py and tm/tm.py plus hive_tm/check.py, only for assessment.
        counter = [[1,2,1],[0,0,0],[2,1,2],[0,2,1],[1,2,1],[2,0,0],[0,1,2],[1,1,2],[2,1,2]]
        alternate = [[1,2,1],[1,0,1],[1,2,1],[1,0,0],[1,2,2],[1,0,0],[0,1,2],[1,1,2],[2,1,2]]
        for reader, rows in tables.items():
            task, seed = reader.split("_")
            module = builder.hive(reader)
            program = engine.Compiler(dict(version=1, entry="h", modules={"h":module}, cases=[])).build()
            runner = engine.Runner.from_program(program)
            def step(i,j):
                return list(map(int, runner.step([(slot, x) for (slot,_),x in
                                                  zip(program["inputs"].values(), (i,j), strict=True)])))
            width = 9 if "life" in task else 3
            actual = [step(*divmod(i,width)) for i in range(len(rows))]
            self.assertEqual(actual, rows, reader)
            self.assertEqual(step(0,width), [-1]*len(rows[0]))
            self.assertEqual(step(1,-1), [-1]*len(rows[0]))
            if width == 9:
                target = [[int(n==3 or (c==1 and n==2) or (task=="highlife" and c==0 and n==6))]
                          for c in range(2) for n in range(9)]
                if seed == "11":
                    self.assertNotEqual(actual,target)
                    self.assertEqual(actual,[[0]]*18)
                    continue
            else:
                target = counter if task=="counter" else alternate
            self.assertEqual(actual,target,reader)

    def test_consumer(self):
        recipe = api.read(builder.HERE/builder.RECIPES["hive_brake"])
        row = dict(center=0,neighbors=6,x_m=1)
        for rule in ("highlife_29","life_29","highlife_11","highlife_47","life_47","life_11"):
            recipe["imports"]["eye"]["source"] = "hive/"+rule
            parked = rule in ("highlife_29","highlife_47")
            checks = recipe["cases"][0]["checks"]
            checks[0]["equals"] = parked
            checks[1]["equals"] = 0 if parked else "18/25"
            payload = api.build(builder.link(recipe))["payload"]
            rows = list(api.stream(payload,[row,row,None,row]))
            self.assertEqual(rows[0],rows[2])
            self.assertEqual(rows[0]["drive_mps"],"0" if parked else "18/25")
            self.assertEqual(rows[1]["drive_mps"],"0")

    def test_coincidence(self):
        payload = builder.make("coincidence")["payload"]
        for cut, expected in ((-1,[0,24,48]),(3,[0])):
            rows = api.stream(payload, ({"cut": i==cut} for i in range(49)))
            self.assertEqual([i for i,r in enumerate(rows) if r["both"]=="1"],expected)

    def test_reject(self):
        recipe = api.read(builder.HERE/builder.RECIPES["hive_brake"])
        with self.assertRaisesRegex(ValueError,"adapter"):
            builder.component(dict(source="fly"))
        recipe["modules"]["bench"]["nodes"]["cart"]["inputs"]["park"]="cell.alive"
        with self.assertRaisesRegex(ValueError,"expected flag"):
            api.build(builder.link(recipe))
        recipe["imports"]["bench"] = {"source":"latch"}
        with self.assertRaisesRegex(ValueError,"Duplicate module"):
            builder.link(recipe)

