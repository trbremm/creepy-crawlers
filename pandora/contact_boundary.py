"""An unseen edit and a long interval of complete rest."""
import json
from .contact_lab import LAB, SEEDS, codes, read, cases, score, partition


def challenge(seed):
    saved=json.loads((LAB/f"{seed}-grid-pupil.json").read_bytes())
    def evaluate(rows,gaps):
        aligned=[dict(e,observations=[2*e["start"],*e["observations"][1:]]) for e in rows]
        patterns=codes(saved["gene"],aligned,seed+10000)
        return score(rows,read(saved,[dict(load=v,gaps=gaps) for v in patterns]))
    return dict(long=evaluate(partition(seed)[1],[127,257]),deep=evaluate(cases(3),[0]*3))


if __name__=="__main__":
    print(json.dumps({s:challenge(s) for s in SEEDS},indent=2))
