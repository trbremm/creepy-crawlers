## 2026-12-11 09:32 — Downward tree router geometric baseline

Ran `python ribbon/tree/router_probe.py ribbon/tree/results/router_probe_20261211.json`
with three matched receiver-jitter seeds per geometry (1–3), at 8, 16, 32, 64
and 128 leaves. Each trial drove a constant root. Fresh trials settled for
depth + 1 ticks and changes had depth ticks with the old activity intact.
Each address gives all nodes in a layer the corresponding address bit.

The curved tree was exact at every size and seed. At 128 leaves, all 384
fresh trials and 48,768 ordered changes selected precisely the requested
leaf. The flat tree got 6/8 fresh addresses per seed at eight leaves. At
128 leaves it got 22, 24 and 27 fresh addresses and 2,794, 3,048 and 3,429
changes right out of 16,256 changes per seed. At 128 leaves the flat
geometry selected the wrong socket for 100–104 of its 254 receivers.

The probe builds two ideal output sockets per internal frame and resolves one
nearest socket per receiver using its phase. The prediction held under this
placement jitter. It does not test a learned distance kernel, independent
address labels within a layer, or multiple points per receiver. Next is the
shared local rule schooled at eight leaves, with the live changes as a check.

[Raw results](../../ribbon/tree/results/router_probe_20261211.json) ·
[Eight-leaf replay](../../docs/volume/router.html)
