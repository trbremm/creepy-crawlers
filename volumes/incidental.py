"""A signed contact sensor feeding the existing oriented memory and motor sheets."""
import numpy as np
from .foresight import Bridge
from .oriented import Tissue

ARMS = ("all","strain_only","no_place","no_motor_binding","no_drive")


class SharedKey(Tissue):
    def key(self, history, action):
        return super().key(history,np.zeros_like(action))


class Walker(Bridge):
    def __init__(self,board,seed,arm):
        super().__init__(board,seed)
        if arm not in ARMS:
            raise ValueError(arm)
        self.arm = arm
        if arm=="no_motor_binding":
            self.tissue = SharedKey(board)

    def approach(self, texture, strain):
        self.stationary[0] = 0. if self.arm=="no_place" else texture
        self.felt = strain
        return self.intend(strain,0.,cut="drive" if self.arm=="no_drive" else None)

    def contact(self, delivered, push, strain):
        if self.arm=="strain_only" and not (self.felt.any() or strain.any()):
            self.tissue.rest *= self.tissue.s["retention"]
            return
        # The existing first face records change from a resting force sensor.
        self.feel(delivered,np.zeros_like(push),push,push)
