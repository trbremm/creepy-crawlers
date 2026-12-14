"""Independent builder's submission. Only the anonymous bit port was disclosed."""


def check(ask):
    def admit(ticket, required, guest_pass):
        return ask(ticket, required, guest_pass)

    for ticket in (0, 1):
        for required in (0, 1):
            for guest_pass in (0, 1):
                expected = int(guest_pass or ticket == required)
                actual = admit(ticket, required, guest_pass)
                if actual != expected:
                    raise AssertionError((ticket, required, guest_pass, expected, actual))
    return True
