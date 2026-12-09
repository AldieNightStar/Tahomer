import tkinter as tk
from collections.abc import Callable, Sequence
from tkinter import ttk

from tahomer.ui.widgets import firstSelectedIndex, linkScrollbar

LIST_WIDTH = 32
LIST_PADDING = 6
TITLE_TEXT = "Folders"
EMPTY_TEXT = "No PNG files found in this project"
TITLE_FONT = ("TkDefaultFont", 10, "bold")


class CategoryList(ttk.Frame):
    def __init__(self, parent: tk.Misc, onChange: Callable[[str], None]) -> None:
        super().__init__(parent, padding=LIST_PADDING)
        self._onChange = onChange
        self._names: tuple[str, ...] = ()
        self._labels: tuple[str, ...] = ()
        self._selected: str | None = None
        self._title = ttk.Label(self, text=TITLE_TEXT, font=TITLE_FONT)
        self._title.pack(anchor="w", pady=(0, LIST_PADDING))
        self._listbox = self._buildListbox()

    @property
    def selected(self) -> str | None:
        return self._selected

    def setCategories(self, counts: Sequence[tuple[str, int]]) -> None:
        self._names = tuple(name for name, _ in counts)
        if self._selected not in self._names:
            self._selected = None
        labels = tuple(f"{name} ({count})" for name, count in counts)
        if labels != self._labels:
            self._labels = labels
            self._fill()
        self._title.configure(text=TITLE_TEXT if self._names else EMPTY_TEXT)

    def _buildListbox(self) -> tk.Listbox:
        holder = ttk.Frame(self)
        holder.pack(fill="both", expand=True)
        scrollbar = ttk.Scrollbar(holder, orient="vertical")
        listbox = tk.Listbox(
            holder,
            width=LIST_WIDTH,
            exportselection=False,
            activestyle="none",
            yscrollcommand=scrollbar.set,
        )
        linkScrollbar(scrollbar, listbox)
        scrollbar.pack(side="right", fill="y")
        listbox.pack(side="left", fill="both", expand=True)
        listbox.bind("<<ListboxSelect>>", lambda event: self._handleSelect())
        return listbox

    def _fill(self) -> None:
        self._listbox.delete(0, "end")
        for label in self._labels:
            self._listbox.insert("end", label)
        if self._selected is not None:
            self._listbox.selection_set(self._names.index(self._selected))

    def _handleSelect(self) -> None:
        index = firstSelectedIndex(self._listbox)
        if index is None:
            return
        self._selected = self._names[index]
        self._onChange(self._selected)
