import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import Callable

from tahomer.ui.thumbnail_grid import ThumbnailGrid
from tahomer.ui.widgets import addButton

TOOLBAR_PADDING = 6
ENTRY_PADDING = 4


@dataclass(frozen=True)
class ProjectViewActions:
    search: Callable
    openText: Callable
    openFile: Callable
    export: Callable
    refresh: Callable
    back: Callable
    say: Callable


class ProjectView(ttk.Frame):
    def __init__(self, parent, cache, thumbnailSize, actions):
        super().__init__(parent)
        self._actions = actions
        self._query = tk.StringVar()
        self._count = tk.StringVar()
        self._shown = ()
        self._buildToolbar()
        self._grid = ThumbnailGrid(self, cache, thumbnailSize, actions.openFile, self._showMenu)
        self._grid.pack(side="top", fill="both", expand=True)
        self._query.trace_add("write", lambda *args: self._applyFilter())
        self._applyFilter()
        self._entry.focus_set()

    def refresh(self):
        self._actions.refresh()
        self._applyFilter()

    def _buildToolbar(self):
        bar = ttk.Frame(self, padding=TOOLBAR_PADDING)
        bar.pack(side="top", fill="x")
        addButton(bar, "< Projects", self._actions.back)
        ttk.Label(bar, text="Frame:").pack(side="left", padx=ENTRY_PADDING)
        self._entry = ttk.Entry(bar, textvariable=self._query)
        self._entry.pack(side="left", fill="x", expand=True)
        self._entry.bind("<Return>", lambda event: self._openCurrent())
        self._entry.bind("<Escape>", lambda event: self._query.set(""))
        ttk.Label(bar, textvariable=self._count).pack(side="left", padx=ENTRY_PADDING)
        addButton(bar, "Open in editor", self._openCurrent)
        addButton(bar, "Copy name", self._copySelectedName)
        addButton(bar, "Refresh", self.refresh)
        addButton(bar, "Export shown...", self._exportShown)

    def _applyFilter(self):
        self._shown = self._actions.search(self._query.get())
        self._grid.setFiles(self._shown)
        self._count.set(f"{len(self._shown)} shown")

    def _openCurrent(self):
        text = self._query.get().strip()
        if text != "":
            self._actions.openText(text)
        elif self._grid.selectedFile is not None:
            self._actions.openFile(self._grid.selectedFile)

    def _exportShown(self):
        self._actions.export(self._shown)

    def _copySelectedName(self):
        selected = self._grid.selectedFile
        if selected is not None:
            self._copyToClipboard(selected.frameId.label)

    def _copyToClipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self._actions.say(f"Copied {text}")

    def _showMenu(self, frameFile, event):
        menu = tk.Menu(self, tearoff=False)
        menu.add_command(label="Open in editor", command=lambda: self._actions.openFile(frameFile))
        menu.add_command(label="Copy name", command=lambda: self._copyToClipboard(frameFile.frameId.label))
        menu.add_command(label="Copy file name", command=lambda: self._copyToClipboard(frameFile.path.name))
        menu.add_command(label="Copy path", command=lambda: self._copyToClipboard(str(frameFile.path)))
        menu.tk_popup(event.x_root, event.y_root)
