import json
from pathlib import Path
import tempfile
import unittest
from .escher_parts import HOME, EXAMPLES, parts, illustration, pixels, make, render, spread
from .check_escher_parts import box, TESTS


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pupil=json.loads((HOME/"school.json").read_bytes())

    def test_description(self):
        descriptions=[*EXAMPLES.values(),*TESTS,"A body with three pairs of legs and a head."]
        plans=parts.parse(descriptions,self.pupil["reader"])
        for text,items in zip(descriptions,plans,strict=True):
            tokens=parts.tokenize(text)
            reference=parts.GRAMMAR.parse([k for k,_ in tokens])
            self.assertEqual(items,parts.lower(reference["tree"],tokens))
        self.assertEqual(plans[-1][1]["count"],6)
        for text in ["a body with wings on", "a body and", "a luminous unicorn"]:
            with self.assertRaises(ValueError):
                parts.parse([text],self.pupil["reader"])
        for plan in parts.parse(["three legs","a body with three wings",
                "a body with two segments and two legs on segment 3",
                "a body, a head and a head", "two bodies"],self.pupil["reader"]):
            with self.assertRaises(ValueError):
                illustration.compile_card(plan)

    def test_spread(self):
        whole,hole=spread(self.pupil,[box(False),box(True)])
        self.assertFalse(whole["leak"])
        self.assertTrue(hole["leak"])
        self.assertEqual(len(hole["history"]),9)
        self.assertEqual([len(s) for s in whole["history"]],[1,4,8,12,16,16,12,8,4])
        sealed,=spread(self.pupil,[box(False)],{"split":True})
        self.assertEqual(len(sealed["history"]),1)

    def test_replay(self):
        plans=parts.parse(TESTS,self.pupil["reader"])
        cards=[]
        for i,plan in enumerate(plans):
            with tempfile.TemporaryDirectory() as tmp:
                folder=Path(tmp)
                make(TESTS[i],plan,self.pupil,folder)
                for file in ("sprite.png","growth.png","card.svg"):
                    self.assertEqual((folder/file).read_bytes(),(HOME/f"mount-{i}"/file).read_bytes())
                cards.append((folder/"sprite.png").read_bytes())
                anatomy=json.loads((folder/"anatomy.json").read_bytes())
                wings=[m for m in anatomy["mounts"] if m["part"]=="wing"]
                self.assertEqual([m["segment"] for m in wings],[[1,1],[5,5]][i])
                self.assertTrue(all(m["visible_delta"]>0 for m in anatomy["mounts"]))
        self.assertNotEqual(*cards)
        card=json.loads((HOME/"comet/drawing.json").read_bytes())
        board=pixels.composite(*render(self.pupil,card,fit=False))
        self.assertEqual(pixels.card(board),(HOME/"comet/card.svg").read_text())

    def test_new_combination(self):
        brief="A round honey body, six arms, two small wings, three eyes and a forked tail"
        items,=parts.parse([brief],self.pupil["reader"])
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            make(brief,items,self.pupil,out)
            mounts=json.loads((out/"anatomy.json").read_bytes())["mounts"]
            self.assertEqual(sum(m["part"]=="arm" for m in mounts),6)
