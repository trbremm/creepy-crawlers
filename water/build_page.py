"""Refresh measurements in the current Argiope instrument through Pandora."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pandora.ship import refresh_data
summary = Path(__file__).parent/"results/summary.json"
refresh_data("water/index.html", {"summary": summary.read_text(encoding="utf8").strip()})
