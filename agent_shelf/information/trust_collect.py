"""Collect held-out names once with the local dish interpreter."""
from pathlib import Path
import sys
import turn

GROUPS = [tuple(s.split("/")) for s in (
    "twig/twig_end/vine_end lake/lake_id/pond_id pear/pear_tree/plum_tree "
    "rope/rope_tip/wire_tip map/map_key/grid_key dock/dock_no/bay_no "
    "fog/fog_bank/river_bank lamp/lamp_post/gate_post "
    "raincoat/rain/rainfall barley/oats/rye glass/steel/clay coral/shell/sand"
).split()]

if __name__ == "__main__":
    turn.collect(Path(sys.argv[1]), fresh_only=GROUPS)
