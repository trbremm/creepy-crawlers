from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from spawn import pascal_archive as store


class Archive(unittest.TestCase):
    def setUp(self):
        tree = tempfile.TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        root = Path(tree.name)
        self.path = root/"proof.zip"
        self.dst = root/"restored"
        self.one, self.two = "pascal_a.json", "pascal_b.json"
        (root/self.one).write_bytes(b"123")
        (root/self.two).write_bytes(b"456")
        store.pack(root, self.path)

    def test_selective_and_exclusive(self):
        with patch.object(ZipFile, "read", autospec=True, side_effect=ZipFile.read) as read:
            self.assertEqual(store.restore(self.path, self.dst, [self.two]), 3)
            read.assert_called_once()
            self.assertEqual(read.call_args.args[1], self.two)
        self.assertEqual((self.dst/self.two).read_bytes(), b"456")
        self.assertFalse((self.dst/self.one).exists())
        with self.assertRaises(FileExistsError):
            store.restore(self.path, self.dst)
        with self.assertRaises(FileExistsError):
            store.pack(self.dst, self.path)

    def test_changed_second_member_leaves_no_partial_tree(self):
        with ZipFile(self.path, "w") as archive:
            archive.writestr(self.one, b"123")
            archive.writestr(self.two, b"457")
        with self.assertRaisesRegex(ValueError, "Digest mismatch"):
            store.restore(self.path, self.dst)
        self.assertFalse(self.dst.exists())

    def test_inventory(self):
        for names in [["../pascal_a.json"], [self.one, self.one], ["pascal_missing.json"]]:
            with self.assertRaises(ValueError):
                store.restore(self.path, self.dst, names)
        with ZipFile(self.path, "a") as archive:
            archive.writestr("pascal_extra.json", b"0")
        with self.assertRaisesRegex(ValueError, "Inventory mismatch"):
            store.restore(self.path, self.dst, [self.one])

    def test_profile_requires_all_inputs(self):
        root = self.path.parent
        bundle = root/"subset.zip"
        with self.assertRaises(FileNotFoundError):
            store.pack(root, bundle, "wave")
        self.assertFalse(bundle.exists())
        for name in store.PROFILES["wave"]:
            (root/name).write_bytes(b"[]")
        index = store.pack(root, bundle, "wave")
        self.assertEqual(set(index), set(store.PROFILES["wave"]))
        self.assertEqual(store.restore(bundle, self.dst), 4)
