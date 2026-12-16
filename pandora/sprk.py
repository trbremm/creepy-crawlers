"""Loopback SPRK+ observation. Keep the BLE SDK in the hardware environment."""
import json
import subprocess
import sys
from types import SimpleNamespace

from .workbench import ROOT, _bluetooth as busy


def respond(handler, data):
    if not isinstance(data, dict) or set(data) not in (set(), {"address"}):
        return handler.send_error(400)
    address = data.get("address", "")
    if data and (not isinstance(address, str) or not address or len(address) > 80 or "\0" in address):
        return handler.send_error(400)
    if not busy.acquire(False):
        return handler.send_error(409)
    try:
        python = ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        cmd = [str(python if python.exists() else sys.executable), "-X", "utf8", "-m", "pandora.sprk", address]
        handler.send_response(200)
        handler.send_header("Content-Type", "application/x-ndjson")
        handler.send_header("Cache-Control", "no-store")
        handler.end_headers()
        with subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE) as process:
            timer = threading.Timer(30, process.kill)
            timer.start()
            try:
                for line in process.stdout:
                    handler.wfile.write(line)
                if process.wait():
                    handler.wfile.write(b'{"error":"Bluetooth session interrupted. Wake the ball and retry."}\n')
            finally:
                timer.cancel()
                if process.poll() is None:
                    process.kill()
    finally:
        busy.release()


def observe(toys, address):
    from sphero.hardware import SENSORS, connected, emit, run_body
    if not address:
        emit(sys.stdout, dict(devices=[dict(name=t.name, address=t.address) for t in toys]))
        return
    matches = [t for t in toys if t.address == address]
    if len(matches) != 1:
        emit(sys.stdout, dict(error="Selected SPRK+ unavailable. Scan again."))
        return
    toy = matches[0]
    emit(sys.stdout, dict(event="session", format=1, mode="observe", model=toy.toy_type.display_name,
                          name=toy.name, address=address, sensors=SENSORS, period_ms=100, seconds=5))
    args = SimpleNamespace(mode="observe", heading_zero=0, seconds=5)
    from .yang import BODY, session
    if toy.name == BODY:
        with session(address) as sense:
            run_body(connected(toy), args, sys.stdout, None, observe_sample=sense)
    else:
        run_body(connected(toy), args, sys.stdout, None)
    emit(sys.stdout, dict(event="finished"))


if __name__ == "__main__":
    try:
        from spherov2 import scanner
        from spherov2.toy.sprk2 import Sprk2
        observe(scanner.find_toys(toy_types=(Sprk2,)), sys.argv[1])
    except ImportError:
        print(json.dumps(dict(error="Install sphero/requirements-hardware.txt in .venv.")))
    except Exception as exc:
        print(json.dumps(dict(error=f"{type(exc).__name__}. Check Bluetooth, wake the ball and close Sphero Edu.")))
