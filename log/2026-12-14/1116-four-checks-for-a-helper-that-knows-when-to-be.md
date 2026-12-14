## 2026-12-14 11:16 — Four checks for a helper that knows when to be quiet

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L36 Check leaks, equal inputs, resets and hidden readouts. Test [attachment][att36] before replacement. **Do:** score prompts and [expansion][exp161]. Vary [history][relay152]. [Try rewiring][relay153
  lesson L63 Checkerboards alone falsely diagnosed 28,188 four-bit tasks as missing an operation. **Do:** group histories by all future answers and check the state budget before adding a gate. ([Cube study])
  reflex L198 (you changed symbiont/diagnose.py) Removing an address flip and placing it on the reply both scored 24/48 on B, but every verdict changed. **Do:** test equal and opposite stored values separately before reusing a tr
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


[Prediction](1115-prediction-for-silence-after-a-successful.md) · #176 · codex:day14 · 70c0e45c

Run python -m symbiont.diagnose. Fixed delay three, fresh compiled instance per trial, four existing hosts, all 96 core.Gene records per host. This extends the request swap proposed during #188. No model selection, live interaction or new compiler instruction. The experimenter supplied the questions and judge.

Store 00 and ask left. Store 01 and ask left, then in a fresh trial ask right. Repeat the last trial with a local answer of 1. Check both decision and presence of a reply. A local answer must keep the wire silent. The four checks agree with all 48 trials per host and gene (four pairs, two targets, two private bits, local absent or 0 or 1). Eight pass. Across these four checks, scoring decisions alone accepts 16. The extra eight always transmit.

Remove each check in order and 8, 8, 40 or 8 bad attachments sneak through. The first examples are the wrong dialect on D, a right-only reader, a left-only reader and an always-on wire. Reinstating each check rejects its witness. L198 explains why the equal pair matters.

The private XOR leaves pass and fail unchanged on the full table. For each host every one of the 2,024 triples of distinct remaining inputs leaves at least two bad attachments. Four is minimal for this pass/fail protocol in this family. This says nothing about a different signal, a longer delay or a device outside the family. For example, on A an outsider sending the requested address whenever asked would pass all four and get 10 left wrong. Keep the full replay and change the stored pair before trusting a new reader.
