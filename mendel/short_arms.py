"""One repeated mark or a near/far bit. The anchor is shared in both cases."""
import numpy as np


class ShortArms:
    def __init__(self, compiler):
        self.c = compiler
        xyz = np.asarray(compiler.board['geometry']['xyz'])
        self.centres = np.array([(xyz[a]+xyz[b])/2 for a,b,_ in compiler.board['bonds']])

    def options(self, path):
        tip = path[-1]
        return sorted((j for j in self.c.near[tip] if j not in path),
                      key=lambda j: np.linalg.norm(self.centres[tip]-self.centres[j]))

    def bits(self, arm):
        result = []
        for i in range(1,len(arm)):
            choices = self.options(arm[:i])
            result.append(int(2*choices.index(arm[i]) >= len(choices)))
        return result

    def decode(self, anchor, marks):
        # Backtrack only if an arm would terminate before all marks are consumed.
        def walk(path, rest):
            if not rest:
                return path
            choices = self.options(path)
            for j in (choices[::-1] if rest[0] else choices):
                done = walk(path+[j], rest[1:])
                if done:
                    return done
        return walk([anchor], marks)

