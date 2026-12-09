import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from tkinter import ttk

from tahomer.double_click import DoubleClickAction
from tahomer.library import FrameFile
from tahomer.paging import clampPage, pageCount, slicePage
from tahomer.thumbnails import ThumbnailCache
from tahomer.ui.category_list import CategoryList
from tahomer.ui.page_bar import PageBar
from tahomer.ui.thumbnail_grid import ThumbnailGrid
from tahomer.ui.widgets import addButton

TOOLBAR_PADDING = 6
ENTRY_PADDING = 4
CHOOSE_CATEGORY_TEXT = "Choose a folder on the left"
CHOOSE_CATEGORY_FIRST = "Choose a folder first"


@dataclass(frozen=True)
class ProjectViewActions:
    categories: Callable[[], tuple[tuple[str, int], ...]]
    search: Callable[[str, str | None], tuple[FrameFile, ...]]
    openText: Callable[[str, str | None], bool]
    editKra: Callable[[FrameFile], bool]
    doubleClickAction: Callable[[], DoubleClickAction]
    compileKra: Callable[[FrameFile], None]
    deleteKra: Callable[[FrameFile], None]
    editSvg: Callable[[FrameFile, bool], bool]
    compileSvg: Callable[[FrameFile], None]
    deleteSvg: Callable[[FrameFile], None]
    export: Callable[[Sequence[FrameFile]], None]
    delete: Callable[[FrameFile], None]
    refresh: Callable[[], None]
    back: Callable[[], None]
    say: Callable[[str], None]


