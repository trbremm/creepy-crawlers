"""Fresh name groups for the reference-change replay. Run once in the dish venv."""
from pathlib import Path
import sys
import turn

GROUPS = [tuple(s.split("/")) for s in (
    "bud/bud_tip/stalk_tip word/word_id/book_id tag/tag_key/bag_key "
    "sun/sun_ray/moon_ray marble/chalk/paint robin/lark/finch"
).split()]

if __name__ == "__main__":
    turn.collect(Path(sys.argv[1]), fresh_only=GROUPS)
