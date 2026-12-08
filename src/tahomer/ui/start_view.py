import tkinter as tk
from tkinter import ttk

from tahomer.ui.widgets import addButton

VIEW_PADDING = 16
TITLE_FONT = ("TkDefaultFont", 14, "bold")
LIST_HEIGHT = 12
EMPTY_TEXT = "No recent projects yet. Click Browse to pick your project folder."


class StartView(ttk.Frame):
    def __init__(self, parent, projects, onOpen, onBrowse):
        super().__init__(parent, padding=VIEW_PADDING)
        self._projects = tuple(projects)
        self._onOpen = onOpen
        ttk.Label(self, text="Recent projects", font=TITLE_FONT).pack(anchor="w")
        self._list = self._buildList()
        self._buildButtons(onBrowse)

    def _buildList(self):
        if len(self._projects) == 0:
            ttk.Label(self, text=EMPTY_TEXT).pack(anchor="w", pady=VIEW_PADDING)
        listbox = tk.Listbox(self, height=LIST_HEIGHT, activestyle="dotbox")
        for project in self._projects:
            listbox.insert("end", project)
        listbox.bind("<Double-Button-1>", lambda event: self._openSelected())
        listbox.bind("<Return>", lambda event: self._openSelected())
        listbox.pack(fill="both", expand=True, pady=VIEW_PADDING)
        self._selectFirst(listbox)
        return listbox

    def _selectFirst(self, listbox):
        if len(self._projects) > 0:
            listbox.selection_set(0)
            listbox.focus_set()

    def _buildButtons(self, onBrowse):
        bar = ttk.Frame(self)
        bar.pack(fill="x")
        addButton(bar, "Open", self._openSelected)
        addButton(bar, "Browse...", onBrowse)

    def _openSelected(self):
        selection = self._list.curselection()
        if len(selection) > 0:
            self._onOpen(self._projects[selection[0]])
