"""T1 adapter checks. No Bluetooth calls."""
import unittest
from unittest.mock import Mock, patch
from .whole_ports import packet,lamps,pixel,wheels,transmit
from .curious_t1 import Gate
from pandora.whole import whole,worker,samples,TRACE,json,planar


class Whole(unittest.TestCase):
    def test_event_inputs(self):
        r=json.loads(TRACE.read_text().splitlines()[2])['raw']
        collision=dict(acceleration_x=1,acceleration_y=2,acceleration_z=3,x_axis=True,y_axis=False,
                       power_x=10,power_y=15,power_z=20,speed=100)
        event=[dict(event=name,value=value) for name,value in [('collision_detected',collision),
            ('gyro_max',5),('magnetometer_north_yaw',40),('robot_to_robot_infrared_message_received',32)]]
        args=(0,r,planar(r['locator']),None,{},None)
        s=packet(*args,event,{})
        self.assertNotIn('north',packet(*args,[],{})['ports'])
        self.assertEqual(s['ports']['gyro_max'],[1,0,1,0,0,0])
        self.assertEqual(s['ports']['north'],[40])
        self.assertEqual(s['ports']['message'],[32])
        self.assertEqual(len(s['ports']['collision']),9)

    def test_dispatch(self):
        toy=Mock()
        toy.LEDs=list(range(6))
        a=dict(wheels=[-8,10],brake=[0],ir=[4,1,0,0,0],front=[3,4,5],back=[6,7,8],matrix=[4,4,3,7,9])
        self.assertEqual(wheels(toy,a)['applied_wheels'],[-8,10])
        toy.set_raw_motors.assert_called_once_with(2,8,1,10)
        wheels(toy,dict(a,brake=[1]))
        toy.set_raw_motors.assert_called_with(0,0,0,0)
        lamps(toy,a)
        toy.multi_led_control.set_leds.assert_called_once()
        pixel(toy,a)
        toy.set_compressed_frame_player_pixel.assert_called_once_with(*a['matrix'])
        with patch("sphero.prism_ir.request") as request:
            self.assertEqual(transmit(toy,a),dict(applied_ir=[0,1,0,0,0]))
            request.assert_called_once_with(toy,42,[0,1,0,0,0])
        with self.assertRaises(ValueError):wheels(toy,dict(a,wheels=[21,0]))

    def test_independent_readouts(self):
        board=whole.grow(whole.write())
        results=worker([dict(board=board,samples=samples(),cut={'effector':k}) for k in whole.OUTPUTS])
        for k,r in zip(whole.OUTPUTS,results):
            self.assertTrue(all(not any(s['actions'][k]) for s in r['rows']))
        gate=Gate()
        self.assertEqual(gate.apply(samples()[0],0,results[0]['rows'][0])['speed'],0)

    def test_invalid_card(self):
        with self.assertRaises(ValueError):whole.grow(dict(whole.write(),light_goal=1))
        with self.assertRaises(ValueError):whole.grow(dict(whole.write(),expression_gain=float('nan')))

