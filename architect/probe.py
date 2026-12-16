"""Explicit offline experiment. Never execute commands from a genome or the index."""
import contextlib
import json
import sys
import unittest

from .core import ROOT, digest, git

SUITES = ("relations", "robot", "robot_live", "artifacts", "diagrams",
          "mixed", "morph", "tensor_ir", "pascal_director")


def probe(name):
    suite = unittest.defaultTestLoader.loadTestsFromName("volumes.test_" + name)
    calls = set()

    def record(frame, event, arg):
        if event == "call" and frame.f_globals.get("__name__") == "volumes.relations":
            calls.add(frame.f_code.co_name)

    previous = sys.getprofile()
    try:
        sys.setprofile(record)
        result = unittest.TextTestRunner().run(suite)
    finally:
        sys.setprofile(previous)
    return dict(tests=result.testsRun, skipped=[t.id() for t, _ in result.skipped],
                failures=[(t.id(), msg) for t, msg in result.failures + result.errors],
                success=result.wasSuccessful() and result.testsRun > len(result.skipped),
                calls=sorted(calls))


def main():
    paths = ["volumes/relations.py", *["volumes/test_" + n + ".py" for n in SUITES]]
    report = dict(head=git("rev-parse","HEAD").strip(), python=sys.version,
                  scope="Parent thread during tests only, excluding suite loading and child processes",
                  sha256={p: digest((ROOT/p).read_bytes()) for p in paths})
    # Tests launch inherited subprocesses. Keep the report separate from their stdout.
    report["suites"] = {}
    with contextlib.redirect_stdout(sys.stderr):
        for name in SUITES:
            report["suites"][name] = probe(name)
    return report


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="new report filename")
    args = parser.parse_args()
    with open(args.output, "x", encoding="utf-8") as out:
        report = main()
        json.dump(report, out, indent=2)
        out.write("\n")
    sys.exit(int(not all(r["success"] for r in report["suites"].values())))
