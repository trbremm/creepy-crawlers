"""Run with python -m volumes.tensor_demo (requires PyTorch)."""

from . import artifacts as api
from .tensor_ir import BOARDS, CALL, OUT, RELAY, compile_board, decode, encode, original


def nested():
    spec = original("relay")
    nodes = spec["modules"]["wire"]["nodes"]
    nodes["delayed"] = dict(use="tail", inputs={"x": "head.out"})
    spec["modules"]["tail"] = dict(
        inputs={"x": "dip64"},
        nodes={"unit": dict(op="shelf_relay", inputs=[{"from": "@x", "delay": 1}])},
        outputs={"out": dict(type="dip64", source="unit.out")})
    return spec


def bounds(batch):
    """Unary relay trees with shared layout. Summarize children before parents."""
    import torch
    summaries = {}
    for i in reversed(range(batch.size(1))):
        rows = batch[:, i]
        assert torch.equal(rows[:, :, :2], rows[:1, :, :2].expand_as(rows[:, :, :2]))
        ops = rows[0, :, 0]
        cells = rows[:, (ops == RELAY) | (ops == CALL)]
        lag = cells[:, :, 3].clone()
        for j, (op, target) in enumerate(cells[0, :, :2].tolist()):
            lag[:, j] += 1 if op == RELAY else summaries[target][:, 0]
        times = torch.full_like(rows[:, :, 0], 10000)
        times[:, 0] = 0
        for _ in range(cells.size(1)):
            times[:, 1:1+cells.size(1)] = (times.gather(1, cells[:, :, 2]) + lag).clamp_max(10000)
        outputs = rows[:, ops == OUT]
        summaries[i] = times.gather(1, outputs[:, :, 2]) + outputs[:, :, 3]
    return summaries[0]


def response(spec):
    runner = api.FieldRunner(compile_board(spec))
    traces = {}
    for case in api.read(BOARDS / "relay.replay.json")["cases"]:
        runner.reset()
        traces[case["name"]] = [runner.step(row["inputs"]) for row in case["ticks"]]
    ticks = [next(t for t, (a, b) in enumerate(zip(traces["quiet"], traces["pulse"]))
                  if abs(a[key] - b[key]) > api.TOLERANCE) for key in traces["quiet"][0]]
    return traces, ticks


def run():
    import torch
    batch = torch.tensor(encode("relay", nested())).repeat(2, 1, 1, 1)
    batch[:, 1, 0, 3] = torch.tensor([1, 0])
    specs = [decode("relay", planes) for planes in batch.tolist()]
    api.build(specs[0])
    try:
        api.build(specs[1])
    except ValueError as exc:
        assert "extra_tick" in str(exc)
        print("Rejected edit", exc)
    else:
        raise AssertionError("Mistimed circuit passed")
    (before, a), (after, b) = map(response, specs)
    for case in before:
        for x, y in zip(before[case], after[case], strict=True):
            assert all(x[k] == y[k] for k in ("first", "second"))
    assert bounds(batch).tolist() == [a, b] == [[1, 2, 3], [1, 2, 2]]
    print("Batch", list(batch.shape), "predicted and observed", a, b)


if __name__ == "__main__":
    run()