class ProjectView(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        cache: ThumbnailCache,
        thumbnailSize: int,
        pageSize: int,
        actions: ProjectViewActions,
    ) -> None:
        super().__init__(parent)
        self._actions = actions
        self._pageSize = pageSize
        self._query = tk.StringVar()
        self._count = tk.StringVar()
        self._appliedQuery = ""
        self._results: tuple[FrameFile, ...] = ()
        self._page = 0
        self._buildToolbar()
        self._buildBody(cache, thumbnailSize)
        self._showResults()
        self._entry.focus_set()

    def refresh(self) -> None:
        self._actions.refresh()
        self._showResults()

    def _buildToolbar(self) -> None:
        bar = ttk.Frame(self, padding=TOOLBAR_PADDING)
        bar.pack(side="top", fill="x")
        addButton(bar, "< Projects", self._actions.back)
        ttk.Label(bar, text="Frame:").pack(side="left", padx=ENTRY_PADDING)
        self._entry = ttk.Entry(bar, textvariable=self._query)
        self._entry.pack(side="left", fill="x", expand=True)
        self._entry.bind("<Return>", lambda event: self._search())
        self._entry.bind("<Escape>", lambda event: self._clearSearch())
        addButton(bar, "Search", self._search)
        ttk.Label(bar, textvariable=self._count).pack(side="left", padx=ENTRY_PADDING)
        addButton(bar, "Edit in Krita", self._openCurrent)
        addButton(bar, "Copy name", self._copySelectedName)
        addButton(bar, "Refresh", self.refresh)
        addButton(bar, "Export results...", self._exportResults)

    def _buildBody(self, cache: ThumbnailCache, thumbnailSize: int) -> None:
        self._categories = CategoryList(self, self._onCategoryChosen)
        self._categories.pack(side="left", fill="y")
        content = ttk.Frame(self)
        content.pack(side="left", fill="both", expand=True)
        self._pageBar = PageBar(content, lambda: self._turnPage(-1), lambda: self._turnPage(1))
        self._pageBar.pack(side="bottom", fill="x")
        self._grid = ThumbnailGrid(
            content, cache, thumbnailSize, self._activate, self._showMenu
        )
        self._grid.pack(side="top", fill="both", expand=True)

    def _activate(self, frameFile: FrameFile) -> None:
        action = self._actions.doubleClickAction()
        if action is DoubleClickAction.INKSCAPE:
            self._actions.editSvg(frameFile, False)
        elif action is DoubleClickAction.COPY_NAME:
            self._copyToClipboard(frameFile.frameId.label)
        else:
            self._actions.editKra(frameFile)

    def _onCategoryChosen(self, name: str) -> None:
        self._page = 0
        self._showResults()

    def _search(self) -> None:
        if self._categories.selected is None:
            self._actions.say(CHOOSE_CATEGORY_FIRST)
            return
        self._appliedQuery = self._query.get()
        self._page = 0
        self._showResults()

    def _clearSearch(self) -> None:
        self._query.set("")
        self._search()

    def _showResults(self) -> None:
        self._categories.setCategories(self._actions.categories())
        self._results = self._findResults()
        self._page = clampPage(self._page, len(self._results), self._pageSize)
        self._renderPage()

    def _findResults(self) -> tuple[FrameFile, ...]:
        category = self._categories.selected
        if category is None:
            return ()
        return self._actions.search(self._appliedQuery, category)

    def _renderPage(self) -> None:
        files = slicePage(self._results, self._page, self._pageSize)
        self._grid.setFiles(files)
        self._pageBar.setState(self._page, pageCount(len(self._results), self._pageSize))
        self._count.set(self._describeResults())

    def _describeResults(self) -> str:
        if self._categories.selected is None:
            return CHOOSE_CATEGORY_TEXT
        return f"{len(self._results)} results"

    def _turnPage(self, step: int) -> None:
        self._page = clampPage(self._page + step, len(self._results), self._pageSize)
        self._renderPage()

    def _openCurrent(self) -> None:
        category = self._categories.selected
        text = self._query.get().strip()
        if category is None:
            self._actions.say(CHOOSE_CATEGORY_FIRST)
        elif text != "":
            self._actions.openText(text, category)
        elif self._grid.selectedFile is not None:
            self._actions.editKra(self._grid.selectedFile)

    def _exportResults(self) -> None:
        self._actions.export(self._results)

    def _copySelectedName(self) -> None:
        selected = self._grid.selectedFile
        if selected is not None:
            self._copyToClipboard(selected.frameId.label)

    def _copyToClipboard(self, text: str) -> None:
        self.clipboard_clear()
        self.clipboard_append(text)
        self._actions.say(f"Copied {text}")

    def _showMenu(self, frameFile: FrameFile, event: tk.Event) -> None:
        menu = tk.Menu(self, tearoff=False)
        self._addEditItems(menu, frameFile)
        menu.add_separator()
        self._addCopyItems(menu, frameFile)
        menu.add_separator()
        menu.add_command(label="Delete...", command=lambda: self._actions.delete(frameFile))
        menu.tk_popup(event.x_root, event.y_root)

    def _addEditItems(self, menu: tk.Menu, frameFile: FrameFile) -> None:
        actions = self._actions
        menu.add_command(label="Edit in Krita", command=lambda: actions.editKra(frameFile))
        menu.add_command(label="Compile from KRA", command=lambda: actions.compileKra(frameFile))
        menu.add_command(label="Delete KRA...", command=lambda: actions.deleteKra(frameFile))
        menu.add_separator()
        menu.add_command(label="Edit SVG", command=lambda: actions.editSvg(frameFile, False))
        menu.add_command(
            label="Edit SVG with image", command=lambda: actions.editSvg(frameFile, True)
        )
        menu.add_command(label="Compile from SVG", command=lambda: actions.compileSvg(frameFile))
        menu.add_command(label="Delete SVG...", command=lambda: actions.deleteSvg(frameFile))

    def _addCopyItems(self, menu: tk.Menu, frameFile: FrameFile) -> None:
        menu.add_command(label="Copy name", command=lambda: self._copyToClipboard(frameFile.frameId.label))
        menu.add_command(label="Copy file name", command=lambda: self._copyToClipboard(frameFile.path.name))
        menu.add_command(label="Copy path", command=lambda: self._copyToClipboard(str(frameFile.path)))
