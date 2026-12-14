def build(layout):
    """counter | count clicks | tally points | score keeper | clicker"""
    from PySide6.QtWidgets import QLabel, QPushButton, QHBoxLayout

    total = QLabel("0")
    layout.addWidget(total)
    row = QHBoxLayout()
    layout.addLayout(row)
    for label, delta in [("−", -1), ("+", 1), ("Reset", 0)]:
        button = QPushButton(label)
        button.clicked.connect(lambda checked=False, n=delta:
                               total.setText(str(int(total.text()) + n if n else 0)))
        row.addWidget(button)
