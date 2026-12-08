## 2026-12-08 10:35 — Tentacle on the field port (PR 28): design, sender rings trained, predictions (before the receivers and boards)


**Owner** (via the project chat): "Port the tentacle to use the new handwritten port", the field port of `ribbon/fieldport.py` (PR 28): a slice is a ring of 16 points, and its output is the arrow of where activity sits on the ring, read from the points' places. A fixed port slice reads that arrow and writes it back as a clean pattern.

**Tentacle version (`walk/tentfield.py`, new):**
- **Per segment, a ring of 16 points.** Code "dip": the arrow is (side × spot, 0). It points to the touched side, and its length is the 0.1 m smooth spot of `tentport.py`.
- **Sender:** the frozen touch school. Each segment's cell drives its own ring of 16 points (activities tanh(W h + b), angles learned from even). The field is the dipole (2/16) Σ a_k (cos θ_k, sin θ_k), with **no trained read-out**. Trained so that this field matches the designed arrow. 3 seeds × 2 schools.
- **Port slice (hand-written, not trained):** p_k = m_x cos θ_k + m_y sin θ_k at fixed even angles.
- **Receiver:** a fresh bend cell that reads its segment's 16 clean ring values. Same DAgger, tracking plan and noise (0.05, on the ring) as `tentport.py` arm A, 3 seeds. Nothing learned is shared between sender and receiver.
- **Boards:** every sender seed × receiver seed, 8 / 12 / 16 / 24 segments, port at once and 0.4 s late, 300 test touches as before; designed field and zero field as controls. **Dialect check:** sender 1 with its ring turned by 90° and 180° (the risk named in PR 28), late port, 16 segments.

**Sender rings (done, 500 test touches per size; `walk/results/feel/tfield_heads.json`):** the arrow's peak is within 10 cm of the touch on 91–95% of touches (96–97% on 24, never trained). The side is right on 97–100%. The learned angles drift 7.5–12° (spread) from even. These match the 2-number heads of LOG 07:22.

**Predictions:**
- **G1.** Receivers with the designed field reach ≥ 80% of the exact rule on 8 / 12 / 16 in 2 of 3 seeds (as P2 for the 2-number port).
- **G2 (swap test).** On 16 segments, every one of the 9 pairs is within 10 points of its receiver's designed-field score.
- **G3.** The 9-pair means are within 5 points of the 2-number port's (LOG 07:22: 51 / 73 / 67 / 41% at once; 88% late on 16). The port's form should not matter much, because the clean ring carries the same 2 numbers.
- **G4 (dialect).** Turned by 180°, the arrow says the other side: held ≤ 10%. Turned by 90°, the arrow lies on the axis the receiver never saw used: held ≤ 30%.
- **G5.** Zero field: 0%.

Also finished meanwhile: the careful ES retry of LOG 10:10 (results in the next entry, once its boards are in). Its best check scores were 1.615 in all three seeds (copies 1.485 / 1.303 / 1.388). The identical best is suspicious; it may be the check set's ceiling (all holdable touches held). To be checked.
