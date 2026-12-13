"""Tests for lookup.py: the lessons checker and the search over lessons, shelf, pool and log (no third-party packages)."""
import os, tempfile, unittest
import lookup


class Check(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        open(os.path.join(self.root, 'ev.md'), 'w').write('x')

    def errs(self, text):
        return lookup.check(text, root=self.root)[0]

    def test_good_and_retired(self):
        text = '## A\n- **L01** True. **Do:** this. ([e](ev.md))\n## Retired\n- **L02** Old. wrong: see ([e](ev.md))\n'
        self.assertEqual(self.errs(text), [])
        self.assertEqual([l['id'] for l in lookup.lessons(text)], ['L01'])

    def test_problems(self):
        self.assertTrue(self.errs('- **L01** No link.\n'))
        self.assertTrue(self.errs('- **L01** Gone ([e](missing.md))\n'))
        self.assertTrue(self.errs('- **L01** a ([e](ev.md))\n- **L01** b ([e](ev.md))\n'))
        self.assertTrue(self.errs('## Retired\n- **L03** No reason ([e](ev.md))\n'))
        self.assertTrue(self.errs('- **L01** ' + 'x' * 500 + ' ([e](ev.md))\n'))

    def test_cap(self):
        text = ''.join(f'- **L{i:02d}** t ([e](ev.md))\n' for i in range(1, lookup.CAP + 2))
        self.assertTrue(any('cap' in e for e in self.errs(text)))


class Search(unittest.TestCase):
    def test_words_and_score(self):
        self.assertIn('half', lookup.words('legs at ½x density'))
        self.assertEqual(lookup.score(lookup.words('half density'), 'loses points at ½x density'), 1.0)
        self.assertEqual(lookup.score(lookup.words('adders'), 'the adder ran cold'), 1.0)

    def test_repo_lessons_parse_and_brief(self):
        self.assertTrue(lookup.lessons())
        self.assertIn('L', lookup.brief('shelf adder input range', out=None))


if __name__ == '__main__':
    unittest.main()
