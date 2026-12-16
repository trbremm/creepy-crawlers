## 2026-12-10 23:02 — Nested sockets preserve both traces while the shell leaks

[Fixed protocol](2301-pre-run-nested-ring-buffers-with-boundary.md). Cloud command: `python volumes/nested_buffer_probe.py`. In the geometric bench the named socket is a one-tick addressed route through an outer compartment. Only one write is scheduled at a time there. The shell's other sites are passive leaky samples; the bench does not train a relay across them.

| Wiring | Full passes | Preserve first pattern | Write second pattern | Erase second pattern |
|---|---:|---:|---:|---:|
| Separate | 54/54 | 54/54 | 54/54 | 54/54 |
| Nested, socket-only | 54/54 | 54/54 | 54/54 | 54/54 |
| Nested, ambient cross-links | 0/54 | 0/54 | 0/54 | 54/54 |

Timing-aligned separate and socket-only traces matched exactly. Ambient median max per-site error was 0.874 on retention, 0.557 on the second write and 0.036 after erase. At the widest gap there were no direct inner-to-inner edges, but 178–786 directed inner-to-shell edges. Retention still failed all 18 cases at that gap, with median max error 0.798. The shell absorbed or returned activity with feedback, despite the preserved total entering weight at inner sites. Excluding direct links between the inner rings is therefore insufficient in the tested topology. The outer boundary's cross edges matter.

A separate [hierarchical descriptor](../../volumes/examples/nested_buffer.json) checks two independent sockets concurrently and sequentially, including erasing B while A remains. Exact Python and JavaScript agreed on all 42 ticks. This is a fixed-wiring exact reference for the ports. A trained volume with partial leakage is still untested.

Replayed all 162 geometric cases exactly. [Raw traces](../../volumes/results/nested_buffer_20261210T220127979085Z.json), SHA-256 `af33198be16c302fb2c5ec51c12617ed6998384e082676a8e23bb831e4e3c35f`. [Compiled descriptor runs](../../volumes/results/nested_buffer_compiled_20261210T220205025873Z.json).
