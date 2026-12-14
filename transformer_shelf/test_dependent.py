"""Regression checks for the frozen history selector and packet join."""
import unittest
import torch

from .dependent import Packet, Monitor, SEEDS, load, revise, scenarios


class DependencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(torch.set_num_threads, torch.get_num_threads())
        torch.set_num_threads(1)
        cls.block = Packet("relations")
        cls.monitor = Monitor.load("learned", 11)

    def update(self, head, old, lane, reply, history, accept=True):
        sent = self.block.send(old)
        flag = self.monitor.alarm(sent, self.monitor.seal(old), lane, reply)
        return revise(self.block, sent, lane, reply, flag, torch.full_like(flag, accept),
                      head, history)

    @torch.inference_mode()
    def test_select_hold_and_reverse(self):
        old, lane, reply, group = scenarios()
        previous = old.gather(1, lane[:, None]).flatten()
        linked = group == group.gather(1, lane[:, None])
        target = torch.where(linked, 1-old, old)
        for seed in SEEDS:
            head = load(seed)
            history = group + 8
            wire, edited = self.update(head, old, lane, reply, history)
            self.assertTrue(torch.equal(edited, target))
            self.assertTrue(torch.equal(wire, self.block.send(target)))
            for value, accept in [(reply, False), (previous, True)]:
                _, held = self.update(head, old, lane, value, history, accept)
                self.assertTrue(torch.equal(held, old))
            # Roll the history forward. This fixture retains distinct signatures.
            advanced = (2 * history + linked.long()) % 16
            _, reversed_edit = self.update(head, edited, lane, previous, advanced)
            self.assertTrue(torch.equal(reversed_edit, old))

    @torch.inference_mode()
    def test_alias(self):
        old = torch.tensor([[0,1,0]])
        for seed in SEEDS:
            _, result = self.update(load(seed), old, torch.tensor([1]), torch.tensor([0]),
                                    torch.tensor([[9,8,8]]))
            # Same inputs whether C shares B's source or just moved in sync.
            self.assertEqual(result.tolist(), [[0,0,1]])


if __name__ == "__main__":
    unittest.main()
