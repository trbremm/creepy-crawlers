import json
from datetime import datetime, timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import homeostasis as h
from . import health
from mendel.experiment import ROOT, load

NOW = datetime(2026,12,19,23,0)


class Rest(unittest.TestCase):
    def setUp(self):
        self.body = load(ROOT/"argiope/research-body.json")
        self.state = dict(ids=list({k for g in self.body["groups"] for k in g["members"]}))

    def due(self, when=NOW, free=60, ac=True, **kw):
        return h.regulate(self.body,self.state,when,free*h.GIB,ac,**kw)["due"]

    def test_contact_comparisons_in_isolation(self):
        # Restrict the intervention to these two comparisons. Future alternate
        # paths in the full library should stay free to reconnect the studies.
        edges = {"contact-history", "quiet-twin"}
        groups = [g for g in self.body["groups"] if g["id"] in edges]
        root = "site-ouroboros"
        ids = {root, "seam-school", "return-seams", "pandora-convergence",
               "seam-meaning", "seam-reread"}
        from .relations import pulse
        fragment = dict(self.body, groups=groups)
        self.assertEqual(pulse(fragment, root), ids)
        self.assertEqual(pulse(fragment, root, "contact-history"), {root})
        self.assertEqual(ids - pulse(fragment, root, "quiet-twin"),
                         {"seam-meaning", "seam-reread"})
        self.assertEqual(pulse(fragment, "seam-reread"), ids)

    def test_timing_and_recall_are_separate_comparisons(self):
        from .relations import pulse
        timing = {"eraser-events", "2026-12-18-1946-curved-time",
                  "2026-12-18-1901-ink-critters", "causal-dream"}
        recall = {"seam-reread", "seam-select", "seam-meaning-query"}
        groups = [g for g in self.body["groups"] if g["id"] in {"early-signal", "which-touch"}]
        fragment = dict(self.body, groups=groups)
        for edge, members in (("early-signal", timing), ("which-touch", recall)):
            for root in members:
                self.assertEqual(pulse(fragment, root), members)
                self.assertEqual(pulse(fragment, root, edge), {root})

    def test_insight(self):
        day = NOW-timedelta(hours=8)
        self.assertIn("insight",self.due(day))
        self.assertNotIn("insight",self.due(day,cut="reviewed-recall"))
        self.assertNotIn("insight",self.due(day,free=10))
        self.assertNotIn("insight",self.due(day,ac=False))
        self.assertNotIn("insight",self.due())
        self.state["last"] = {"insight":day.timestamp()}
        self.assertNotIn("insight",self.due(day))
        self.assertIn("insight",self.due(day+timedelta(days=1)))
        self.state["insight_pending"] = True
        self.assertIn("insight",self.due(day))
        self.state["insight_paused"] = True
        self.assertNotIn("insight",self.due(day))

    def test_calendar(self):
        self.assertIn("dream",self.due())
        self.assertNotIn("dream",self.due(first_night="2026-12-20"))
        self.assertNotIn("dream",self.due(stopped=True))
        self.state["night"]="2026-12-19"
        self.assertNotIn("dream",self.due(NOW+timedelta(hours=3)))
        self.assertNotIn("dream",self.due(NOW+timedelta(hours=7)))
        self.assertIn("dream",self.due(NOW+timedelta(days=1)))
        self.assertEqual(self.due(ac=False),[])

    def test_route_pressure_and_disabled(self):
        self.assertNotIn("dream",self.due(free=10))
        self.assertNotIn("dream",self.due(cut="heading"))
        day = NOW-timedelta(hours=8)
        self.assertIn("storage",self.due(day,free=10))
        self.assertNotIn("storage",self.due(day,free=10,cut="round-trip"))
        self.assertNotIn("storage",self.due(day,free=60))
        self.state["last"] = {k:day.timestamp() for k in h.PERIOD}
        self.assertEqual(self.due(day),[])
        self.assertEqual(self.due(day+timedelta(hours=2)),["library"])
        self.state["retry"]={"library":(day+timedelta(hours=3)).timestamp()}
        self.assertEqual(self.due(day+timedelta(hours=2)),[])

    def test_no_promotion_on_failed_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"dream").mkdir()
            latest=root/"dream/verified.json"
            h.write(latest,dict(night="2026-12-18",checkpoint={"index":1}))
            before=latest.read_bytes()
            with patch.object(h.subprocess,"run",side_effect=[None,ValueError("replay")]) as run:
                with self.assertRaisesRegex(ValueError,"replay"):
                    h.dream(root,"2026-12-19")
                self.assertEqual(run.call_args.args[0][-1],"--verify")
            self.assertEqual(before,latest.read_bytes())

    def test_stop_and_lock(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)
            (home/"STOP").touch()
            self.assertEqual(h.tick(None,home,{}),0)
            self.assertFalse((home/"status.json").exists())
            with h.lock(home):
                with self.assertRaises(OSError), h.lock(home):
                    pass
            with h.lock(home):
                pass

    def test_stalled_worktree_is_reported_and_left_alone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/".git").mkdir()
            pending=root/".git/index.lock"
            pending.write_bytes(b"unfinished")
            raw=f"worktree {root}\0HEAD a\0\0".encode()
            with patch.object(health,"git",return_value=raw):
                paths,info=health.trees(root,pending.stat().st_mtime+7201)
            self.assertFalse(paths)
            self.assertEqual(info["long_index_locks"],[str(root)])
            self.assertEqual(pending.read_bytes(),b"unfinished")

    def test_flags(self):
        rows=[dict(evidence="a",outcome="supports",stale=False),
              dict(evidence="a",outcome="challenges",stale=True)]
        self.assertEqual(health.summarize({"pressure":rows})[0]["flags"],
                         ["repeated source","conflict","source changed"])
