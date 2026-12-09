import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

LEVEL_COLUMN_TAG = "levelColumn"
COLUMNS_PATH = "xsheet/columns"
CELLS_PATH = "cells/cell"
LEVEL_TAG = "level"
CHILD_LEVEL_TAG = "childLevel"
PATH_TAG = "path"
FRAME_PATTERN = re.compile(r"^(?P<number>\d+)(?P<letter>[A-Za-z]?)$")
QUOTE = '"'
ESCAPED_SEPARATOR = "\\\\"
SEPARATOR = "\\"
NORMAL_SEPARATOR = "/"


@dataclass(frozen=True)
class LevelInfo:
    name: str
    folder: str
    pattern: str


@dataclass(frozen=True)
class CellRun:
    column: int
    row: int
    count: int
    levelId: str
    frame: int
    letter: str
    step: int


@dataclass(frozen=True)
class SceneData:
    levels: dict[str, LevelInfo]
    runs: tuple[CellRun, ...]
    nestedRuns: tuple[CellRun, ...]


def readScene(path: Path) -> SceneData:
    root = ET.parse(path).getroot()
    levels = _collectLevels(root)
    return SceneData(levels, _collectRuns(root), _collectNestedRuns(root))


def _collectLevels(root: ET.Element) -> dict[str, LevelInfo]:
    levels: dict[str, LevelInfo] = {}
    for element in root.iter(LEVEL_TAG):
        levelId = element.get("id")
        pathElement = element.find(PATH_TAG)
        if levelId is not None and pathElement is not None:
            levels[levelId] = _readLevel(element, pathElement)
    return levels


def _readLevel(element: ET.Element, pathElement: ET.Element) -> LevelInfo:
    folder, pattern = _splitLevelPath(pathElement.text or "")
    return LevelInfo((element.text or "").strip(), folder, pattern)


def _splitLevelPath(text: str) -> tuple[str, str]:
    clean = text.strip().strip(QUOTE)
    clean = clean.replace(ESCAPED_SEPARATOR, NORMAL_SEPARATOR).replace(SEPARATOR, NORMAL_SEPARATOR)
    folder, _, pattern = clean.rpartition(NORMAL_SEPARATOR)
    return folder, pattern


def _collectRuns(root: ET.Element) -> tuple[CellRun, ...]:
    return _readColumns(root.find(COLUMNS_PATH))


def _collectNestedRuns(root: ET.Element) -> tuple[CellRun, ...]:
    runs: list[CellRun] = []
    for child in root.iter(CHILD_LEVEL_TAG):
        runs.extend(_readColumns(child.find(COLUMNS_PATH)))
    return tuple(runs)


def _readColumns(columns: ET.Element | None) -> tuple[CellRun, ...]:
    runs: list[CellRun] = []
    if columns is None:
        return ()
    for index, column in enumerate(columns):
        if column.tag == LEVEL_COLUMN_TAG:
            runs.extend(_readColumn(column, index))
    return tuple(runs)


def _readColumn(column: ET.Element, index: int) -> list[CellRun]:
    runs: list[CellRun] = []
    for cell in column.findall(CELLS_PATH):
        run = _readCell(cell, index)
        if run is not None:
            runs.append(run)
    return runs


def _readCell(cell: ET.Element, column: int) -> CellRun | None:
    level = cell.find(LEVEL_TAG)
    if level is None:
        return None
    head = (cell.text or "").split()
    tail = (level.tail or "").split()
    frame = FRAME_PATTERN.match(tail[0]) if len(tail) >= 2 else None
    if len(head) < 2 or frame is None:
        return None
    return CellRun(
        column,
        int(head[0]),
        int(head[1]),
        level.get("id", ""),
        int(frame.group("number")),
        frame.group("letter"),
        int(tail[1]),
    )
