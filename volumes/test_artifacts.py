"""Run with python -S -m unittest volumes.test_artifacts. No third-party dependencies."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from . import artifacts as api

HERE = Path(__file__).parent
LATCH = HERE/"examples/latch.json"
FLY = HERE/"boards/fly.json"
RELAY = HERE/"boards/relay.json"


class PublicCompiler(unittest.TestCase):
    def test_relay_impulse_and_reset(self):
        p = api.build(api.read(RELAY))["payload"]
        rows = [r["inputs"] for r in p["cases"][1]["ticks"]]
        quiet = list(api.stream(p,[{"signal":0}]*len(rows)))
        response = list(api.stream(p,rows+[None]+rows))
        self.assertEqual(response[:len(rows)],response[len(rows):])
        first = {k:next(t for t,row in enumerate(quiet) if abs(row[k]-response[t][k])>1e-10)
                 for k in quiet[0]}
        self.assertEqual(first,dict(first=1,second=2,extra_tick=3))
        with self.assertRaisesRegex(ValueError,"signal"):
            list(api.stream(p,[{"signal":[1,2]}]))

    def test_relay_port_and_checkpoint(self):
        spec = api.read(RELAY)
        spec["modules"]["wire"]["inputs"]["signal"]="arrow64"
        with self.assertRaisesRegex(ValueError,"arrow64"):
            api.build(spec)
        spec = api.read(RELAY)
        spec["part"]["id"]="relay_avg_s1"
        with self.assertRaisesRegex(ValueError,"relay_avg_s3"):
            api.build(spec)

    def test_native_link_indices(self):
        from .native_board import native_layout
        board = api.build(api.read(RELAY))["payload"]["board"]
        program = board["program"]
        ports,order = native_layout(program,"shelf_relay")
        # A delayed reader may be scheduled before its producer.
        head = order[0]
        self.assertEqual([ports[i] for i in order],[0,4+head,1+head])
        program["steps"][order[2]][2][0][1] = 2
        with self.assertRaisesRegex(ValueError,"delay"):
            native_layout(program,"shelf_relay")

    def test_examples(self):
        for path in sorted((HERE/"examples").glob("*.json")):
            with self.subTest(path=path):
                artifact = api.build(api.read(path))
                self.assertIn("exact replay",api.verify(json.loads(api.encode(artifact))))

    def test_wrong_delay_fails_at_tick_zero(self):
        spec = api.read(LATCH)
        spec["modules"]["bench"]["nodes"]["state"]["inputs"]["set"] = "pulse.out"
        with self.assertRaisesRegex(ValueError,"early_write: tick 0, port held: expected False, observed True"):
            api.build(spec)

    def test_version(self):
        for key in ("scalar","field"):
            source = api.read(FLY if key=="field" else LATCH)
            source["version"] = 2
            with self.assertRaisesRegex(ValueError,"descriptor version"):
                api.build(source)
        artifact = api.build(api.read(LATCH))
        artifact["version"] = True
        with self.assertRaisesRegex(ValueError,"artifact version"):
            api.verify(artifact)

    def test_scalar_reset(self):
        payload = api.build(api.read(LATCH))["payload"]
        pulse = dict(write=1,reset=False,extra=0)
        quiet = dict(pulse,write=0)
        output = list(api.stream(payload,[pulse,quiet,quiet,None,quiet,quiet]))
        self.assertEqual([r["held"] for r in output],[False,True,True,False,False])
        with self.assertRaisesRegex(ValueError,"Unknown case"):
            list(api.stream(payload,[],"unknown"))

    def test_changed_fly_wire(self):
        spec = api.read(FLY)
        spec["modules"]["flight"]["nodes"]["steady"]["inputs"][0]["delay"] = 2
        with self.assertRaisesRegex(ValueError,"brake_off startup tick [0-9]+ port steady: expected .*observed"):
            api.build(spec)

    def test_weights_and_traces(self):
        artifact = api.build(api.read(FLY))
        for mode,pattern in (("weights","identity"),("reference","brake_on startup tick 1 port lean"),
                             ("order","input order"),("checksum","checksum")):
            with self.subTest(mode=mode),self.assertRaisesRegex(ValueError,pattern):
                a = deepcopy(artifact)
                p = a["payload"]
                if mode=="weights":
                    p["board"]["part"]["weights"]["base"][0] += .2
                elif mode=="reference":
                    p["cases"][1]["ticks"][1]["outputs"]["lean"][0] += .1
                elif mode=="order":
                    inputs = p["board"]["program"]["inputs"]
                    inputs["eye"] = inputs.pop("eye")
                else:
                    a["sha256"]="0"*64
                api.verify(a)

    def test_field_stream_reset_and_shapes(self):
        p = api.build(api.read(FLY))["payload"]
        rows = p["cases"][0]["ticks"]
        data = [r["inputs"] for r in rows]
        result = list(api.stream(p,data+[None]+data))
        self.assertEqual(result[:len(rows)],result[len(rows):])
        for bad in ([1],[1,float("nan")],[0,True]):
            with self.assertRaisesRegex(ValueError,"eye"):
                list(api.stream(p,[dict(data[0],eye=bad)]))

    def test_cli_no_site_packages(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"portable.json"
            def invoke(*args):
                return subprocess.run([sys.executable,"-B","-S","-m","volumes.drf",*args],
                                      cwd=HERE.parent,text=True,capture_output=True)
            result = invoke("build",FLY,"--out",path)
            self.assertEqual(result.returncode,0,result.stderr)
            check = invoke("verify",path)
            self.assertEqual(check.returncode,0,check.stderr)
            self.assertIn("reset",check.stdout)
            self.assertNotEqual(invoke("build",LATCH,"--out",path).returncode,0)
            self.assertEqual(api.read(path)["payload"]["kind"],"field")
            a = api.read(path)
            a["payload"]["cases"][0]["ticks"][0]["outputs"]["lean"][0]=9
            path.write_text(api.encode(a))
            result = invoke("verify",path)
            self.assertNotEqual(result.returncode,0)
            self.assertIn("tick 0 port lean",result.stderr)

    def test_public_cli_dispatch(self):
        """python -m volumes picks the portable format for scalar descriptors and DrFrankenstein for trained boards"""
        with tempfile.TemporaryDirectory() as temp:
            def invoke(*args):
                return subprocess.run([sys.executable,"-B","-S","-m","volumes",*map(str,args)],
                                      cwd=HERE.parent,text=True,capture_output=True)
            latch, board, forced = (Path(temp)/name for name in ("latch.json","fly.json","latch-drf.json"))
            for args,path,fmt in (((LATCH,),latch,"volumes-artifact"),((FLY,),board,"drfrankenstein-volume"),
                                  ((LATCH,"--target","drf"),forced,"drfrankenstein-volume")):
                result = invoke("build",*args,"--out",path)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertEqual(api.read(path)["format"],fmt)
                check = invoke("verify",path)
                self.assertEqual(check.returncode,0,check.stderr)
            self.assertEqual(api.read(board),api.build(api.read(FLY)))
            self.assertNotEqual(invoke("run",latch).returncode,0)
            run = subprocess.run([sys.executable,"-B","-S","-m","volumes","run",str(forced)],cwd=HERE.parent,text=True,
                                 capture_output=True,input='{"write":1,"reset":false,"extra":0}\n')
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(len(run.stdout.splitlines()),1)


if __name__=="__main__":
    unittest.main()
