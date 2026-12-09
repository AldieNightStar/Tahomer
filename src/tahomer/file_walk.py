import os
from collections.abc import Iterator
from pathlib import Path

HIDDEN_PREFIX = "."


def _visibleNames(names: list[str]) -> list[str]:
    return [name for name in names if not name.startswith(HIDDEN_PREFIX)]


def walkFiles(root: str | Path, suffix: str) -> Iterator[Path]:
    for directory, directoryNames, fileNames in os.walk(root):
        directoryNames[:] = _visibleNames(directoryNames)
        for fileName in _visibleNames(fileNames):
            if fileName.lower().endswith(suffix):
                yield Path(directory, fileName)


def pathKey(path: Path) -> str:
    return os.path.normcase(os.path.normpath(str(path)))
