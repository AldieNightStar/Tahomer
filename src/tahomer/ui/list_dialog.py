import tkinter as tk
from collections.abc import Sequence
from tkinter import ttk

from tahomer.ui.widgets import BUTTON_PADDING, addButton, linkScrollbar

DIALOG_PADDING = 10
LIST_HEIGHT = 16
LIST_WIDTH = 70
MESSAGE_WRAP = 520
CANCEL_TEXT = "Cancel"


class ListDialog(tk.Toplevel):
    def __init__(
        self,
        parent: tk.Tk | tk.Toplevel,
        title: str,
        message: str,
        lines: Sequence[str],
        confirmText: str,
    ) -> None:
        super().__init__(parent)
        self.title(title)
        self.transient(parent)
        self.confirmed = False
        self._buildBody(message, lines)
        self._buildButtons(confirmText)
        self.protocol("WM_DELETE_WINDOW", self._cancel)
        self.wait_visibility()
        self.grab_set()

    def _buildBody(self, message: str, lines: Sequence[str]) -> None:
        body = ttk.Frame(self, padding=DIALOG_PADDING)
        body.pack(side="top", fill="both", expand=True)
        ttk.Label(body, text=message, wraplength=MESSAGE_WRAP).pack(anchor="w")
        holder = ttk.Frame(body)
        holder.pack(fill="both", expand=True, pady=DIALOG_PADDING)
        scrollbar = ttk.Scrollbar(holder, orient="vertical")
        listbox = tk.Listbox(
            holder, width=LIST_WIDTH, height=LIST_HEIGHT, yscrollcommand=scrollbar.set
        )
        linkScrollbar(scrollbar, listbox)
        scrollbar.pack(side="right", fill="y")
        listbox.pack(side="left", fill="both", expand=True)
        for line in lines:
            listbox.insert("end", line)

    def _buildButtons(self, confirmText: str) -> None:
        bar = ttk.Frame(self, padding=BUTTON_PADDING)
        bar.pack(side="bottom", fill="x")
        addButton(bar, CANCEL_TEXT, self._cancel, side="right")
        addButton(bar, confirmText, self._confirm, side="right")

    def _confirm(self) -> None:
        self.confirmed = True
        self.destroy()

    def _cancel(self) -> None:
        self.destroy()


def askConfirmList(
    parent: tk.Tk | tk.Toplevel, title: str, message: str, lines: Sequence[str], confirmText: str
) -> bool:
    dialog = ListDialog(parent, title, message, lines, confirmText)
    dialog.wait_window()
    return dialog.confirmed
