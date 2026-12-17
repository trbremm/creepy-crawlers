"""Prepare the next matching round without inferring assistance from runtime."""
import argparse
import json
from pathlib import Path
from .dependence import DIRECTORY, FOUNDING_MEMBERS, read_round, validate
from .council_audit import failures


def draft(receipt=None, evidence='Council audit v1 awaiting execution'):
    rows = read_round(DIRECTORY / '2026-12-17-2150.json')
    if receipt is not None:
        results = receipt['results']
        if (set(results) != set(FOUNDING_MEMBERS) or receipt['failed'] != failures(results)
                or receipt['dropped_checked'] != len(FOUNDING_MEMBERS)):
            raise ValueError('incomplete or inconsistent audit')
    for row in rows:
        row.update(gpt='unknown', gpt_turns=None, other_help='unknown', runtime='unknown',
                   result='pending', evidence=evidence)
        if receipt is not None:
            result = results[row['member']]
            if result.get('passed') is False:
                row['result'] = 'fail'
            elif (result.get('passed') is not True or not result.get('fault_rejected')
                  or not result.get('measured')):
                raise ValueError('missing measurements or negative control')
            # Acceptance and assistance need separate review.
    validate(rows)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('receipt', type=Path, nargs='?')
    path = parser.parse_args().receipt
    rows = draft() if path is None else draft(read_round(path), path.name)
    print(json.dumps(rows, indent=2))
