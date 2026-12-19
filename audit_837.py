"""Board #837. Reverse a convention independently from the lookup table."""
import json
import subprocess

from pandora import seebug_trend as s
from pandora.bug_consequence import FILES


def batch(state, rows, reverse):
    """Same worker calls, batched to avoid per-question pipe latency."""
    board = s.dna.grow(state["gene"])
    data = dict(board=board, state=dict(state, gene=board["gene"]),
                practice=[[stream, cue, s.targets(stream, cue, reverse)[0]] for stream, cue in rows],
                exams=[[[stream, s.targets(stream, "KM", reverse)] for stream in s.challenge(k, d)]
                       for k, d in ((32502, 21), (33278, 27))])
    src = """
    import {readFileSync} from "node:fs"
    import net from "node:net"
    import {selective} from "./volumes/selective.mjs"
    globalThis.fetch=net.Socket.prototype.connect=()=>{throw Error("offline")}
    const q=JSON.parse(readFileSync(0,"utf8"))
    const brain=selective(q.board,q.state)
    const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
    const mask=[],rewards=[],changes=[]
    for(const [stream,cue,target] of q.practice){
      brain.reset()
      stream.forEach(brain.observe)
      const bit=Number(same(brain.attempt(cue),target))
      const event=brain.outcome(bit)
      mask.push(event.active)
      rewards.push(bit)
      if(event.before!==event.active) changes.push(mask.length-1)
    }
    const end=brain.save()
    const grades=q.exams.map(exam=>{
      const pupil=selective(q.board,structuredClone(end))
      const count=[0,0]
      for(const [stream,targets] of exam){
        pupil.reset()
        stream.forEach(pupil.observe)
        ;["K","M"].forEach((cue,i)=>{count[i]+=Number(same(pupil.associate(cue),targets[i]))})
      }
      return count
    })
    console.log(JSON.stringify([end,changes,mask,rewards,grades]))
    """
    cmd = ["node", "--permission", *["--allow-fs-read="+f for f in FILES], "--input-type=module", "-e", src]
    return json.loads(subprocess.check_output(cmd, input=json.dumps(data, allow_nan=False).encode(), timeout=120))


law = json.loads((s.ROOT / "law.json").read_bytes())
shift = json.loads((s.ROOT / "transitions/law.json").read_bytes())
# For the unpriced table the gate reads gain > 0. Check the whole
# table, including states a finite history might never reach.
other = s.reindex(law, "reverse")
print("fixed sign differences", [(i, law["gain"][i], law["samples"][i])
                                 for i, g in enumerate(other["gain"])
                                 if (g > 0) != (law["gain"][i] > 0)])
archive = json.loads((s.ROOT / "comparison.json").read_bytes())
arms = ("trend", "reverse", "pooled")
for name, reports in archive.items():
    for key in ("prior", "unseen", "caps", "changes", "rewards"):
        assert all(reports[a][key] == reports["trend"][key] for a in arms)
print("matched stored totals", list(archive))
seed, stream, _ = s.CASES["weak"]
rows = list(s.practice(stream, 2048))
for label, table, at in (("fixed", law, None), ("opposite", law, 0), ("changing-school", shift, None)):
    print(label, "reversing changes table", s.reindex(table, "reverse") != table)
    for arm in arms:
        start = s.start(seed, table, arm)
        end, changes, mask, rewards, score = batch(start, rows, at is None)
        if label == "fixed":
            ref = archive["weak"][arm]
            assert score == [ref["prior"], ref["unseen"]]
            assert [sum(rewards), len(changes), sum(mask)] == [ref[k] for k in ("rewards", "changes", "caps")]
        if arm == "trend":
            baseline = mask, rewards, end["reader"]
        print(arm, [sum(x) for x in score], "transitions", len(changes),
              "different gates", sum(a != b for a, b in zip(mask, baseline[0], strict=True)),
              "different rewards", sum(a != b for a, b in zip(rewards, baseline[1], strict=True)),
              "same reader", baseline[2] == end["reader"], flush=True)
