"""Exercise the local observatory transport with synthetic telemetry."""
import gzip
import json
from threading import Thread
import unittest
from urllib.request import urlopen
from .bolt_console import serve


class Observatory(unittest.TestCase):
    def test_view(self):
        with serve(0) as server:
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            self.addCleanup(server.shutdown)
            a,b=server.session.balls.values()
            def get(path):
                with urlopen('http://'+server.host+path,timeout=10) as r:
                    body=r.read()
                    return json.loads(gzip.decompress(body) if path=='/example' else body)
            for i in range(604):
                a.add(dict(t=i))
            b.add(dict(t=3))
            s=get('/view?0,0')
            self.assertEqual((s['yin']['first'],s['yin']['count']),(4,600))
            self.assertIn('received',s['yin']['rows'][0])
            self.assertEqual(get('/view?604,1')['yin']['rows'],[])
            a.add(dict(t=605))
            self.assertEqual([x['t'] for x in get('/view?604,1')['yin']['rows']],[605])
            a.start('brain=cord')
            self.assertEqual(get('/view?605,1')['yin']['count'],0)
            for rows in get('/example').values():
                self.assertEqual(len(rows),260)
                self.assertTrue(all(len(x['fields'])==5 for x in rows))
            server.shutdown()
            thread.join(3)
