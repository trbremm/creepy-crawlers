"""Change cue reliability at one booth without dedicated reinforcement fields."""
import argparse
from volumes.stress_flow import ARMS, Stress
from .reinforcers_play import play

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=ARMS,default="direct")
    play(parser.parse_args().arm, Stress)
