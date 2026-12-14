def build(layout):
    """roll dice | die | random number | dice roller"""
    from random import randint
    from PySide6.QtWidgets import QPushButton

    roll = QPushButton("Roll a die")
    roll.clicked.connect(lambda: roll.setText(f"Rolled {randint(1, 6)}  ·  Roll again"))
    layout.addWidget(roll)
