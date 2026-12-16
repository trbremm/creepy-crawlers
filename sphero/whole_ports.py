"""Units, presence and output transport. No movement policy."""
import math
from . import hardware as hw

def values(d,keys):
    return [d[k] for k in keys]


def packet(t,raw,origin,previous,power,ir,events,feedback):
    if origin is None:
        velocity=hw.planar(raw['velocity'])
        acceleration=([0.,0.] if previous is None else
                      [(a-b)/(t-previous['t']) for a,b in zip(velocity,previous['velocity'])])
        s=dict(t=t,velocity=velocity,acceleration=acceleration,command=hw.STOP)
    else:
        s=hw.observation(t,raw,origin,previous,hw.STOP)
    s['light']=raw['ambient_light']['ambient_light']
    p={k:s[k] for k in ['position','velocity','acceleration'] if k in s}
    p['speed']=[math.hypot(*s['velocity'])]
    for name,keys in [('attitude',['pitch','roll','yaw']),('accelerometer','xyz'),
                      ('accel_one',['accel_one']),('quaternion','xyzw'),('gyroscope','xyz')]:
        if name in raw:p[name]=values(raw[name],keys)
    if power.get('voltage') is not None:p['voltage']=[power['voltage']]
    for name,key,states in [('battery','state',['OK','LOW','CRITICAL']),
                            ('charger','charger',['NOT_CHARGING','CHARGING','CHARGED'])]:
        if power.get(key) in states:p[name]=[int(power[key]==k) for k in states]
    if ir is not None:p['ir']=values(ir,['front_left','front_right','back_left','back_right'])
    if ir is not None and 'message' in ir:p['message']=[ir['message']]
    for e in events:
        k,v=e['event'],e['value']
        if k=='collision_detected':
            if 'undecoded' in v:raise RuntimeError('unreadable collision notification')
            p['collision']=[float(x) for x in values(v,['acceleration_x','acceleration_y','acceleration_z',
              'x_axis','y_axis','power_x','power_y','power_z','speed'])]
        elif k=='gyro_max':p['gyro_max']=[(v>>j)&1 for j in range(6)]
        elif k=='magnetometer_north_yaw':p['north']=[v%360]
        elif k=='robot_to_robot_infrared_message_received':p['message']=[v]
    if previous is None:p.pop('acceleration')
    p.update(feedback)
    return dict(s,ports=p)


def integers(a,limits):
    if len(a)!=len(limits) or any(type(v)!=int or not lo<=v<=hi for v,(lo,hi) in zip(a,limits)):
        raise ValueError('invalid effector')
    return a


def lamps(toy,a):
    rgb=integers(a['front']+a['back'],[(0,32)]*6)
    toy.multi_led_control.set_leds(dict(zip(toy.LEDs,rgb)))
    return {'applied_leds':rgb}


def pixel(toy,a):
    p=integers(a['matrix'],[(0,7)]*2+[(0,32)]*3)
    toy.set_compressed_frame_player_pixel(*p)
    return {'applied_matrix':p}


def transmit(toy,a):
    from .prism_ir import send
    fields=send(toy,a['ir'])
    return {} if fields is None else {'applied_ir':fields}


def wheels(toy,a):
    left,right=integers(a['wheels'],[(-20,20)]*2)
    if a['brake'][0]:left=right=0
    hw.send_pair(toy,dict(left=left,right=right))
    return {'applied_wheels':[left,right]}

