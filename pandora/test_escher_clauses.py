import json
import unittest
from .escher_clauses import HOME, interpret, example, words
from .escher_requests import read
from .escher_omission import cells


class Clauses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reader = json.loads((HOME/'clauses/11.json').read_bytes())

    def test_return(self):
        row,_ = example(5,False,False,True)
        text = row['text']
        plan,runs = interpret(self.reader,[text])
        self.assertEqual(runs[0]['links'],row['links'])
        self.assertIn('white star',plan[0])
        self.assertEqual(max(s[3] for s in runs[0]['steps']),6)
        _,wrong = interpret(self.reader,[text],{'overwrite':True})
        self.assertTrue(wrong[0]['ok'])
        self.assertNotEqual(wrong[0]['links'],row['links'])
        self.assertEqual(read(self.reader,[text],{'flat':True}),[''])
        self.assertEqual(read(self.reader,[text]),plan)

    def test_pair(self):
        a,b = [example(1,False,i,False)[0]['text'] for i in [False,True]]
        self.assertEqual(sorted(words(a)),sorted(words(b)))
        first,second = read(self.reader,[a,b])
        self.assertIn('white star',first)
        self.assertIn('gold rings',first)
        self.assertIn('white ring',second)
        self.assertIn('gold stars',second)

    def test_missing_and_bounds(self):
        self.assertEqual(cells(2)-cells(1),{(11,6)})
        prompts = ['Draw a bird with eyes that are circular and wings that are',
                   'Draw a bird with eyes that are blue and wings that are sparkling.',
                   'Draw a bird with eyes that '+('unlike the wings that '*31)+'are sparkling.',
                   'draw '*257]
        self.assertEqual(read(self.reader,prompts),['']*len(prompts))
