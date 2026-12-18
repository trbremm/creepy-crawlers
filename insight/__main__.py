"""Run Insight locally without importing any experiment named by a definition."""
import argparse
from . import arguments, command

parser = argparse.ArgumentParser(description=__doc__)
arguments(parser)
try:
    raise SystemExit(command(parser.parse_args()))
except (OSError,ValueError,RuntimeError) as error:
    parser.error(str(error))
