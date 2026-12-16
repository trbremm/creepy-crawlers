"""IR packet boundaries, without Bluetooth."""
import unittest
from unittest.mock import patch
from .prism_ir import decode, receptors, send
from .whole_stream import infrared
from .whole_ports import transmit


class Infrared(unittest.TestCase):
    def test_silence_and_zero(self):
        self.assertEqual(receptors(decode(bytes([255]*4))),{"ir":[0]*4})
        for i,j in enumerate((3,2,0,1)):
            data = bytearray([255]*4)
            data[j] = 0
            flags = [0]*4
            flags[i] = 1
            self.assertEqual(receptors(decode(data)),dict(ir=flags,message=[0]))
        self.assertEqual(receptors(decode(bytes([2,255,255,1]))),dict(ir=[1,0,1,0]))
        for data in (b"",bytes([16]*4)):
            with self.assertRaises(ValueError):
                decode(data)

    @patch("sphero.prism_ir.request")
    def test_stream(self,request):
        request.return_value=bytes([255,0,255,0])
        self.assertEqual(infrared(None),dict(front_left=1,front_right=0,
                                             back_left=0,back_right=1,message=0))

    @patch("sphero.prism_ir.request")
    def test_feedback(self,request):
        self.assertEqual(transmit(None,dict(ir=[200,0,0,0,0])),{})
        request.assert_not_called()
        self.assertEqual(send(None,[255,1,0,1,0]),[7,1,0,1,0])
        request.assert_called_once_with(None,42,[7,1,0,1,0])
        request.side_effect=RuntimeError("rejected")
        with self.assertRaises(RuntimeError):
            transmit(None,dict(ir=[0,1,0,0,0]))
        with self.assertRaises(ValueError):
            send(None,[256,1,1,0,0])
