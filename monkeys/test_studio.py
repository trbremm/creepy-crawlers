import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QPlainTextEdit
from PySide6.QtTest import QTest
from PySide6.QtCore import Qt
from .__main__ import Studio
from .brain import Brain, START, END


class StudioTest(unittest.TestCase):
    phrases = ("record daily points", "track daily points", "record daily score")
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.w = Studio(self.home)
        self.w.show()
        self.addCleanup(self.close_studio)

    def close_studio(self):
        self.w.editor.document().setModified(False)
        self.w.close()

    def click(self, label):
        button = next(b for b in self.w.findChildren(QPushButton) if b.text() == label)
        QTest.mouseClick(button, Qt.LeftButton)

    def instantiate(self, code):
        scope = {"existing": self.app}
        exec(code.replace("app = QApplication([])", "app = existing").removesuffix("app.exec()\n"), scope)
        self.addCleanup(scope["window"].close)
        return scope["window"]

    def test_swap(self):
        brain = self.w.brain
        with self.assertRaises(ValueError):
            brain.draft("moon beans")
        for value in ("amber", "green"):
            brain.teach("moon beans", START + f'from PySide6.QtWidgets import QLabel\nlayout.addWidget(QLabel("{value}"))\n' + END)
            other = Brain(self.home / "lessons.sqlite")
            code, _ = other.draft("build moon beans please")
            other.db.close()
            self.assertEqual(self.instantiate(code).findChild(QLabel).text(), value)

    def link(self, phrase, target):
        self.w.prompt.setText(phrase)
        with patch("monkeys.__main__.QInputDialog.getItem", return_value=(target, True)) as dialog:
            self.click("Teach phrase")
            self.assertIn(target, dialog.call_args.args[3])

    def test_reviewed_draft(self):
        w = self.w
        query = "track daily score"
        remote = "track remote score"
        for phrase in (query, remote):
            self.assertEqual(w.brain.draft(phrase)[1], ["counter.py"])
        for phrase in self.phrases:
            self.link(phrase, "counter.py")
        self.assertTrue(w.reviewed.isChecked())
        w.prompt.setText(" TRACK   daily score?")
        self.click("Draft")
        for phrase in self.phrases:
            self.assertIn(phrase, w.status.text())
        code = w.editor.toPlainText()
        preview = self.instantiate(code)
        next(b for b in preview.findChildren(QPushButton) if b.text() == "+").click()
        self.assertEqual(preview.findChild(QLabel).text(), "1")
        for action in ("Draft", "+ Add"):
            w.prompt.setText("notes with " + remote)
            self.click(action)
            self.assertIn("No reviewed match", w.status.text())
            self.assertEqual(w.editor.toPlainText(), code)
        self.link(query, "notes.py")
        other = Brain(self.home / "lessons.sqlite")
        self.addCleanup(other.db.close)
        corrected, keys, evidence = other.plan(query, reviewed=True)
        self.assertEqual((keys, evidence), (["notes.py"], []))
        self.assertIsNotNone(self.instantiate(corrected).findChild(QPlainTextEdit))
        self.link(query, "Forget this phrase")
        self.assertEqual(w.brain.draft(query, reviewed=True)[1], ["counter.py"])

    def test_missing_and_conflicting_links(self):
        brain = self.w.brain
        for phrase in self.phrases:
            brain.teach_phrase(phrase, "counter.py")
        for phrase in self.phrases:
            brain.forget_phrase(phrase)
            with self.assertRaisesRegex(ValueError, "No reviewed"):
                brain.draft("track daily score", reviewed=True)
            brain.teach_phrase(phrase, "notes.py")
            with self.assertRaisesRegex(ValueError, "No reviewed"):
                brain.draft("track daily score", reviewed=True)
            brain.teach_phrase(phrase, "counter.py")

    def test_reviewed_add(self):
        w = self.w
        before = w.editor.toPlainText()
        w.brain.teach("ocean", before.replace("#18212b", "#003366"), before)
        for phrase in ("paint it blue", "make it blue", "paint it navy"):
            self.link(phrase, "edit / ocean")
        w.prompt.setText("dice and make it navy")
        self.click("+ Add")
        after = w.editor.toPlainText()
        self.assertIn("def dice_1", after)
        self.assertIn("#003366", self.instantiate(after).styleSheet())
        self.click("Undo")
        self.assertEqual(w.editor.toPlainText(), before)
        w.brain.teach("ocean", "print(1)")
        self.assertFalse(w.brain.aliases)
        w.brain.teach_phrase("my sea", "taught / ocean")
        self.assertEqual(w.brain.draft("my sea", reviewed=True)[0], "print(1)")
        with self.assertRaisesRegex(ValueError, "alone"):
            w.brain.draft("my sea and notes", reviewed=True)

    def test_compose(self):
        self.w.prompt.setText("a tally with a scratchpad")
        self.click("Draft")
        code = self.w.editor.toPlainText()
        preview = self.instantiate(code)
        QTest.mouseClick(next(b for b in preview.findChildren(QPushButton) if b.text() == "+"), Qt.LeftButton)
        preview.findChild(QPlainTextEdit).setPlainText("two words")
        self.assertEqual([x.text() for x in preview.findChildren(QLabel)], ["1", "2 words"])
        self.w.prompt.setText("moon beans")
        self.click("Draft")
        self.assertEqual(self.w.editor.toPlainText(), code)
        self.w.prompt.setText("tasks + timer + dice")
        self.click("+ Add")
        combined = self.w.editor.toPlainText()
        self.assertEqual(len(self.instantiate(combined).findChildren(QPushButton)), 6)
        self.click("Undo")
        self.assertEqual(self.w.editor.toPlainText(), code)

    def test_transfer(self):
        brain = self.w.brain
        before, _ = brain.draft("counter")
        brain.teach("ocean", before.replace("#18212b", "#003366"), before)
        notes, _ = brain.draft("notes")
        updated, _ = brain.draft("ocean", notes)
        self.assertEqual(updated, notes.replace("#18212b", "#003366"))
        window = self.instantiate(updated)
        self.assertIn("#003366", window.styleSheet())
        self.assertIsNotNone(window.findChild(QPlainTextEdit))
        for bad in (updated, notes + notes):
            with self.assertRaisesRegex(ValueError, "matching block"):
                brain.draft("ocean", bad)

    def test_run(self):
        self.w.editor.setPlainText("print('hello studio')")
        self.w.run_button.click()
        self.assertTrue(self.w.process.waitForFinished(6000))
        self.assertIn("hello studio", self.w.output.toPlainText())
        self.assertTrue(self.w.run_button.isEnabled())

    def test_full_preview(self):
        self.w.run_button.click()
        self.assertTrue(self.w.process.waitForStarted())
        QTest.qWait(1200)
        self.assertTrue(self.w.stop.isEnabled(), self.w.output.toPlainText())
        self.w.stop.click()
        self.assertTrue(self.w.process.waitForFinished(5000))
