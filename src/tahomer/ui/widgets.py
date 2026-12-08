from tkinter import ttk

WHEEL_EVENTS = ("<MouseWheel>", "<Button-4>", "<Button-5>")
BUTTON_PADDING = 3
LINUX_WHEEL_UP = 4
LINUX_WHEEL_DOWN = 5


def addButton(parent, text, command, side="left"):
    button = ttk.Button(parent, text=text, command=command)
    button.pack(side=side, padx=BUTTON_PADDING)
    return button


def setEnabled(widget, enabled):
    widget.state(["!disabled"] if enabled else ["disabled"])


def bindWheel(widget, handler):
    for eventName in WHEEL_EVENTS:
        widget.bind(eventName, handler)


def wheelSteps(event):
    if event.num == LINUX_WHEEL_UP:
        return -1
    if event.num == LINUX_WHEEL_DOWN:
        return 1
    return -1 if event.delta > 0 else 1
