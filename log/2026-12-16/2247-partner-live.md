# Pair controller with Atlas and thump

Goal “Plug the new brains into Yin and Yang and let both run”. Follow-up “You have my permission to restart the server. Let Yin and Yang run with their new brains.”

Reused the paired transport, Stop controls and the private voice-to-Atlas-to-thump forks. Lookup paired_roll pointed to L148. Allow the initial ear calibration before roll so the quiet second has a chance to represent rest. Preserve the existing power check and each body’s own identity. The paired route uses the first private thump fork when present, then writes independent live checkpoints. The original memory files remain intact.

Run python -m unittest pandora.test_pair_control in an environment with Playwright. Four tests passed including manual Stop and the simulated browser run. Replay the two audits with python -m pandora verify frankenbolt-partner-atlas and python -m pandora verify frankenbolt-partner-thump. In temporary storage each private fork processed a stationary sample, checkpointed, reconnected and extended its own parent chain. Synthetic results and limitations are in the audit directories.

Hardware observation only. The updated loopback server accepted Start both. Two Bluetooth attempts timed out. Both devices subsequently connected, and the pair was held before drive by the SPRK+ power check. A separate SDK power read returned LOW for Yang and OK for Yin. No movement or hardware learning with the new brains was verified. Recheck both power reports off charge before repeating via the pair dashboard. Keep addresses, raw traces and private checkpoints local.
