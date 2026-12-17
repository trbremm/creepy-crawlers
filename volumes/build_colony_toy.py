"""Refresh measurements in the current Argiope instrument through Pandora."""
import json
from pathlib import Path

here = Path(__file__).parent
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pandora.ship import refresh_data
lines = json.loads((here/"results/genome_transcripts.json").read_text())["lines"]
locus = next(line["locus"] for line in lines if line["seed"] == 29)
assert locus == [11,10,34,35,36], "Check the splice labels"
refresh_data("volume/colonies.html", {"locus": json.dumps(locus)})
