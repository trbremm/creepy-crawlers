# Pillbug

A playable reference body that walks on fourteen simulated feet and rolls with the BOLT virtual twin. Open the [toy](../docs/pillbug/index.html) through the local Pages preview. From the repository root, this command also sets the JavaScript module MIME type on Windows.

```powershell
python -c "import mimetypes,runpy; mimetypes.init(); mimetypes.add_type('text/javascript','.mjs'); runpy.run_module('http.server',run_name='__main__')" 8769 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8769/pillbug/. Terrain or gait selection restarts from the same start. The near and far buttons set matched destinations. Clicking the board moves the shelter during a run. Sheltering restores energy.

## Ports and replacement tests

The armature uses the existing Crawler foot-contact solver at 50 Hz via an export of its original implementation. The rolling body uses the BOLT twin at 200 Hz, with sampled planar velocity at 50 Hz. The twin receives speed in m/s and heading in radians. A new substrate drag term, in inverse seconds, is zero by default for existing twin callers. Both modes share a position in metres. After braking below 0.105 m/s, the shell opens before the legs resume propulsion. The walker uses a quasi-static contact solve, so it sheds momentum during curling. The model captures planar travel and a visible change of posture.

| Scaffold | Replacement port | Evidence to retire it |
|---|---|---|
| Ideal destination and substrate sampling | Distance in metres, bearing in radians and current/ahead roughness in [0,1] at 50 Hz | Live antenna and contact cues pick up the gravel boundary at a useful braking distance in both directions. Compare false alarms and time lost with the current-contact baseline. |
| Shelter urgency and energy budget | Urgency and remaining reserve in [0,1] at 50 Hz | Independently vary exposure and accumulated effort while the reaction and body are frozen. Check that the corresponding drive rises, releases at shelter and reproduces the gait choices on fresh trips. |
| Handwritten reaction | Paired walking and rolling wants in [0,1] at 50 Hz | A frozen field follows matched changes in cue and need from a poor start, then reaches shelter on the held-out live routes with comparable timing and gravel exposure across three independent seeds. |
| Steering, gait and transition rules | Per-leg normalized swing/lift commands, rolling speed/heading, and curl/release commands at 50 Hz | Preserve progress and support across mirrored turns. Repeated handoffs preserve position and deploy the feet at or below the braking threshold. |
| Substrate resistance fixture | Rolling drag in inverse seconds and a walking cadence multiplier | Compare measured advance and settling at equal drive across multiple substrate profiles. Replace uniform gravel with a contact model when it predicts those traces better. |

The turn signal changes sign across the paired legs through the side orientation. The stride magnitude and lift envelope remain shared. Distance and roughness can preserve the same urge under reflection, while bearing must remain separate for steering.

## Next experiment

The forward probe brakes earlier than needed on this level strip. Hold the reaction, gait and rolling plant fixed. Sweep the anticipation distance from contact to the present value on matched courses with varied strip widths and entries. Compare trip time and metres rolled on gravel, and measure body speed at the first contact. The outcome determines whether to train anticipation or prioritize a terrain cue with a shorter range.

Run `python pillbug/build.py` after changing the shared walker. Run `node pillbug/probe.mjs` for the held-out comparison and `node --test sphero/check.mjs` for BOLT regression checks.
