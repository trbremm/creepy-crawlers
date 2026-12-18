"""Run in a private terminal. No action dispatcher or model calls."""
import json
import sqlite3
import sys
from . import ACTIONS
from .local import local_path, request

HELP = """Thiago | Local suggestion only. Nothing here authorizes action.
Use opaque IDs only. Do not enter personal text or share this screen.
enable   disable   inspect   erase ALL   quit
forecast n1 c1 [two or more actions]
adaptive n2 c1 [two or more actions]  (experimental, one forecast)
choose n1 ACTION   correct n1 ACTION   forget n1
Available actions: """ + " ".join(ACTIONS)


def main():
    if len(sys.argv) != 1 or not sys.stdin.isatty() or not sys.stdout.isatty():
        print("Use a private interactive terminal. For synthetic tests run python -B -S -m thiago.bench")
        return 2
    print(HELP)
    while True:
        try:
            words = input("thiago> ").split()
            if not words:
                continue
            if words == ["quit"]:
                return 0
            if words == ["help"]:
                print(HELP)
                continue
            print(json.dumps(request(local_path(), *words), indent=2))
        except (KeyboardInterrupt, EOFError):
            return 0
        except ValueError as exc:
            print(exc)
        except (sqlite3.Error, OSError):
            print("Local store unavailable. Check your private storage.")


if __name__ == "__main__":
    sys.exit(main())
