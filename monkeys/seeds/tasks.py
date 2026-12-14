def build(layout):
    """todo | to do list | checklist | tasks | shopping list | task tracker"""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLineEdit, QListWidget, QListWidgetItem, QPushButton

    entry = QLineEdit(placeholderText="New task · press Enter")
    tasks = QListWidget()
    clear = QPushButton("Clear completed")

    def add():
        if entry.text().strip():
            item = QListWidgetItem(entry.text().strip(), tasks)
            item.setCheckState(Qt.Unchecked)
            entry.clear()

    def prune():
        for i in reversed(range(tasks.count())):
            if tasks.item(i).checkState() == Qt.Checked:
                tasks.takeItem(i)

    entry.returnPressed.connect(add)
    clear.clicked.connect(prune)
    for widget in (entry, tasks, clear):
        layout.addWidget(widget)
