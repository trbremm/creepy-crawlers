"""Change cue reliability at one booth and watch gain and sensitivity develop."""
import argparse
from volumes.regulation import ARMS, Regulate
from .reinforcers_play import play

if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=ARMS,default="local")
    play(parser.parse_args().arm, Regulate)
