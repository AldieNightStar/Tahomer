import tkinter as tk
from tkinter import ttk

from tahomer.ui.widgets import BUTTON_PADDING, addButton, setEnabled


class PageBar(ttk.Frame):
    def __init__(self, parent, onPrevious, onNext):
        super().__init__(parent, padding=BUTTON_PADDING)
        self._label = tk.StringVar()
        self._previous = addButton(self, "< Previous", onPrevious)
        ttk.Label(self, textvariable=self._label).pack(side="left", padx=BUTTON_PADDING)
        self._next = addButton(self, "Next >", onNext)

    def setState(self, page, pageCount):
        self._label.set(f"Page {page + 1} / {pageCount}")
        setEnabled(self._previous, page > 0)
        setEnabled(self._next, page < pageCount - 1)
