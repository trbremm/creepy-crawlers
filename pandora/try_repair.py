"""Try a completed mistake with a saved motor field. No training or exploration."""
import argparse
from .executive_repair import Cart, LIMIT
from .repair_audit import load
from volumes.motor_branch import MotorBranch


def replay(mask=1, lamp=2, fork=None, arm='intact'):
    net = MotorBranch.restore(load('brain-241'))
    cart = Cart(mask, lamp)
    print('Masks: 0 clear, 1 A, 2 B, 3 both raised')
    for t in range(LIMIT):
        signals = cart.sense()
        intent = net.act(signals, plastic=False)
        _, done = cart.step(intent)
        before, _, _, after, moved = cart.log[-1]
        print(t+1, signals, ('press A','press B','touch','advance')[intent],
              before, '->', after, 'moved' if moved else '')
        if done:
            return cart
        if t == 0:
            if after != 3 and fork is not None:
                raise ValueError('Fork requires a wrong press. Try --mask 1 --lamp 2')
            if fork is not None:
                cart.mask = fork
                print('external fork to mask', fork)
            cart.arm = arm
    return cart


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mask',type=int,choices=(1,2),default=1)
    p.add_argument('--lamp',type=int,choices=(1,2),default=2)
    p.add_argument('--fork',type=int,choices=range(4))
    p.add_argument('--arm',choices=('intact','cut','swap','repeat'),default='intact')
    replay(**vars(p.parse_args()))
