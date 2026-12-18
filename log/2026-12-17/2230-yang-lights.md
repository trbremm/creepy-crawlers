# Yang's rear lamp during the paired run

Retrospective follow-up to 2225-pair-keyframes. Lookup found no blink
decoder. Reuse the transport distinction from 2105-real-voice and
sphero/partner_link.py. Check for an acknowledged bright pulse versus
a full off/on sequence. The host relays messages separately.

On the same Yang trace keep sample events in order. Subtract first host_t,
skip missing perceived.ports.applied_leds and collapse consecutive identical
six-channel vectors. Read the final channel for the blue aiming lamp.
The 132 samples yield 33 distinct successive states including the initial
setting. No acknowledged state was dark. The rear value went 12, 21, 8
at 7.755, 9.537, 10.782 s. Locator endpoints for the last two are about
4 cm apart and motor commands continued. A second rise peaked at 24
at 14.501 s and declined to 19 then 14. These times mark the first sample
reporting a completed write. Requested link.rgb changes more frequently
than the device updates. Cleanup requests lights out separately.

Consistent with visible pulsing. Neither optical brightness nor exact video
alignment was measured. No inference of signalling intent or obstacle
recognition. Private recordings excluded.
