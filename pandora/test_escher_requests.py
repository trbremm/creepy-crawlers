import json
import unittest

from mendel import escher
from pandora.escher_requests import HOME, read, reverse_order
from pandora.escher_vision import session


class ReaderTests(unittest.TestCase):
    def test_bounded(self):
        for change in ({'answer':'bird'}, {'margin':.35,'rate':.09}, {'rate':1},
                       {'margin':float('nan')}, {}, {'rate':.12}):
            with self.assertRaises(ValueError):
                escher.reader(11,change)
        card = escher.reader(11,{'rate':.09})
        for altered in (dict(card,actions=5),dict(card,label='bird'),dict(card,margin=.2)):
            with self.assertRaises(ValueError):
                escher.grow(altered)
        self.assertEqual(escher.say_back(escher.grow(card)),card)

    def test_continuation(self):
        board = escher.grow(escher.reader(11,{'margin':.3}))
        lessons = [([1]+[0]*24,4),([0]*24+[1],7)]*12
        full, half = session(board,[dict(lessons=lessons),dict(lessons=lessons[:11])])
        tail, = session(board,[dict(saved=half['state'],lessons=lessons[11:])])
        self.assertEqual(full['state'],tail['state'])
        self.assertEqual(full['responses'],half['responses']+tail['responses'])

    def test_role_swap_and_restart(self):
        model = json.loads((HOME/'learning/reader-11.json').read_bytes())
        q = ['Draw a bird with ring eyes and star wings.',
             'Draw a bird with star eyes and ring wings.']
        a,b,c,d = read(model,q+list(map(reverse_order,q)))
        self.assertEqual((a,b),(c,d))
        self.assertIn('gold stars',a)
        self.assertIn('white ring',a)
        self.assertIn('gold rings',b)
        self.assertIn('white star',b)
        self.assertEqual(read(model,q,{'muteMotor':True}),['',''])
        self.assertEqual(read(model,q),[a,b])

    def test_recorded_collision(self):
        from pandora.escher_requests import pixels
        folder = HOME/'learning/hive'
        model = json.loads((folder/'pilot-1.json').read_bytes())
        q = json.loads((folder/'probe.json').read_bytes())['challenge']
        swapped = 'Draw a bird with sparkling eyes and circular wings.'
        vectors = [pixels(s,model['grid'],model['width']) for s in (q,swapped)]
        self.assertNotEqual(q,swapped)
        self.assertEqual(vectors[0],vectors[1])
        self.assertEqual(sum(vectors[0]),2)
        a,b = read(model,[q,swapped])
        self.assertTrue(a)
        self.assertEqual(a,b)
