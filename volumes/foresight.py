"""Two temporal faces of Frankenbolt's existing oriented tissue on a paired motor port."""
import numpy as np
from .oriented import Tissue


class Bridge:
    def __init__(self, board, seed):
        self.tissue = t = Tissue(board)
        self.rng = np.random.default_rng(seed)
        # Both motor sheets inherit the same lateral geometry.
        xyz = np.asarray(board["volume"]["geometry"]["xyz"])
        delta = xyz[:, None] - xyz[None, :]
        links = np.exp(-np.sum(delta**2, axis=-1) / .32)
        self.links = links / links.sum(axis=1, keepdims=True)
        self.motors = t.drive * np.array([[-1., 0.], [1., 0.]])
        self.stationary = np.zeros((t.s["fingers"], 2))

    def intend(self, deficits, reach, cut=None):
        t = self.tissue
        # Probe both motor copies at rest. Each contact carries a signed
        # projection of the two deficits onto its own receptor axis.
        fields = []
        for motor in self.motors:
            key = t.key(self.stationary, motor)
            even, odd = np.einsum("i,kij->kj", key, t.rest)
            # An arrival-only query leaves the later face unprojected.
            fields.append([even + odd, np.zeros_like(even) if cut == "arrival" else even - odd])
        faces = np.array(fields)
        if cut == "memory":
            faces.fill(0)
        drive = t.axis @ np.asarray(deficits)
        if cut == "drive":
            drive.fill(0)
        # Contact coincidence and local recurrent competition. Both sheets
        # get the same law. Only the motor projection has opposite signs.
        pressure = (faces[:, 0] + reach * faces[:, 1]) * drive
        activity = self.rng.normal(0, .35, pressure.shape)
        start = activity.copy()
        for _ in range(6):
            spread = activity @ self.links.T
            activity = np.tanh(pressure + .55 * spread - .4 * spread[::-1])
        request = activity.mean(axis=1) @ self.motors
        if cut == "motor":
            request.fill(0)
        return dict(request=request.tolist(), initial=start.mean(axis=1).tolist(),
                    activity=activity.mean(axis=1).tolist(),
                    recall=(faces @ t.axis * (2 / len(drive))).tolist())

    def feel(self, delivered, before, immediate, later):
        # The target is a pair of felt changes. No grading or unchosen
        # outcomes cross the body boundary.
        motor = self.motors[int(delivered > 0)]
        self.tissue.write(self.stationary, [motor],
                          [[before - immediate, immediate - later]])
