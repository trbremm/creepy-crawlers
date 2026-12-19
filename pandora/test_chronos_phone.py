"""Exercise the phone listener with a synthetic pairing cookie on loopback."""
import http.client
from threading import Thread
import unittest
from .bolt_console import serve
from .chronos_phone import interface


class Phone(unittest.TestCase):
    def test_address(self):
        for address in ['0.0.0.0/0','192.168.1.1/8','8.8.8.8/24','127.0.0.1/8']:
            with self.assertRaises(ValueError):
                interface(address)
        self.assertEqual(interface('192.168.1.9/24').network.prefixlen,24)

    def test_pair(self):
        with serve(0) as server:
            server.pair_key='fixture'
            server.cookie='fixture-cookie'
            thread=Thread(target=server.serve_forever,daemon=True)
            thread.start()
            def call(path,headers=None,body=None):
                connection=http.client.HTTPConnection(server.host,timeout=4)
                try:
                    connection.request('GET' if body is None else 'POST',path,body,headers or {})
                    response=connection.getresponse()
                    response.read()
                    return response.status,response.getheader('Set-Cookie')
                finally:
                    connection.close()
            try:
                for path in ('/state','/view?0,0','/','/pair/wrong','/phone'):
                    self.assertEqual(call(path)[0],403)
                status,cookie=call('/pair/fixture')
                self.assertEqual(status,303)
                signed={'Cookie':cookie.split(';')[0]}
                self.assertEqual(call('/state',signed)[0],200)
                self.assertEqual(call('/phone',signed)[0],404)
                headers={'Origin':'http://'+server.host,'X-Chronos':server.token}
                self.assertEqual(call('/action',headers,'yin:level=130')[0],403)
                self.assertEqual(call('/action',signed,'yin:level=130')[0],403)
                self.assertEqual(call('/action',signed|headers,'yin:level=130')[0],200)
                self.assertEqual(server.session.snapshot()['yin']['level'],130)
            finally:
                server.shutdown()
                thread.join(3)
