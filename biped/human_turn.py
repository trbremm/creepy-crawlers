"""Geometric reference for a human's signed wish to turn toward a goal.

The cue port is a head-frame ray (+x forward, +y left, +z up) or None for
missing sight. The reaction is expressed in the pelvis frame and is
dimensionless. This module reads no world pose and issues no joint commands.
"""
from dataclasses import dataclass
from math import atan2, cos, isfinite, pi, sin


@dataclass(frozen=True)
class TurnWish:
    bearing_rad: float | None
    lateral_wish: float


def head_to_pelvis(ray, angles):
    """Transport a head vector using the human XML's named hinge angles (rad)."""
    x, y, z = ray
    # Each chain segment has successive pitch, roll, yaw hinges. Apply
    # their rotations to a vector from the innermost child back out.
    for segment in ("neck", "spine_upper", "spine_lower"):
        yaw = angles[f"{segment}_yaw"]
        x, y = cos(yaw) * x - sin(yaw) * y, sin(yaw) * x + cos(yaw) * y
        roll = angles[f"{segment}_roll"]
        y, z = cos(roll) * y - sin(roll) * z, sin(roll) * y + cos(roll) * z
        pitch = angles[f"{segment}_pitch"]
        x, z = cos(pitch) * x + sin(pitch) * z, -sin(pitch) * x + cos(pitch) * z
    return x, y, z


def turn_wish(pelvis_ray, need):
    """Reference reaction for the forward half-plane, with need in [0, 1].

    The ray may have any positive scale. No cue, an invalid ray or a goal
    outside the forward half-plane yields a missing bearing and zero wish.
    """
    if not 0 <= need <= 1:
        raise ValueError("need must be in [0, 1]")
    if pelvis_ray is None:
        return TurnWish(None, 0.0)
    x, y, z = pelvis_ray
    if x <= 0 or not all(isfinite(component) for component in (x, y, z)):
        return TurnWish(None, 0.0)
    bearing = atan2(y, x)
    return TurnWish(bearing, need * sin(bearing))


def sense_turn(head_ray, joint_angles, need):
    """Read the same reaction through the articulated human proprioceptive port."""
    pelvis_ray = None if head_ray is None else head_to_pelvis(head_ray, joint_angles)
    return turn_wish(pelvis_ray, need)


def diagnostic_desired_heading_rad(world_heading_rad, wish, correction_limit_rad):
    """Translate the reference wish to the core's absolute world-heading port.

    The caller supplies the diagnostic world heading. Call only when opting
    in to this reference adapter. A neutral wish requests the current heading.
    """
    if not isfinite(world_heading_rad) or not 0 <= correction_limit_rad <= pi:
        raise ValueError("expected finite heading and correction limit in [0, pi]")
    target = world_heading_rad + correction_limit_rad * wish.lateral_wish
    return (target + pi) % (2 * pi) - pi
