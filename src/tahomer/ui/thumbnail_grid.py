import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from tkinter import ttk

from tahomer.library import FrameFile
from tahomer.thumbnails import ThumbnailCache
from tahomer.ui.widgets import bindWheel, linkScrollbar, wheelSteps

CELL_PADDING = 6
CELL_MARGIN = 3
CAPTION_HEIGHT = 40
SELECTED_BACKGROUND = "#bcd7ff"
FAILED_TEXT = "cannot preview"
WHEEL_PIXELS = 48
BATCH_SIZE = 1
BATCH_DELAY_MS = 1
CAPTION_FONT = ("TkDefaultFont", 9, "bold")
FILE_NAME_FONT = ("TkDefaultFont", 8)
FILE_NAME_COLOR = "#666666"


@dataclass(frozen=True)
class CellActions:
    onSelect: Callable[["ThumbnailCell"], None]
    onActivate: Callable[["ThumbnailCell"], None]
    onContext: Callable[["ThumbnailCell", tk.Event], None]
    onWheel: Callable[[tk.Event], None]


class ThumbnailCell(tk.Frame):
    def __init__(
        self, parent: tk.Misc, frameFile: FrameFile, size: int, actions: CellActions
    ) -> None:
        width = size + CELL_PADDING * 2
        height = size + CAPTION_HEIGHT + CELL_PADDING * 2
        super().__init__(parent, width=width, height=height)
        self.pack_propagate(False)
        self.frameFile = frameFile
        self._normalBackground = self.cget("background")
        self._picture = tk.Label(self)
        self._caption = tk.Label(self, text=frameFile.frameId.label, font=CAPTION_FONT)
        self._fileName = tk.Label(
            self, text=frameFile.path.name, font=FILE_NAME_FONT, fg=FILE_NAME_COLOR
        )
        self._packParts()
        self._bindEvents(actions)

    def setImage(self, image: tk.PhotoImage | None) -> None:
        if image is None:
            self._picture.configure(image="", text=FAILED_TEXT)
            return
        self._picture.configure(image=image, text="")

    def setSelected(self, selected: bool) -> None:
        color = SELECTED_BACKGROUND if selected else self._normalBackground
        for widget in self._parts():
            widget.configure(background=color)

    def _parts(self) -> tuple[tk.Frame | tk.Label, ...]:
        return (self, self._picture, self._caption, self._fileName)

    def _packParts(self) -> None:
        self._fileName.pack(side="bottom", fill="x")
        self._caption.pack(side="bottom", fill="x")
        self._picture.pack(side="top", fill="both", expand=True)

    def _bindEvents(self, actions: CellActions) -> None:
        for widget in self._parts():
            widget.bind("<Button-1>", lambda event: actions.onSelect(self))
            widget.bind("<Double-Button-1>", lambda event: actions.onActivate(self))
            widget.bind("<Button-3>", lambda event: actions.onContext(self, event))
            bindWheel(widget, actions.onWheel)


class ThumbnailGrid(ttk.Frame):
    def __init__(
        self,
        parent: tk.Misc,
        cache: ThumbnailCache,
        size: int,
        onActivate: Callable[[FrameFile], object],
        onContext: Callable[[FrameFile, tk.Event], None],
    ) -> None:
        super().__init__(parent)
        self._cache = cache
        self._cellWidth = size + CELL_PADDING * 2 + CELL_MARGIN * 2
        self._size = size
        self._onActivate = onActivate
        self._onContext = onContext
        self._cells: list[ThumbnailCell] = []
        self._pending: list[ThumbnailCell] = []
        self._selected: ThumbnailCell | None = None
        self._columns = 0
        self._generation = 0
        self._cellActions = CellActions(
            self._select, self._activate, self._openContext, self._scroll
        )
        self._buildCanvas()

    @property
    def selectedFile(self) -> FrameFile | None:
        if self._selected is None:
            return None
        return self._selected.frameFile

    def setFiles(self, frameFiles: Sequence[FrameFile]) -> None:
        if self._hasSamePaths(frameFiles):
            self._queueLoading()
            return
        self._rebuildCells(frameFiles)

    def destroy(self) -> None:
        self._generation += 1
        super().destroy()

    def _buildCanvas(self) -> None:
        self._canvas = tk.Canvas(self, highlightthickness=0, yscrollincrement=WHEEL_PIXELS)
        scrollbar = ttk.Scrollbar(self, orient="vertical")
        linkScrollbar(scrollbar, self._canvas)
        self._canvas.configure(yscrollcommand=scrollbar.set)
        self._inner = tk.Frame(self._canvas)
        self._canvas.create_window((0, 0), window=self._inner, anchor="nw")
        scrollbar.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)
        self._canvas.bind("<Configure>", lambda event: self._relayoutIfNeeded())
        self._inner.bind("<Configure>", lambda event: self._updateScrollRegion())
        bindWheel(self._canvas, self._scroll)
        bindWheel(self._inner, self._scroll)

    def _updateScrollRegion(self) -> None:
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _scroll(self, event: tk.Event) -> None:
        self._canvas.yview_scroll(wheelSteps(event), "units")

    def _hasSamePaths(self, frameFiles: Sequence[FrameFile]) -> bool:
        current = [cell.frameFile.path for cell in self._cells]
        return current == [frameFile.path for frameFile in frameFiles]

    def _rebuildCells(self, frameFiles: Sequence[FrameFile]) -> None:
        selectedPath = self._selectedPath()
        self._destroyCells()
        for frameFile in frameFiles:
            cell = ThumbnailCell(self._inner, frameFile, self._size, self._cellActions)
            self._cells.append(cell)
        self._columns = 0
        self._relayoutIfNeeded()
        self._restoreSelection(selectedPath)
        self._queueLoading()
        self._canvas.yview_moveto(0)

    def _destroyCells(self) -> None:
        for cell in self._cells:
            cell.destroy()
        self._cells = []
        self._selected = None

    def _selectedPath(self) -> Path | None:
        if self._selected is None:
            return None
        return self._selected.frameFile.path

    def _restoreSelection(self, path: Path | None) -> None:
        for cell in self._cells:
            if cell.frameFile.path == path:
                self._select(cell)

    def _relayoutIfNeeded(self) -> None:
        columns = max(1, self._canvas.winfo_width() // self._cellWidth)
        if columns == self._columns:
            return
        self._columns = columns
        for index, cell in enumerate(self._cells):
            cell.grid(
                row=index // columns, column=index % columns, padx=CELL_MARGIN, pady=CELL_MARGIN
            )

    def _select(self, cell: ThumbnailCell) -> None:
        if self._selected is not None:
            self._selected.setSelected(False)
        self._selected = cell
        cell.setSelected(True)

    def _activate(self, cell: ThumbnailCell) -> None:
        self._onActivate(cell.frameFile)

    def _openContext(self, cell: ThumbnailCell, event: tk.Event) -> None:
        self._select(cell)
        self._onContext(cell.frameFile, event)

    def _queueLoading(self) -> None:
        self._generation += 1
        self._pending = list(self._cells)
        self._loadBatch(self._generation)

    def _loadBatch(self, generation: int) -> None:
        if generation != self._generation:
            return
        for _ in range(BATCH_SIZE):
            if len(self._pending) == 0:
                return
            self._loadCell(self._pending.pop(0))
        self.after(BATCH_DELAY_MS, self._loadBatch, generation)

    def _loadCell(self, cell: ThumbnailCell) -> None:
        cell.setImage(self._cache.get(cell.frameFile.path))
