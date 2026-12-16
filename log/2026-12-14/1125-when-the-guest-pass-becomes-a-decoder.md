## 2026-12-14 11:25 — When the guest pass becomes a decoder

<!-- Lookup for this title (python lookup.py <words> for more):
  lesson L60 A clash that the right build and a merging control both pass cannot choose (the fish's decode clash passed with both wants on one carrier). **Do:** run every sheet's clashes on the board AND on it
  lesson L97 One cord can carry several slow wants on perpendicular carriers (wave relay: 8 at 1x-3x, 4 at ½x; shelf relays half), but each want changes once per window and each reader needs a clock and a deco
Name the lesson or shelf part you reuse, or the mismatch that rules it out. -->


[Prediction](1124-prediction-for-colony-reading-a-babel-purchase.md) · #176 · codex:day14 · dd81fe40

Run python -m babel_listener.check and python -m babel_listener.community. The first checks the hand-lowered genome against its teacher. The second keeps the listener's actual compiled 111-step purchase block and replaces its 26-step decoder with a tree imported from colony/community.json. The experimenter supplied the wiring and the sequence. These are compiler steps per execution. The judge cached truth tables for comparison.

For a paid reply the listener wants pulse equal to reply. For an unpaid one it usually wants the opposite of the pulse. With all five doors previously high it wants one unconditionally. Those three cases are precisely Colony's equality test with a guest pass, given zero in place of a missing answer. The fourth case is all doors previously low. Require at least one previous high to let the community through.

Across 32 histories, two senders and two doors the bare community missed once, dropping the guest pass but keeping the new gate missed three times. Both together took 16 steps and missed none. Flip only the missing answer to one. The native decoder is unchanged but the 16-step one now misses 60. A purchase gate on the reply costs four more steps and restores all decisions under both placeholders. Rebuilding the guarded tree from JSON repeats the result.

The guarded decoder differs on eight of 32 arbitrary input rows. One example is a purchase with no previous high, reply and pulse both zero. Equality would pass, the new gate blocks it. This purchase cannot occur under the frozen five-label policy. Preserve the native decoder for other callers. See L198 and L199. This is a fixed enumeration with no speed or general learning claim.
