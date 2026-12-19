# Direct twin dashboard on a selected LAN

Supersedes the pairing workflow in 01182c8e9. Reuse its shared listener and
bind to the selected private subnet. Run python -m pandora.chronos_phone
with the local IPv4 address and prefix, then restart the idle console.
This writes lan.json containing only the address. Old access.json files
are ignored so other installations do not silently open their controls.
Remove lan.json and restart to disable sharing.

Any browser on that subnet can read telemetry and operate both robots
without pairing. The page still supplies its ordinary same-origin action
headers. Four phone, view and restart tests passed. A clean mobile browser
context on the host opened the LAN page and view without cookies, showed
the Cord controls and reached the action handler with an invalid action.
No physical phone or motor test.
