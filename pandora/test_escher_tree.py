"""Audit recorded pupils and compare an explicit nearest visible colour."""
import json
from tempfile import TemporaryDirectory
import unittest

from . import escher_tree as tree


class Tree(unittest.TestCase):
    def test_replay(self):
        for name in ("tiles","spot"):
            saved=json.loads((tree.LAB/(name+".json")).read_bytes())
            with TemporaryDirectory() as tmp:
                path=tree.Path(tmp)/"test.png"
                tree.print_actions(path,tree.replay_tiles(saved),saved["box"])
                self.assertEqual(path.read_bytes(),(tree.LAB/(name+".png")).read_bytes())
            saved.pop("code")
            with self.assertRaises(KeyError):
                tree.replay_tiles(saved)

    def test_control(self):
        with tree.sync_playwright() as pw:
            browser=pw.chromium.launch(channel="msedge",args=["--disable-accelerated-2d-canvas"])
            data=tree.capture(browser.new_page(offline=True))[1]
            browser.close()
        pixels=list(zip(*[data[k::3] for k in range(3)]))
        for phase,suffix in [(1,""),(3,"-fresh")]:
            hidden=[i for i,(x,y) in enumerate(tree.GRID) if (x//4+3*(y//4))%5==phase]
            visible=sorted(set(range(len(pixels)))-set(hidden))
            box=tree.pigments([pixels[i] for i in visible])
            labels=[tree.closest(p,box) for p in pixels]
            def nearest(i):
                x,y=tree.GRID[i]
                return min(visible,key=lambda j:(x-tree.GRID[j][0])**2+(y-tree.GRID[j][1])**2)
            matches=[(i,nearest(i)) for i in hidden]
            n=sum(labels[i]==labels[j] for i,j in matches)
            error=sum(sum(abs(a-b) for a,b in zip(pixels[i],box[labels[j]])) for i,j in matches)
            print("Nearest visible",phase,n,len(hidden),round(error/(3*len(hidden)),3))
            report=json.loads((tree.LAB/("spot"+suffix+"-score.json")).read_bytes())
            self.assertEqual(report["held"],len(hidden))
            self.assertEqual([r["seed"] for r in report["runs"]],[11,29,47])
            for row in report["runs"]:
                self.assertTrue(row["restart"])
                for key in ["split","wrong_address","shuffled"]:
                    self.assertLess(row["trained"]["mae"],row[key]["mae"])


if __name__=="__main__":
    unittest.main()
