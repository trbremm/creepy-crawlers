"""Backend selection at deployment boundaries, independent of GPU availability."""

import unittest
from unittest.mock import patch

from torch_board import BatchedBoard, select_backend


class BackendTests(unittest.TestCase):
    profile = dict(min_batch=64, max_batch=256, cuda_from=128, target={"host": "measured"})

    @patch("native_board.digest", return_value="verified")
    @patch("torch_board.fingerprint", return_value={"host": "measured"})
    @patch("torch_board.torch.cuda.is_available", return_value=True)
    def test_native_selection_and_fallback(self, available, fingerprint, digest):
        profile = dict(self.profile, native_digest="verified", native_wins={"64": True, "80": True, "128": False})
        for batch, device in [(64, "native"), (72, "native"), (80, "native"), (81, "cpu"), (128, "cuda")]:
            self.assertEqual(select_backend({}, batch, profile), device)
        profile["native_cpu_wins"] = {"64": True, "80": True, "128": True}
        self.assertEqual(select_backend({}, 127, profile), "native")
        self.assertEqual(select_backend({}, 128, profile), "cuda")
        digest.return_value = None
        self.assertEqual(select_backend({}, 72, profile), "cpu")

    @patch("torch_board.fingerprint", return_value={"host": "measured"})
    @patch("torch_board.torch.cuda.is_available", return_value=True)
    def test_inclusive_measured_interval(self, available, fingerprint):
        for batch, device in [(1, "cpu"), (127, "cpu"), (128, "cuda"), (256, "cuda"), (257, "cpu")]:
            self.assertEqual(select_backend({}, batch, self.profile), device)
        with patch.object(BatchedBoard, "__init__", return_value=None) as init:
            BatchedBoard.deploy({}, 128, self.profile)
            init.assert_called_once_with({}, 128, "cuda")

    @patch("torch_board.torch.cuda.is_available", return_value=True)
    @patch("torch_board.fingerprint", return_value={"host": "other"})
    def test_missing_or_unusable_calibration(self, fingerprint, available):
        for profile in (None, self.profile, dict(self.profile, cuda_from=None)):
            self.assertEqual(select_backend({}, 200, profile), "cpu")

    @patch("torch_board.torch.cuda.is_available", return_value=False)
    def test_missing_cuda(self, available):
        self.assertEqual(select_backend({}, 200, self.profile), "cpu")


if __name__ == "__main__":
    unittest.main()
