"""Exercise the running local dish. Resets its shared state to the opening scene."""
import json
import urllib.request

URL = "http://127.0.0.1:8765"
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def post(path, **data):
    req = urllib.request.Request(URL + "/" + path, json.dumps(data).encode(),
                                 {"Origin": URL, "Content-Type": "application/json"})
    with client.open(req, timeout=90) as r:
        return json.load(r)


def reset():
    return post("reset", contexts=["In the middle of the"] * 4, pulse="Once upon a")


def trial(angle):
    rest = reset()
    assert all(c["rms"] == 0 for c in rest["cells"])
    trace = []
    for t in range(5):
        state = post("step", tick=t, wires=[0, angle, 0, 0], gain=.9, fire=t == 0)
        cells = state["cells"]
        active = [i for i, c in enumerate(cells) if c["rms"] > 1e-6]
        assert active == ([] if angle is None and t >= 2 else [t % 4])
        trace.append(cells[t % 4])
    print(angle, [c["top"][0] for c in trace])
    return trace


if __name__ == "__main__":
    try:
        straight, cut, turn, again = [trial(a) for a in (0, None, 90, 0)]
        assert straight == again
        assert straight[:2] == cut[:2] == turn[:2]
        assert straight[2]["values"] != turn[2]["values"]
    finally:
        reset()
