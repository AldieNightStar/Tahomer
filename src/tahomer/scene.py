from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from tahomer.frames import FrameId
from tahomer.tahoma_project import findProjectRoot, readFolderAliases, resolveFolder
from tahomer.tnz_reader import CellRun, LevelInfo, readScene

PATTERN_MARK = ".."
FRAME_DIGITS = 4
PNG_SUFFIX = ".png"


@dataclass(frozen=True)
class SceneCell:
    row: int
    column: int
    frameId: FrameId
    path: Path


def _frameFileName(pattern: str, frame: int, letter: str) -> str:
    numbering = f".{frame:0{FRAME_DIGITS}d}{letter}."
    return pattern.replace(PATTERN_MARK, numbering, 1)


def _levelFolders(levels: dict[str, LevelInfo], scenePath: Path) -> dict[str, Path]:
    sceneFolder = scenePath.parent
    root = findProjectRoot(sceneFolder) or sceneFolder.parent
    aliases = readFolderAliases(root)
    folders: dict[str, Path] = {}
    for levelId, level in levels.items():
        folders[levelId] = resolveFolder(level.folder, root, sceneFolder, aliases)
    return folders


def _expandRun(run: CellRun, level: LevelInfo, folder: Path) -> list[SceneCell]:
    cells: list[SceneCell] = []
    for offset in range(run.count):
        frame = run.frame + offset * run.step
        path = folder / _frameFileName(level.pattern, frame, run.letter)
        cells.append(SceneCell(run.row + offset, run.column, FrameId(level.name, frame), path))
    return cells


def _expandRuns(
    runs: Iterable[CellRun], levels: dict[str, LevelInfo], folders: dict[str, Path]
) -> list[SceneCell]:
    cells: list[SceneCell] = []
    for run in runs:
        level = levels.get(run.levelId)
        if level is not None:
            cells.extend(_expandRun(run, level, folders[run.levelId]))
    return cells


class TnzScene:
    def __init__(self, cells: Iterable[SceneCell], nestedCells: Iterable[SceneCell] = ()) -> None:
        self._cells: dict[tuple[int, int], SceneCell] = {}
        for cell in cells:
            self._cells[(cell.row, cell.column)] = cell
        self._nestedCells = tuple(nestedCells)

    @staticmethod
    def load(path: str | Path) -> "TnzScene":
        scenePath = Path(path)
        data = readScene(scenePath)
        folders = _levelFolders(data.levels, scenePath)
        return TnzScene(
            _expandRuns(data.runs, data.levels, folders),
            _expandRuns(data.nestedRuns, data.levels, folders),
        )

    @property
    def cells(self) -> tuple[SceneCell, ...]:
        return tuple(sorted(self._cells.values(), key=lambda cell: (cell.column, cell.row)))

    def cellAt(self, row: int, column: int) -> SceneCell | None:
        return self._cells.get((row, column))

    def frameAt(self, row: int, column: int) -> FrameId | None:
        cell = self.cellAt(row, column)
        if cell is None:
            return None
        return cell.frameId

    def framePaths(self) -> dict[str, Path]:
        paths: dict[str, Path] = {}
        for cell in self._usedCells():
            paths[cell.frameId.label] = cell.path
        return paths

    def usedPngs(self) -> tuple[Path, ...]:
        found: set[Path] = set()
        for cell in self._usedCells():
            if cell.path.suffix.lower() == PNG_SUFFIX:
                found.add(cell.path)
        return tuple(sorted(found, key=lambda path: str(path).lower()))

    def _usedCells(self) -> tuple[SceneCell, ...]:
        return self.cells + self._nestedCells
