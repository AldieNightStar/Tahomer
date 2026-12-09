import tkinter as tk
from collections.abc import Callable
from tkinter import ttk
from typing import Literal, cast

WHEEL_EVENTS = ("<MouseWheel>", "<Button-4>", "<Button-5>")
BUTTON_PADDING = 3
Side = Literal["left", "right", "top", "bottom"]
LINUX_WHEEL_UP = 4
LINUX_WHEEL_DOWN = 5


def addButton(
    parent: tk.Misc, text: str, command: Callable[[], None], side: Side = "left"
) -> ttk.Button:
    button = ttk.Button(parent, text=text, command=command)
    button.pack(side=side, padx=BUTTON_PADDING)
    return button


def setEnabled(widget: ttk.Widget, enabled: bool) -> None:
    widget.state(["!disabled"] if enabled else ["disabled"])


def firstSelectedIndex(listbox: tk.Listbox) -> int | None:
    selection = cast(tuple[int, ...], listbox.curselection())  # type: ignore[no-untyped-call]
    if len(selection) == 0:
        return None
    return selection[0]


def linkScrollbar(scrollbar: ttk.Scrollbar, view: tk.Listbox | tk.Canvas) -> None:
    scrollbar.configure(command=view.yview)  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]


def bindWheel(widget: tk.Misc, handler: Callable[[tk.Event], None]) -> None:
    for eventName in WHEEL_EVENTS:
        widget.bind(eventName, handler)


def wheelSteps(event: tk.Event) -> int:
    if event.num == LINUX_WHEEL_UP:
        return -1
    if event.num == LINUX_WHEEL_DOWN:
        return 1
    return -1 if event.delta > 0 else 1
