"""Run a copied moire detector. Example: python volumes/moire_detector.py 0 11/8 0 5 11"""
import argparse
from fractions import Fraction as Q
from moire_union import compile_mask, intervals

THRESHOLD = Q(4208,129)


def detect(a,b,centers):
    mask = compile_mask(centers)
    light = intervals(Q(a)%16,Q(b)%16)
    value = sum(x*h for x,h in zip(light,mask))
    return mask,value,value>THRESHOLD


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('a',type=Q)
    parser.add_argument('b',type=Q)
    parser.add_argument('centers',type=int,nargs='*')
    args=parser.parse_args()
    mask,value,decision = detect(args.a,args.b,args.centers)
    print(''.join('#' if x else '.' for x in mask))
    print('light',value,'of 260, threshold',THRESHOLD,'YES' if decision else 'NO')
