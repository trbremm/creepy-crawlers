## 2026-12-13 00:59 — BOLT knock twice verification and offline handoff

[School and replay](../../cns/BOLT.md) · [Toy](../../docs/bolt/echo.html) · [Final evidence](../../cns/echo-fresh.json)

On main base 72529c4a, local branch codex/bolt-integrated-cns. No device connection. Built the replay with python -B cns/export_echo.py followed by a new output HTML path. python -B cns/check_echo_browser.py passed on the source page and with that file as its argument in headless Chrome, including trace downloads and 390/1200 px widths.

node cns/verify-echo.cjs --moving --full reproduced the saved fresh axial and planar figures. A direct motor reversal inverted translation, preserved differential and cancelled after a second reversal. Swapping wheels commuted. An initial assertion distinguished signed zero, corrected to numerical equality. All six bad packets latched zero while a command was active. Upstream measurements matched through the second knock. Inverting both source and coupling yielded identical wheel traces in 3/3. Without a commissioned source sign the direction is ambiguous. Physical evidence remains the next dependency.

Both schools reran to a fresh directory. SHA-256 echo-weights.js ACB9474A21965FD7EE7899AE3B78959CBE9225D4464377AB0EB7C8898713083C and knock-weights.js 139FAC67938C0C390F339865C542C4C8F5F57A972D4746D2300A005C65649A7F matched. node sphero/check-tapear.cjs 36 replays within 4.76e-7, node --test sphero/check.mjs 8 passed, python -B -m unittest sphero.check_hardware sphero.check_rocking 15 passed. Evidence scope is simulation and offline contracts only.
