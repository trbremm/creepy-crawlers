"""Specific serializations of the same stable Yang volume state."""

PASSIVE = "1647c7cfd526eec9c74076cf3f38500d5413e525f2bf94107712fee84f8672dd"
ROLL = "4dcf64107e7bf1a80b69ab1360c240e083d1cbf1a233440612e34e98a5172098"
LINK = "9ba763276bdd5d9fa926ab21adb353eda02de374758176124a002ea4905f4172"


HOST = "498ee0b27318113426dad1079f6309796d55f74e62c8cfa9e025e1cf6133c296"


def compatible(old, new):
    return (old, new) in {(LINK, HOST), (ROLL, HOST), (PASSIVE, HOST), (PASSIVE, ROLL), (ROLL, LINK), (PASSIVE, LINK)}
