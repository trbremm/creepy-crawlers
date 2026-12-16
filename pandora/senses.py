"""Reversible cuts at the brain input only. Physical telemetry stays intact."""
GROUPS={
    'north':('Compass',('north',)),
    'orientation':('Orientation',('attitude','quaternion')),
    'gyro':('Gyroscope',('gyroscope','gyro_max')),
    'odometry':('Odometry',('velocity','speed','acceleration','position')),
    'accel':('Accelerometer',('accelerometer','accel_one')),
    'light':('Light',()),
    'impact':('Impact',('collision',)),
    'ir':('Infrared',('ir','message')),
    'power':('Battery',('voltage','battery','charger')),
    'feedback':('Motor feedback',('applied_roll','applied_wheels')),
    'display':('Light feedback',('applied_leds','applied_matrix','applied_ir')),
    'rings':('Ring readout',()),
}


def mask(sample,off,last_light=None):
    if not off:return sample
    hidden={port for group in off for port in GROUPS[group][1]}
    result=dict(sample,ports={k:v for k,v in sample['ports'].items() if k not in hidden})
    if 'rings' in off:result['muteRings']=True
    # The field also reads velocity directly for habituation, outside the port map.
    if 'odometry' in off:
        result.update(velocity=[0,0],acceleration=[0,0])
        result.pop('position',None)
    if 'light' in off:
        result['light']=0 if last_light is None else last_light
    return result

