import unittest
from kraken.k19_review import responses, omit, inputs, read


class OmissionTests(unittest.TestCase):
    def test_conflict(self):
        rows = read('value',0)
        rows.append(dict(rows[0],at=-2))
        with self.assertRaises(ValueError):
            responses(rows)

    def test_missing(self):
        rows = read('value',1)
        with self.assertRaises(KeyError):
            list(omit([r for r in rows if abs(sum(inputs(r)))!=1]))

    def test_signs(self):
        for i in range(3):
            for _,silent,both,one in omit(read('value',i)):
                self.assertEqual(one[0],.5 if silent else both[0])
                self.assertEqual(one[1],.5 if silent else both[1])
