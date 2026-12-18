"""Run python -B -m ouroboros.adaptive with the same prerequisites as ouroboros.river."""
from pathlib import Path
import tempfile
from .river import study

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        study(Path(folder), "adaptive.mjs")
