"""Ask the same questions after each proposed deletion, before retuning."""
import numpy as np
from .sleep_cycle import Sleeper


def spare(source, questions, keep):
    # The answer lost by deleting i is outer(questions[:,i], source[i]).
    # Track the sum already lost. Evaluate each candidate's change in
    # squared error without materializing a contact x site x site array.
    if not 0 < keep <= len(source):
        raise ValueError("Invalid contact budget")
    alive = np.ones(len(source),dtype=bool)
    missing = np.zeros((len(questions),source.shape[1]))
    cost = (questions**2).sum(axis=0)*(source**2).sum(axis=1)
    for _ in range(len(source)-keep):
        cross = np.einsum("ij,ij->i",questions.T @ missing,source)
        change = cost+2*cross
        change[~alive] = np.inf
        index = change.argmin()
        missing += np.outer(questions[:,index],source[index])
        alive[index] = False
    return np.flatnonzero(alive)


class QuestionSleeper(Sleeper):
    def begin(self,arm):
        if self.law.get("selector")!="least-answer-change":
            raise ValueError("Missing genome rule")
        self.control = arm
        super().begin("full" if arm in ("questions","shift") else arm)

    def select(self,source,arm):
        if self.control not in ("questions","shift"):
            return super().select(source,arm)
        questions = source.T/np.maximum(np.linalg.norm(source,axis=0)[:,None],1e-12)
        if self.control=="shift":
            questions = np.roll(questions,1,axis=1)
        return spare(source,questions,self.law["keep"])
