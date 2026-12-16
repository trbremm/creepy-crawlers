"""BOLT secondary processor IR transport. Never calls a motion command."""
from .whole_ports import integers

ORDER = ("front_left", "front_right", "back_left", "back_right")


def request(toy, command, data=None):
    from spherov2.commands.sensor import Sensor
    from spherov2.controls.v2 import Processors
    from spherov2.toy.bolt import BOLT
    if not isinstance(toy, BOLT):
        raise TypeError("Native IR requires a BOLT")
    reply = toy._execute(Sensor._encode(toy, command, Processors.SECONDARY, data))
    reply.check_error()
    return bytes(reply.data)


def decode(raw):
    # Big endian uint32. Least significant byte is front left.
    if len(raw) != 4 or any(v > 15 and v != 255 for v in raw):
        raise ValueError("Invalid BOLT IR registers")
    bl, br, fr, fl = raw
    return dict(zip(ORDER, (fl, fr, bl, br)))


def receptors(registers):
    codes = [registers[k] for k in ORDER]
    present = {v for v in codes if v != 255}
    ports = dict(ir=[int(v != 255) for v in codes])
    # A single scalar port cannot disambiguate simultaneous distinct codes.
    if len(present) == 1:
        ports["message"] = [present.pop()]
    return ports


def read(toy):
    return decode(request(toy, 34))


def encode(action):
    value, *strengths = integers(action, [(0,255)]+[(0,1)]*4)
    return [value >> 5, *strengths]


def send(toy, action):
    fields = encode(action)
    if not any(fields[1:]):
        return None
    request(toy, 42, fields)
    return fields
