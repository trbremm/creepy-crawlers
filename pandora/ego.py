"""Project Ego. Decide where to inspect before seeing the reference."""
import math

from .levels import levels
from .reflection import reflect


def signals(case, actions):
    a, b = case["placed"], case["shared"]
    return dict(read=a["read"] != b["read"], action=a["action"] != b["action"],
                volume=any(actions[k] != case[k]["action"] for k in ("placed", "shared"))
                if actions else None)


def plan(entries, operation, site, price=2, risk=None):
    """Spend one review unit only for strictly greater expected avoided loss."""
    try:
        price = float(price)
        risk = None if risk is None else float(risk)
    except ValueError:
        raise ValueError("Use a numeric price and optional probability.") from None
    if not math.isfinite(price) or price < 0 or risk is not None and not 0 <= risk <= 1:
        raise ValueError("Use a finite nonnegative price and a probability from 0 to 1.")
    bits = site if site.isdigit() else None
    data = levels(entries, operation, bits, screen=True)
    # Draft from the mapping alone. A skipped case never runs the exact reader.
    report = reflect({k: v for k, v in data.items() if k != "case"})
    cards = {**report["levels"], **report["ports"]}
    options = []

    def offer(name, probability, reason):
        row = cards[name]
        if not row["source"]:
            probability, reason = None, "No linked source. Locate it first."
        value = None if probability is None else probability * price
        decision = "open" if value is None else "review" if value > 1 else "defer"
        options.append(dict(site=name, decision=decision, risk=probability, value=value,
                            reason=reason, next=row["card"]["next"]))

    if bits is not None:
        if risk is not None:
            raise ValueError("For a custom probability, name a level instead of bits.")
        seen = signals(data["case"], data.get("volume_actions"))
        conflict = seen["read"] or seen["action"]
        offer("replay", 1 if conflict else 2/5,
              "Readers disagree." if conflict else "Agreement hid errors in 2 of 5 known cases.")
        options[-1]["next"] = "Compare both pairs of reads with the reference."
        offer("volume", int(bool(seen["volume"])),
              "Fixed reads produced different actions." if seen["volume"] else "Same actions on supplied reads.")
        if seen["volume"]:
            options[-1]["next"] = "Inspect the volume comparator with the same two input bits."
    else:
        if site not in cards:
            raise ValueError("Choose three bits for check or a site from " + ", ".join(cards))
        offer(site, risk, "Caller estimate." if risk is not None else "Supply a probability to price this check.")
    result = dict(operation=data["operation"], price=price, options=options,
                  checks=sum(row["decision"] == "review" for row in options))
    if bits is not None:
        result["bits"] = bits
        if options[0]["decision"] == "review":
            from .levels import reference_read
            expected = reference_read(bits)
            result["mismatches"] = [k for k in ("placed", "shared") if data["case"][k] != expected]
    return result


def describe(result):
    rows = [f"Ego | {result['operation']} | miss costs {result['price']:g} | {result['checks']} checks"]
    for item in result["options"]:
        value = item["value"]
        amount = "unknown" if value is None else f"{value:g} vs 1"
        rows.append(f"{item['site']} | {item['decision']} | {amount} | {item['reason']}")
        if item["decision"] != "defer":
            rows.append(item["next"])
    if "mismatches" in result:
        rows.append("Reference mismatches | " + ", ".join(result["mismatches"] or ["none"]))
    rows.append("Deferred checks remain open. Use mirror for the full review.")
    return "\n".join(rows)
