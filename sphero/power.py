"""Translate SDK power reports. No voltage-to-percent extrapolation."""

import math


def inspect_power(toy):
    result = {"state": "UNKNOWN", "voltage": None, "charger": "UNKNOWN"}
    try:
        if hasattr(toy, "get_battery_voltage_state"):
            result["state"] = toy.get_battery_voltage_state().name
            result["voltage"] = toy.get_battery_voltage()
            value = toy.get_charger_state()
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError("Invalid charger state")
            result["charger"] = {1: "NOT_CHARGING", 2: "CHARGING", 3: "CHARGED"}.get(
                value, "UNKNOWN"
            )
        else:
            report = toy.get_power_state()
            result.update(
                state=report.state.name,
                voltage=report.voltage,
                charger="CHARGING" if report.state.name == "CHARGING" else "INTERNAL",
            )
    except Exception as exc:  # noqa: BLE001 - all SDK errors deny motion but allow passive diagnostics
        result["error"] = type(exc).__name__
    voltage = result["voltage"]
    if type(voltage) not in (int, float) or not math.isfinite(voltage) or voltage <= 0:
        result["voltage"] = None
    result["allowed"] = (
        result["state"] == "OK"
        and result["charger"] in ("NOT_CHARGING", "INTERNAL")
        and result["voltage"] is not None
        and "error" not in result
    )
    return result


def watch_power(toy, alerts):
    """The pinned BOLT SDK exposes a notification descriptor but no public listener wrapper."""
    if hasattr(toy, "enable_battery_voltage_state_change_notify"):
        from spherov2.commands.power import Power

        def changed(state):
            if state.name != "OK":
                alerts.put(state.name)

        toy._add_listener(Power.battery_voltage_state_change_notify, changed)
        toy.enable_battery_voltage_state_change_notify(True)

        # This SDK decodes charger notifications with the voltage enum.
        # Compare the protocol number to ChargerStates.NOT_CHARGING.
        def charger_changed(value):
            if int(value) != 1:
                alerts.put("CHARGER_CHANGED")

        toy.add_charger_state_changed_notify_listener(charger_changed)
        toy.enable_charger_state_changed_notify(True)


def check_sample(raw):
    for group, keys in (
        ("locator", "xy"),
        ("velocity", "xy"),
        ("accelerometer", "xyz"),
        ("attitude", ("yaw", "pitch", "roll")),
    ):
        for key in keys:
            value = raw.get(group, {}).get(key)
            if type(value) not in (float, int) or not math.isfinite(value):
                raise ValueError(f"Invalid {group}.{key} telemetry")
