"""Build a self-contained offline copy with no project imports beyond intake."""
from pathlib import Path
import sys
import zipfile


def build(path):
    here = Path(__file__).parent
    with zipfile.ZipFile(path, "x", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("__main__.py", "from ouroboros.feed import main\nmain()\n")
        z.writestr("ouroboros/__init__.py", "")
        for name in ("feed.py","intake.py"):
            z.write(here/name,"ouroboros/"+name)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
