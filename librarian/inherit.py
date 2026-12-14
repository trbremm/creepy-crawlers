"""An experience-only child reconstructs choices from the interventions and outcomes."""
import json
from .grow import HERE, BASE, binary, join, phenotype, paths, save, order, consumer
from .test import sg, load, shifted, qualify, score
from .addresses import develop, compile_controller


def child(history, shift):
    bank,_ = binary()
    # The teacher supplies feature ports and the order of experiments, no scores.
    observations = []
    for _,_,traces,signals,_ in history["first"]:
        observations.append((signals,any(len(t[0][2])<4 for t in traces)))
    change = sg.observe_gate(observations)
    split = sg.extract("0110","ab")
    attempts = history["attempts"]
    totals = [sum(len(t[-1][2])==1 for _,_,logs in tests for t in logs)
              for _,_,tests in attempts]
    # Rotate assignment of whole outcome blocks. Same episodes and cost.
    returns = totals[shift:]+totals[:shift]
    best = returns.index(max(returns))
    return dict(basis=BASE,tree=join(split["tree"],change["tree"]),link=bank[best][0])


def main():
    history = json.loads((HERE/"school.json").read_text())
    m = load()
    gates = consumer()
    lib = json.loads((HERE/"library.json").read_text())
    banks = {k:[qualify(lib["cells"][str(n)],n)[0] for n in group]
             for k,group in lib["groups"].items()}
    report = {}
    anchor = None
    for name,shift in [("experience",0),("shuffled",1)]:
        c = child(history,shift)
        useful = phenotype(c["tree"],"abcd")[0]
        link = phenotype(c["link"],"ab")[0]
        if not shift:
            assert c["link"]==m["link"] and c["tree"]==m["tree"]
        wins = 0
        for key,cols in shifted(banks):
            idx = order(cols,useful,link)
            if anchor is None:
                anchor = idx
            wins+=sum(score(paths(cols,idx,gates)))
        report[name]=[c,wins]
    report["one_saved_order"] = sum(sum(score(paths(cols,anchor,gates))) for _,cols in shifted(banks))
    report["anchor"] = anchor
    # Acquire the inherited link from a self shelf, then use its reconstructed tree.
    source = json.loads((HERE/"results.json").read_text())["recursive"]["examples"]["1"]
    (_,cols,_,baseline),idx,trace = source
    assert len(baseline[0][-1][2])>1
    assert paths(cols,idx,gates)[0][-1][2]==(0,)
    table = "".join(str(cols[i][0]) for i in (0,2,3,4))
    part = sg.extract(table,"ab")
    choose,_ = compile_controller(develop(dict(m,link=part["tree"])))
    count = cut = 0
    # New words, same combinatorial family with different locations of the pulses.
    for bg in (37,197):
        from .test import temporal
        bank = [qualify(temporal(bg^mask),bg^mask)[0] for mask in (0,192,32,1)]
        for offset in range(8):
            cols = list(zip(*bank))
            cols = cols[offset:]+cols[:offset]
            head = choose(cols)
            indices = head+[i for i in range(8) if i not in head]
            cut += sum(score(paths(cols,order(cols,useful),gates)))
            count += sum(score(paths(cols,indices,gates)))
    report["self"]=dict(part=part,correct=count,removed=cut,targets=64)
    save(HERE/"inherit.json",report)
    print(report)


if __name__=="__main__":
    main()
