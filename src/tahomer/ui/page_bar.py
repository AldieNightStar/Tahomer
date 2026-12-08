import tkinter as tk
from collections.abc import Callable
from tkinter import ttk

from tahomer.ui.widgets import BUTTON_PADDING, addButton, setEnabled


class PageBar(ttk.Frame):
    def __init__(
        self, parent: tk.Misc, onPrevious: Callable[[], None], onNext: Callable[[], None]
    ) -> None:
        super().__init__(parent, padding=BUTTON_PADDING)
        self._label = tk.StringVar()
        self._previous = addButton(self, "< Previous", onPrevious)
        ttk.Label(self, textvariable=self._label).pack(side="left", padx=BUTTON_PADDING)
        self._next = addButton(self, "Next >", onNext)

    def setState(self, page: int, pageCount: int) -> None:
        self._label.set(f"Page {page + 1} / {pageCount}")
        setEnabled(self._previous, page > 0)
        setEnabled(self._next, page < pageCount - 1)
