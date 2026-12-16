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


class Reflex(unittest.TestCase):
    def test_cues_fire_on_paths_and_added_lines(self):
        text = ('- **L01** Fieldpart rule ([e](x)) · fires on: `library/fieldpart.py`\n'
                '- **L02** Adder range ([e](x)) · fires on: `~fsum_`\n- **L03** Silent ([e](x))\n')
        items = lookup.lessons(text)
        self.assertEqual(items[0]['cues'], ['library/fieldpart.py'])
        self.assertNotIn('fires on', items[0]['text'])
        fired = [l['id'] for l, _ in lookup.fire(['library/fieldpart.py'], ['p = load("fsum_L1H3_s1")'], items)]
        self.assertEqual(fired, ['L01', 'L02'])
        self.assertEqual(lookup.fire(['README.md'], ['nothing'], items), [])

    def test_bad_regex_cue(self):
        root = tempfile.mkdtemp(); open(os.path.join(root, 'ev.md'), 'w').write('x')
        self.assertTrue(lookup.check('- **L01** a ([e](ev.md)) · fires on: `~(unclosed`\n', root=root)[0])


class Search(unittest.TestCase):
    def test_words_and_score(self):
        self.assertIn('half', lookup.words('legs at ½x density'))
        self.assertEqual(lookup.score(lookup.words('half density'), 'loses points at ½x density'), 1.0)
        self.assertEqual(lookup.score(lookup.words('adders'), 'the adder ran cold'), 1.0)

    def test_repo_lessons_parse_and_brief(self):
        self.assertTrue(lookup.lessons())
        self.assertIn('L', lookup.brief('shelf adder input range', out=None))


class PrBody(unittest.TestCase):
    def test_sections_match_the_template(self):
        import io, contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            lookup.pr_body('HEAD')
        body = buf.getvalue()
        template = open(os.path.join(lookup.ROOT, '.github', 'pull_request_template.md'), encoding='utf-8').read()
        heads = [l for l in template.splitlines() if l.startswith('## ')]
        self.assertEqual([l for l in body.splitlines() if l.startswith('## ')], heads)


class NextId(unittest.TestCase):
    def test_above_every_id_in_this_tree(self):
        nid, _ = lookup.next_id(fetch=False)
        here = [int(l['id'][1:]) for l in lookup.lessons(open(lookup.LESSONS, encoding='utf-8').read())]
        self.assertGreater(int(nid[1:]), max(here))


class PrReport(unittest.TestCase):
    def report(self, body):
        import io, json, contextlib
        path = os.path.join(tempfile.mkdtemp(), 'event.json')
        json.dump({'pull_request': {'body': body}}, open(path, 'w'))
        with contextlib.redirect_stdout(io.StringIO()):
            return lookup.pr_report(path)

    def test_flags_missing_empty_and_todo_only(self):
        self.assertTrue(self.report('## What changed\nx\n'))
        self.assertTrue(self.report('## Lookup and reuse\n<!-- fill -->\n## Site\n'))
        self.assertTrue(self.report('## Lookup and reuse\n- L01 TODO checked\n## Site\n'))
        self.assertFalse(self.report('## Lookup and reuse\n- L01 checked: fed at scale 2\n## Site\n'))
        self.assertTrue(self.report(None or ''))


if __name__ == '__main__':
    unittest.main()
