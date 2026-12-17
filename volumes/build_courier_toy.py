"""Refresh measurements in the current Argiope instrument through Pandora."""
from pathlib import Path
import json

root = Path(__file__).parent
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pandora.ship import refresh_data
data = json.loads((root/"results/genome_couriers.json").read_text())
refresh_data("volume/couriers.html", {"table": json.dumps(data["table"]),
                                      "genes": json.dumps(data["lines"][0]["g"])})
