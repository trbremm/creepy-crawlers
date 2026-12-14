def build(layout):
    """notes | notebook | write a note | scratchpad | text editor | memo"""
    from PySide6.QtWidgets import QPlainTextEdit, QLabel

    pad = QPlainTextEdit()
    pad.setPlaceholderText("Write something…")
    count = QLabel("0 words")
    pad.textChanged.connect(lambda: count.setText(f"{len(pad.toPlainText().split())} words"))
    layout.addWidget(pad)
    layout.addWidget(count)
