"""Run an independent target sequence after freezing the pressure volume."""
import subprocess
from mendel import hemispheres
from .context_probe import pulses
from .cord_life import encode,ROOT


def main(tide=False):
    g=hemispheres.grow(hemispheres.tide() if tide else hemispheres.returns())['body']['ears']['returns']
    for body in ('yin','yang'):
        for seed in ((331,419,557) if tide else (101,173,239)):
            training=pulses(body,seed,200,'mixed') if tide else pulses(body,seed,64)
            tests={k:pulses(body,seed+10000,120 if tide else 42,k) for k in ('known','new')}
            report=subprocess.check_output(['node','pandora/return_probe.mjs'],cwd=ROOT,
                 input=encode(dict(g=g,body=body,seed=seed,training=training,tests=tests)))
            print(report.decode().strip(),flush=True)


if __name__=='__main__':
    import sys
    main('--tide' in sys.argv)
