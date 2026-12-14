"""Launch with python -m monkeys."""
from pathlib import Path
import sys
import tempfile

from PySide6.QtCore import QProcess, QStandardPaths, Qt
from PySide6.QtGui import QTextCursor, QKeySequence
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QFileDialog, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMainWindow,
    QCompleter, QMenu, QMessageBox, QPlainTextEdit, QPushButton, QSplitter, QVBoxLayout, QWidget,
)
from .brain import Brain
from .grow import Grow
from pandora.learn import normalize


class Studio(QMainWindow):
    def __init__(self, home):
        super().__init__()
        home.mkdir(parents=True, exist_ok=True)
        self.brain = Brain(home / "lessons.sqlite")
        self.scratch = tempfile.TemporaryDirectory()
        self.path = None
        self.setWindowTitle("Monkeys  /  Python studio")
        self.resize(1060, 740)
        self.setStyleSheet("""
            QWidget { background:#151922; color:#e4e9f2; font:10pt 'Segoe UI'; }
            QLabel#brand { font: bold 19pt 'Segoe UI'; color:#ffc167; }
            QLabel#small { color:#a5b6ca; font:bold 9pt 'Segoe UI'; }
            QPushButton { background:#293345; padding:8px 13px; border-radius:6px; }
            QPushButton:hover { background:#394960; }
            QPushButton#main { background:#ffbe61; color:#211909; font-weight:bold; }
            QPushButton#main:hover { background:#ffd599; }
            QPushButton:disabled { color:#8191a6; }
            QLineEdit,QPlainTextEdit { background:#0e121a; border:1px solid #30394b;
                border-radius:7px; padding:9px; selection-background-color:#405e87; }
            QPlainTextEdit { font:11pt Consolas; color:#c6ecd8; }
            QLineEdit:focus,QPlainTextEdit:focus { border-color:#607997; }
        """)
        root = QWidget()
        self.setCentralWidget(root)
        stack = QVBoxLayout(root)
        stack.setContentsMargins(22, 16, 22, 18)
        stack.setSpacing(12)

        def row():
            line = QHBoxLayout()
            stack.addLayout(line)
            return line

        def button(line, label, action, shortcut=None, primary=False):
            b = QPushButton(label)
            if primary:
                b.setObjectName("main")
            b.clicked.connect(lambda: action())
            if shortcut:
                b.setShortcut(QKeySequence(shortcut))
                b.setToolTip(shortcut)
            line.addWidget(b)
            return b

        top = row()
        top.addWidget(QLabel("Monkeys", objectName="brand"))
        top.addWidget(QLabel("   PANDORA   /   LOCAL", objectName="small"))
        top.addStretch()
        button(top, "Grow Python", self.grow, "Ctrl+G", True)
        button(top, "Open", self.open_file, "Ctrl+O")
        button(top, "Save as…", self.save, "Ctrl+Shift+S")
        button(top, "Undo", lambda: self.editor.undo())
        self.run_button = button(top, "▶  Run", self.run, "F5", True)
        self.stop = button(top, "Stop", lambda: self.process.kill())
        self.stop.setEnabled(False)

        ask = row()
        self.prompt = QLineEdit("Make a counter with notes")
        self.prompt.setPlaceholderText("Describe a Python app or name a lesson…")
        self.prompt.returnPressed.connect(self.draft)
        ask.addWidget(self.prompt, 1)
        button(ask, "Draft", self.draft, primary=True)
        button(ask, "+ Add", lambda: self.draft(True))
        button(ask, "Teach script", self.teach)
        button(ask, "Teach edit", lambda: self.teach(True)).setToolTip(
            "Learn one changed block since Draft, Add or Open. Apply it later with + Add.")
        starters = row()
        starters.addWidget(QLabel("TRY", objectName="small"))
        for name in ("Counter", "Notes", "Tasks", "Timer", "Dice"):
            button(starters, name, lambda n=name: self.prompt.setText(n))
        starters.addStretch()
        self.memory = QPushButton()
        self.lessons = QMenu(self.memory)
        self.memory.setMenu(self.lessons)
        starters.addWidget(self.memory)
        phrases = row()
        self.reviewed = QCheckBox("Reviewed only")
        self.reviewed.setToolTip("Use exact names and phrases supported by three examples. Skip fuzzy guesses.")
        phrases.addWidget(self.reviewed)
        button(phrases, "Teach phrase", self.teach_phrase).setToolTip(
            "Link the prompt to an existing starter or lesson for Reviewed only.")
        hint = QLabel("Teach three ways to ask for the same thing. Try combining two word changes.")
        hint.setWordWrap(True)
        phrases.addWidget(hint, 1)
        self.refresh()
        self.status = QLabel()
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.PlainText)
        stack.addWidget(self.status)
        split = QSplitter(Qt.Vertical)
        stack.addWidget(split, 1)
        self.editor = QPlainTextEdit()
        self.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.editor.setTabStopDistance(self.editor.fontMetrics().horizontalAdvance(" ") * 4)
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(1000)
        self.output.setPlaceholderText("Output  /  Run executes the editor with your account permissions.")
        split.addWidget(self.editor)
        split.addWidget(self.output)
        split.setSizes([440, 105])
        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.drain)
        self.process.finished.connect(self.finished)
        self.process.errorOccurred.connect(self.error)
        self.draft()
        self.editor.document().setModified(False)
        self.prompt.selectAll()
        self.prompt.setFocus()

    def grow(self):
        if not hasattr(self, "grow_dialog"):
            self.grow_dialog = Grow(self)
        dialog = self.grow_dialog
        if dialog.exec():
            result = dialog.result
            self.replace_code(result.code)
            self.status.setText(f"Pandora  /  {result.attempts:,} candidates  ·  Run checks your examples.")
            dialog.invalidate()

    def refresh(self):
        names = [p for p, k in self.brain.examples.items() if k not in self.brain.seeds]
        aliases = self.brain.aliases
        self.memory.setText(f"{len(names)} lessons · {len(aliases)} phrases")
        self.memory.setEnabled(bool(names or aliases))
        self.lessons.clear()
        for phrase in names:
            action = self.lessons.addAction(self.brain.examples[phrase])
            action.triggered.connect(lambda checked=False, p=phrase: self.prompt.setText(p))
        if aliases:
            self.lessons.addSection("Reviewed phrases")
        for phrase, target in aliases.items():
            action = self.lessons.addAction(f"{phrase} → {target}")
            action.triggered.connect(lambda checked=False, p=phrase: self.select_phrase(p))
        choices = QCompleter(names + list(aliases), self.prompt)
        choices.setCaseSensitivity(Qt.CaseInsensitive)
        self.prompt.setCompleter(choices)

    def select_phrase(self, phrase):
        self.reviewed.setChecked(True)
        self.prompt.setText(phrase)

    def teach_phrase(self):
        phrase = normalize(self.prompt.text())
        targets = sorted(self.brain.source.keys() | self.brain.edits.keys())
        previous = self.brain.aliases.get(phrase)
        if previous:
            targets.append("Forget this phrase")
        target, ok = QInputDialog.getItem(
            self, "Teach phrase", f"Link “{phrase}” to a starter or lesson",
            targets, targets.index(previous) if previous in targets else 0, False)
        if not ok:
            return
        try:
            if target == "Forget this phrase":
                self.brain.forget_phrase(phrase)
                self.status.setText(f"Forgot the link for “{phrase}”.")
            else:
                self.brain.teach_phrase(phrase, target)
                self.select_phrase(phrase)
                self.status.setText(f"Linked “{phrase}” to {target}. Reviewed only is on.")
            self.refresh()
        except ValueError as exc:
            self.status.setText(str(exc))

    def draft(self, append=False):
        try:
            code, keys, evidence = self.brain.plan(
                self.prompt.text(), self.editor.toPlainText() if append else "",
                reviewed=self.reviewed.isChecked())
        except (ValueError, SyntaxError) as exc:
            self.status.setText(str(exc))
            return
        self.replace_code(code)
        details = "".join(f"\nSuggested {key} from " + " · ".join(support) for key, support in evidence)
        self.status.setText("Python    /    " + "   +   ".join(keys) + "     ·     Review before running" + details)

    def replace_code(self, code):
        cursor = self.editor.textCursor()
        cursor.select(QTextCursor.Document)
        cursor.insertText(code)
        self.baseline = code
        self.editor.moveCursor(QTextCursor.Start)

    def teach(self, edit=False):
        phrase = self.prompt.text().strip()
        subject = "one changed block" if edit else "the entire editor"
        if QMessageBox.question(self, "Teach locally",
                f"Save {subject} as “{phrase}”? This replaces any lesson with that name.") != QMessageBox.Yes:
            return
        try:
            self.brain.teach(phrase, self.editor.toPlainText(), self.baseline if edit else None)
            self.refresh()
            action = "+ Add" if edit else "Draft"
            self.status.setText(f"Taught “{phrase}” locally. Use {action} to recall it.")
        except (ValueError, SyntaxError) as exc:
            self.status.setText(str(exc))

    def discard(self):
        return (not self.editor.document().isModified() or
                QMessageBox.question(self, "Unsaved Python", "Discard unsaved editor changes?") == QMessageBox.Yes)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Python", "", "Python (*.py)")
        if path and self.discard():
            try:
                code = Path(path).read_text(encoding="utf-8-sig")
            except (OSError, UnicodeError) as exc:
                self.status.setText(str(exc))
                return
            self.path = Path(path)
            self.editor.setPlainText(code)
            self.baseline = code
            self.status.setText(path)

    def save(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Python", str(self.path or "studio.py"), "Python (*.py)")
        if path:
            try:
                Path(path).write_text(self.editor.toPlainText(), encoding="utf8")
            except OSError as exc:
                self.status.setText(str(exc))
                return
            self.path = Path(path)
            self.editor.document().setModified(False)
            self.status.setText(path)

    def run(self):
        if self.process.state() != QProcess.NotRunning:
            return
        script = Path(self.scratch.name) / "preview.py"
        script.write_text(self.editor.toPlainText(), encoding="utf8")
        self.output.setPlainText("Running  /  " + str(script))
        self.run_button.setEnabled(False)
        self.stop.setEnabled(True)
        self.process.setWorkingDirectory(str(self.path.parent if self.path else script.parent))
        self.process.start(sys.executable, ["-X", "utf8", "-u", str(script)])

    def drain(self):
        data = bytes(self.process.readAllStandardOutput()).decode("utf8", "replace")
        if data:
            self.output.appendPlainText(data.rstrip())

    def error(self, reason):
        if reason == QProcess.FailedToStart:
            self.finished(-1)
            self.output.appendPlainText(self.process.errorString())

    def finished(self, code):
        self.drain()
        self.output.appendPlainText(f"Exited  /  {code}")
        self.run_button.setEnabled(True)
        self.stop.setEnabled(False)

    def closeEvent(self, event):
        if not self.discard():
            event.ignore()
            return
        if self.process.state() != QProcess.NotRunning:
            self.process.kill()
            self.process.waitForFinished()
        self.brain.db.close()
        self.scratch.cleanup()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Monkeys")
    window = Studio(Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)))
    window.show()
    sys.exit(app.exec())
