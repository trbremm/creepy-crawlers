## 2026-12-13 06:22 — Third toddler lift depends on the preceding landing

[Compare four replays](../../biped/results/toddler_third_lift.html) · [Prediction](0620-prediction-for-a-third-toddler-lift-after-two.md) · [Live probe](../../biped/toddler_third_lift.py) · [Results](../../biped/results/toddler_third_lift.json)

The frozen two-lift reference passed another 6/6 starts through 14 s (6741/6743/6747 and physical mirrors). A third lift beginning at 8 s passed 0/6 after a 4° second planted shoulder offset, 2/6 after reducing that offset to 3°. All third commands were identical after accounting for physical side. No body state was reset. The same joint servo, gains, timer and static preload remain. Pressure and gyro feedback were off.

Watch 6741 at 8.80 s. With the smaller offset the third hand cleared 62 mm, supported for 232 ms. It landed and the right knee briefly unloaded at 8.972 s after touchdown. The body recovered through 14 s. With the larger offset the hand rose higher but support was already lost and the body tipped. For the other two smaller-offset left-first cases the right knee first lost load at 8.296 s (6743) and 8.372 s (6747). One hand barely cleared the floor, the other rose 124 mm during the failed attempt. Each physical reflection gave the same result.

The new intermediate_scales option repeats the same joint command mirrored on alternate cycles, preserving the original alternating_pair default. The stored 6711 left-first pair reproduced exactly at every saved 20 ms frame. Live scoring checks each 2 ms tick. Repeated hand lifting does not establish crawling. Keep the two-lift reference as the reliable comparison. Next check if local knee unloading during the first 300 ms of the third weight shift identifies a useful moment to ease that shift. Test the signal against a time-matched control before adding a new reaction.

    python biped/toddler_third_lift.py --out biped/results/toddler_third_lift_repeat.json
