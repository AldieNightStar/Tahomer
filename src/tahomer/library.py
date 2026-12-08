import os
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

from tahomer.categories import ROOT_CATEGORY_NAME, categorize
from tahomer.frames import FrameId, parseFrameName

PNG_SUFFIX = ".png"
HIDDEN_PREFIX = "."
NO_NUMBER_ORDER = -1


@dataclass(frozen=True)
class FrameFile:
    frameId: FrameId
    path: Path
    category: str = ROOT_CATEGORY_NAME


def makeFrameFile(path: Path, category: str = ROOT_CATEGORY_NAME) -> FrameFile:
    return FrameFile(parseFrameName(path.stem), path, category)


def _sortKey(frameFile: FrameFile) -> tuple[str, int, str]:
    number = frameFile.frameId.number
    order = NO_NUMBER_ORDER if number is None else number
    return (frameFile.frameId.level.lower(), order, str(frameFile.path).lower())


def _categoryOrder(name: str) -> tuple[bool, str]:
    return (name != ROOT_CATEGORY_NAME, name.lower())


def _visibleNames(names: list[str]) -> list[str]:
    return [name for name in names if not name.startswith(HIDDEN_PREFIX)]


def _pngPathsIn(root: str | Path) -> Iterator[Path]:
    for directory, directoryNames, fileNames in os.walk(root):
        directoryNames[:] = _visibleNames(directoryNames)
        for fileName in _visibleNames(fileNames):
            if fileName.lower().endswith(PNG_SUFFIX):
                yield Path(directory, fileName)


def _inCategory(frameFiles: Iterable[FrameFile], category: str | None) -> tuple[FrameFile, ...]:
    if category is None:
        return tuple(frameFiles)
    return tuple(f for f in frameFiles if f.category == category)


class FrameLibrary:
    def __init__(self, files: Iterable[FrameFile]) -> None:
        self._files = tuple(sorted(files, key=_sortKey))
        self._byKey = self._indexByKey(self._files)

    @staticmethod
    def scan(root: str | Path) -> "FrameLibrary":
        files = []
        for path in _pngPathsIn(root):
            category = categorize(path.relative_to(root))
            files.append(makeFrameFile(path, category))
        return FrameLibrary(files)

    @property
    def files(self) -> tuple[FrameFile, ...]:
        return self._files

    def categoryCounts(self) -> tuple[tuple[str, int], ...]:
        counts: dict[str, int] = {}
        for frameFile in self._files:
            counts[frameFile.category] = counts.get(frameFile.category, 0) + 1
        result = []
        for name in sorted(counts, key=_categoryOrder):
            result.append((name, counts[name]))
        return tuple(result)

    def find(self, frameId: FrameId, category: str | None = None) -> tuple[FrameFile, ...]:
        return _inCategory(self._byKey.get(frameId.key, ()), category)

    def search(self, text: str, category: str | None = None) -> tuple[FrameFile, ...]:
        if text.strip() == "":
            return _inCategory(self._files, category)
        query = parseFrameName(text)
        if query.number is not None:
            return self.find(query, category)
        return self._startingWith(query.level.lower(), category)

    def _startingWith(self, prefix: str, category: str | None) -> tuple[FrameFile, ...]:
        files = _inCategory(self._files, category)
        return tuple(f for f in files if f.frameId.level.lower().startswith(prefix))

    @staticmethod
    def _indexByKey(files: Iterable[FrameFile]) -> dict[tuple[str, int | None], list[FrameFile]]:
        index: dict[tuple[str, int | None], list[FrameFile]] = {}
        for frameFile in files:
            index.setdefault(frameFile.frameId.key, []).append(frameFile)
        return index
