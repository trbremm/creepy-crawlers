## 2026-12-13 11:16 — The fish's sharper clashes and the cord as one pass

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
  reflex L13 (you changed added line matches ~latch|pulse|window) Small leaky cells make one smooth monotone kink; window, latch-with-reset and pulse-stretcher cells failed (0/9, 0/3, 0/12). **Do:** split a two-kink job into one-kink parts (two c
  reflex L14 (you changed added line matches ~product|mult_|correlat) tanh cells cannot make a product (flat multiplier 0/3, override as product 0/1, two-layer delay+compare medulla 0/6). **Do:** use a twist or a sum form; treat any compare-by-produc
  reflex L42 (you changed volumes/lower.py) A hand scaffold in the body's Python (the fish's demodulator) lowers to declared exact board ops (`times`, `over`, delays) and replays < 1e-12. **Do:** put scaffolds in the board v
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


**Lookup and reuse.** L60 (run clashes on the board and its merging control): done for v1 and v2. L42 (scaffolds lower to declared ops): the share_channel pass reuses the same modulate, carry and demodulate templates; nothing new was schooled. L13/L14 fire on words (pulse, product) and do not apply: no cells were trained.

**Prediction.** (1) Internal ports can be tested by clamping the node that carries them, without new board features. (2) The IR thread's sharper rows pass on the board. (3) v2 (the cord as one pass) lowers to the same machine as v1.

**What was run.** `volumes/clash.py` now clamps internal ports (c, head_sig, s_k, v_k, y): the carrying node becomes a held root input, and its old value stays as an extra output so the parts upstream stay on a live path. New expect rows: differ (two cases at least min_gap apart), flip (sign change between two ticks), pulse situations. `volumes/lower.py` lowers a `share_channel` pass (plan v2) to the v1 templates, with node names `pass_<id>_<stage>__…`. rederive reads it back as one unit `pass:cord` with ops per stage; plan_view does the same. Held board `volumes/held/fish_twowant2.json` + gaps. Tests: test_clash (7), test_lower FishV2FromPlan (5).

**Numbers (one fixed board, no seeds: a wiring check, not a learning result).**
- v1 board with the first sharper rows: clock flip passes (x -.18 at tick 40, +.24 at 48); send differ passes (.20); decode cross rows pass (-.03..+.02, 0.0); bend .2/.08/-.12 exactly.
- Two rows failed on the real board, and both were wrong expectations: (a) a one-tick pulse on c travels as one bump, joint k peaks at tick k+2 (.98 down to .78), so at tick 6 joints 5-11 read 0. Held c separates every joint by >= 1.05 from tick 14. (b) carry on the decoded s_k: a held head signal is DC, which the demodulator removes (joint 0 .017 apart at tick 20, transients clip at 3). The raw cord copy separates by >= 1.03. The IR thread rewrote both (v2: wave held at tick 16; carry clashes drive s and v).
- v2 board, v2 sheet: every runnable clash passes (clock; wave gap >= 1.05; carry_steer .41..49 / -.49..-.43 / cross -.03..+.02; carry_vigour 1.03..1.06 / .42..51 / cross 0.0; bend exact). Head wants stay not runnable (eye/bearing in words, and no kernels).
- One-carrier control (quarter_ticks 0): fails the send differ row (v1) and both carry cross cases (v2).
- v2 bends equal v1 bends exactly over 200 ticks of switching wants. Round trip: rederive == plan_view.

**Compared with the prediction.** (1) held; the price was keeping clamped nodes live, since the compiler refuses dead parts. (2) 5 of 7 held; the 2 failures were in the sheet, not the board, and only running them showed it. (3) held exactly.

**Next.** The IR thread switches ladder's round trip to v2 and retires v1. Then: lower the alternative `two_cords` plan (two relay cords, no pass) and run the same clashes on it, so the owner's experimental condition (does sharing a channel help?) has both arms built.
