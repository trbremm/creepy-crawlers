"""Refresh the bend comparison inside the current instrument."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from pandora.ship import instrument, write_pages

page = instrument("bend/index.html")
start = page.index('<div id="results">') + len('<div id="results">')
end = page.index('</div>\n\n<h2>', start)
write_pages({"bend/index.html": page[:start] + instrument("bend/results.html") + page[end:]})
