"""Interactive examples stay in the studio until you choose to remember a result."""
import json
from PySide6.QtCore import QThread, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QPlainTextEdit, QPushButton, QVBoxLayout,
)
from pandora.synthesis import column, expand, parse, solve


DEMOS = {
    "Numbers": ("price(x)", "[1] -> 4\n[3] -> 10\n[-2] -> -5\n[5] -> 16"),
    "Text": ("slug(text)", '[" Hi YOU "] -> "hi-you"\n["FOX"] -> "fox"\n[" A b C"] -> "a-b-c"'),
    "Lists": ("energy(xs)", "[[1,-2,3]] -> 10\n[[-1,4]] -> 16\n[[]] -> 0"),
    "Two inputs": ("gap(x, y)", "[1,3] -> 2\n[4,-1] -> 5\n[-3,-7] -> 4\n[6,6] -> 0"),
}


class Search(QThread):
    def __init__(self, signature, examples, memory):
        super().__init__()
        self.inputs = signature, examples, memory
        self.result = None
        self.error = ""

    def run(self):
        try:
            self.result = solve(*self.inputs)
        except Exception as exc:
            self.error = str(exc)


class Grow(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.brain = parent.brain
        self.setWindowTitle("Grow Python  /  Pandora")
        self.resize(690, 620)
        self.job = self.result = None
        box = QVBoxLayout(self)
        box.setSpacing(10)
        head = QHBoxLayout()
        box.addLayout(head)
        head.addWidget(QLabel("Function"))
        self.signature = QLineEdit()
        head.addWidget(self.signature, 1)
        self.demos = QComboBox()
        self.demos.addItems(DEMOS)
        head.addWidget(self.demos)
        box.addWidget(QLabel("Examples     •     [arguments] -> result     •     JSON, one per line"))
        self.examples = QPlainTextEdit()
        box.addWidget(self.examples, 2)
        row = QHBoxLayout()
        box.addLayout(row)
        self.reuse = QCheckBox("Reuse remembered operations")
        self.reuse.setChecked(True)
        row.addWidget(self.reuse)
        row.addStretch()
        self.search = QPushButton("Find code", objectName="main")
        row.addWidget(self.search)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        box.addWidget(self.status)
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setPlaceholderText("Your function will appear here. Add a distinguishing example if it guesses wrong.")
        box.addWidget(self.preview, 2)
        probe = QHBoxLayout()
        box.addLayout(probe)
        self.inputs = QLineEdit()
        self.inputs.setPlaceholderText("Fresh arguments, e.g. [12]")
        self.check = QPushButton("Try input")
        probe.addWidget(self.inputs)
        probe.addWidget(self.check)
        self.answer = QLineEdit()
        self.answer.setReadOnly(True)
        self.answer.setPlaceholderText("Prediction")
        probe.addWidget(self.answer)
        self.check.clicked.connect(self.predict)
        self.inputs.textChanged.connect(self.answer.clear)
        self.inputs.returnPressed.connect(self.predict)
        actions = QHBoxLayout()
        box.addLayout(actions)
        self.remember = QCheckBox("Remember this operation")
        actions.addWidget(self.remember)
        actions.addStretch()
        self.use = QPushButton("Replace editor", objectName="main")
        for button in (self.search, self.check, self.use):
            button.setAutoDefault(False)
        actions.addWidget(self.use)
        self.search.clicked.connect(self.start)
        self.use.clicked.connect(self.accept)
        self.demos.activated.connect(self.demo)
        self.signature.textChanged.connect(self.invalidate)
        self.examples.textChanged.connect(self.invalidate)
        self.reuse.toggled.connect(self.invalidate)
        self.demo()

    def demo(self):
        sig, examples = DEMOS[self.demos.currentText()]
        self.signature.setText(sig)
        self.examples.setPlainText(examples)

    def invalidate(self):
        self.result = None
        self.use.setEnabled(False)
        self.check.setEnabled(False)
        self.answer.clear()
        self.remember.setChecked(False)
        self.remember.setEnabled(False)
        self.preview.clear()
        labels = [r[0] for r in self.brain.operations()]
        self.status.setText("Available operations  /  " + (", ".join(labels) or "No saved operations yet"))

    def start(self):
        self.invalidate()
        self.status.setText("Searching locally…")
        self.job = Search(self.signature.text(), self.examples.toPlainText(),
                          self.brain.operations() if self.reuse.isChecked() else ())
        for widget in (self.search, self.signature, self.examples, self.demos, self.reuse):
            widget.setEnabled(False)
        self.job.finished.connect(self.finish)
        self.job.start()

    def finish(self):
        for widget in (self.search, self.signature, self.examples, self.demos, self.reuse):
            widget.setEnabled(True)
        self.result = r = self.job.result
        if not r:
            self.status.setText(self.job.error)
            return
        via = ", ".join(dict.fromkeys(r.used)) or "base operations"
        self.status.setText(f"{r.attempts:,} candidates  /  {via}  /  Check on fresh inputs.")
        self.preview.setPlainText(r.code)
        self.use.setEnabled(True)
        self.check.setEnabled(True)
        self.remember.setEnabled("," not in self.signature.text() and isinstance(r.tree, list))

    def predict(self):
        if not self.result:
            return
        try:
            _, names, rows = parse(self.signature.text(), self.examples.toPlainText())
            xs = json.loads(self.inputs.text())
            if type(xs) is not list or len(xs) != len(names):
                raise ValueError(f"Expected {len(names)} arguments inside [].")
            for i, x in enumerate(xs):
                column([x, *(args[i] for args, _ in rows)])
            answer = expand(self.result.tree, xs)
            self.answer.setText(json.dumps(answer))
        except (ArithmeticError, ValueError, TypeError, IndexError, RecursionError) as exc:
            self.answer.setText(str(exc))

    def reject(self):
        if not self.job or not self.job.isRunning():
            super().reject()

    def accept(self):
        if self.result is None:
            return
        if self.remember.isChecked():
            try:
                self.brain.remember(self.signature.text(), self.examples.toPlainText(), self.result)
            except ValueError as exc:
                self.status.setText(str(exc))
                return
        super().accept()
