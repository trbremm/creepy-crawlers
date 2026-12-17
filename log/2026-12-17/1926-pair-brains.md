# Pair console brain selection

L01 suggested testing through the whole run path. Reuse Pair's ticket,
Bluetooth lock, existing brain sessions and per-lineage checkpoints.
Expect independent selection across bodies. A different checkpoint write,
a stale start or an accepted change during a run would fail the check.

Run python -m unittest pandora.test_pair_control with Edge and Playwright.
Five tests passed, including starts on synthetic devices, stop, reload,
cap and selection on mobile and desktop. The service retains the choices
through page reloads. A process restart re-evaluates the default choices.

Run python -m pandora.check_pair_brains in the hardware environment with
the local staged memories. Temporary copies only. All four Yin choices
paired with both Yang choices. Scanner, device connection, LED transport
and physical sampling were replaced. Real workers exchanged synthetic
packets and wrote disposable checkpoints. Original files matched afterward.
No real movement tested. The live idle page showed the requested choices
at 360 and 1100 pixels and restored the default pair after the UI check.
