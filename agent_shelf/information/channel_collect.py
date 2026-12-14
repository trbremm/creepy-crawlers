"""Run once with agent_shelf/dish/.venv/Scripts/python.exe."""
from pathlib import Path
import sys
import turn

GROUPS = [tuple(s.split("/")) for s in (
    "seed/seed_tip/root_tip note/note_id/page_id key/key_tag/box_tag ink/ink_pad/pen_pad"
).split()]

if __name__ == "__main__":
    turn.collect(Path(sys.argv[1]), fresh_only=GROUPS)
