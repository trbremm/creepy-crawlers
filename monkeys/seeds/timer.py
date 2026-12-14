def build(layout):
    """timer | countdown | focus clock | pomodoro | count down seconds"""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QSpinBox, QPushButton

    seconds = QSpinBox()
    seconds.setRange(0, 86400)
    seconds.setSuffix(" seconds")
    seconds.setValue(60)
    toggle = QPushButton("Start")
    clock = QTimer(seconds)

    def pause():
        clock.stop()
        toggle.setText("Start")

    def tick():
        seconds.setValue(seconds.value() - 1)
        if not seconds.value():
            pause()
            toggle.setText("Done")

    def switch():
        if clock.isActive():
            pause()
        elif seconds.value():
            toggle.setText("Pause")
            clock.start(1000)

    clock.timeout.connect(tick)
    toggle.clicked.connect(switch)
    layout.addWidget(seconds)
    layout.addWidget(toggle)
