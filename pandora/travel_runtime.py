"""One isolated inference worker. No training, language or robot services."""
import json
import sys
from .travel_school import excite, predict, FieldRunner


def infer(payload):
    brain = FieldRunner(payload["board"])
    results = []
    for row in payload["cases"]:
        packets = row["packets"]
        mode = "resume" if "state" in row else "normal"
        output = excite(brain, packets, mode, row.get("state"))
        results.append(predict(output, payload["weights"]))
    return results


if __name__ == "__main__":
    attempts = []

    def guard(event, args):
        if (event in ("subprocess.Popen", "os.system", "socket.connect", "socket.getaddrinfo")
                or event == "import" and str(args[0]).startswith(
                    ("pandora.hive","agent_shelf","spherov2","bleak"))):
            attempts.append(event)
            raise RuntimeError("Unexpected external service")

    sys.addaudithook(guard)
    result = infer(json.load(sys.stdin))
    if attempts:
        raise RuntimeError("Blocked service attempt")
    print(json.dumps(result, allow_nan=False))

