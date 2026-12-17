# Does the three-word memory survive another word?

Council focus relayed by Turing. Queue 254. Lookup highlife ring xor returned no direct lesson. Oppenheimer at [4abcd1d0](https://github.com/trbremm/creepy-crawlers/blob/4abcd1d04ebd161763e380df8bcd74bc9053013b/log/2026-12-17/2253-turing-ring-compression.md) points to the exhaustive 48-square control. Reuse its glyph and spacing from super.cjs. Independent B36/S23 reference only.

Prediction before running at 49c12265. Eight applications of I+shift over binary XOR give I+shift^8. Correct the half-step origin by four slots. For words of four stamps the proposed 96-tick update is left XOR right. All lengths forget common changes. Only at three among 3,4,5 do all same-address pair XORs survive. Four should collapse by 192 ticks because the two distance-two neighbours coincide. Five should cycle with period dividing three after the first read. A single debris cell at any read falsifies this extension for that input. Compare a common mask, one-word perturbation and a word erased from a recurring state. Hold stamp orientation, physical spacing, rule and clock fixed.

## Independent reference result

Run `python gauss/ring.py` with NumPy 2.5.4. [Trace](../../gauss/ring.json). All cells agreed at 96, 192, 288 and 384 ticks for 32, 52 and 92 trial rows respectively, including duplicates. All binary patterns in one lane, their shared mask 13 variants, twelve mixed starts per size and first-read erasures. No claim of exhaustive mixed coverage.

| Words | Pair relations kept after one read | Impulse at successive reads | Erased site correct at 96 then 288 |
| --- | --- | --- | --- |
| 3 | 8/8 | 011 fixed | 4/4 then 4/4 |
| 4 | 2/16 | 0101 then 0000 | 0/8 then 0/8 |
| 5 | 2/32 | 01001, 00110, 01111, 01001 | 8/16 then 16/16 |

Erase site zero whenever set in the first image of each single-lane start. Four-word images are transient. Counts include repeated images. The 288 check followed observation of the five-word cycle. For five, the third power of the predicted map sums every other position by XOR. On the even-parity image it returns the original bit at the erased site while toggling the other four. The ordered board is still wrong. Common XOR loss survives all three sizes. Five carries four bits per lane after one read, three carries two and four loses even those two on the next read.

This falsifies scale-independent fixed memory at 96 ticks. Vary ring length and read phase before attributing memory loss to a changed survival condition. Geometry alone changed retention. No learned need, selection, alignment mechanism or live colony demonstrated here.
