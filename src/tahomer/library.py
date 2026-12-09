from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from tahomer.categories import ROOT_CATEGORY_NAME, categorize
from tahomer.file_walk import pathKey, walkFiles
from tahomer.frames import FrameId, parseFrameName

PNG_SUFFIX = ".png"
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


def _inCategory(frameFiles: Iterable[FrameFile], category: str | None) -> tuple[FrameFile, ...]:
    if category is None:
        return tuple(frameFiles)
    return tuple(f for f in frameFiles if f.category == category)


def _inScene(frameFiles: Iterable[FrameFile], keys: frozenset[str]) -> tuple[FrameFile, ...]:
    return tuple(f for f in frameFiles if pathKey(f.path) in keys)


class FrameLibrary:
    def __init__(
        self, files: Iterable[FrameFile], scenes: Mapping[str, frozenset[str]] | None = None
    ) -> None:
        self._files = tuple(sorted(files, key=_sortKey))
        self._byKey = self._indexByKey(self._files)
        self._scenes = dict(scenes or {})
        self._sceneCounts = self._countSceneFiles()

    @staticmethod
    def scan(
        root: str | Path, scenes: Mapping[str, frozenset[str]] | None = None
    ) -> "FrameLibrary":
        files: list[FrameFile] = []
        for path in walkFiles(root, PNG_SUFFIX):
            category = categorize(path.relative_to(root))
            files.append(makeFrameFile(path, category))
        return FrameLibrary(files, scenes)

    @property
    def files(self) -> tuple[FrameFile, ...]:
        return self._files

    @property
    def hasScenes(self) -> bool:
        return len(self._scenes) > 0

    def unusedFiles(self) -> tuple[FrameFile, ...]:
        used = self._usedKeys()
        folders = self._foldersWithUsedFiles(used)
        unused: list[FrameFile] = []
        for frameFile in self._files:
            if frameFile.category in folders and pathKey(frameFile.path) not in used:
                unused.append(frameFile)
        return tuple(unused)

    def categoryCounts(self) -> tuple[tuple[str, int], ...]:
        counts: dict[str, int] = {}
        for frameFile in self._files:
            counts[frameFile.category] = counts.get(frameFile.category, 0) + 1
        result: list[tuple[str, int]] = []
        for name in sorted(counts, key=_categoryOrder):
            result.append((name, counts[name]))
        for name in sorted(self._sceneCounts, key=str.lower):
            result.append((name, self._sceneCounts[name]))
        return tuple(result)

    def find(self, frameId: FrameId, category: str | None = None) -> tuple[FrameFile, ...]:
        return self._restrictTo(self._byKey.get(frameId.key, ()), category)

    def search(self, text: str, category: str | None = None) -> tuple[FrameFile, ...]:
        if text.strip() == "":
            return self._restrictTo(self._files, category)
        query = parseFrameName(text)
        if query.number is not None:
            return self.find(query, category)
        return self._startingWith(query.level.lower(), category)

    def _startingWith(self, prefix: str, category: str | None) -> tuple[FrameFile, ...]:
        files = self._restrictTo(self._files, category)
        return tuple(f for f in files if f.frameId.level.lower().startswith(prefix))

    def _usedKeys(self) -> set[str]:
        used: set[str] = set()
        for keys in self._scenes.values():
            used.update(keys)
        return used

    def _foldersWithUsedFiles(self, used: set[str]) -> set[str]:
        folders: set[str] = set()
        for frameFile in self._files:
            if pathKey(frameFile.path) in used:
                folders.add(frameFile.category)
        return folders

    def _restrictTo(
        self, files: Iterable[FrameFile], category: str | None
    ) -> tuple[FrameFile, ...]:
        if category is not None and category in self._scenes:
            return _inScene(files, self._scenes[category])
        return _inCategory(files, category)

    def _countSceneFiles(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for name in self._scenes:
            counts[name] = len(self._restrictTo(self._files, name))
        return counts

    @staticmethod
    def _indexByKey(files: Iterable[FrameFile]) -> dict[tuple[str, int | None], list[FrameFile]]:
        index: dict[tuple[str, int | None], list[FrameFile]] = {}
        for frameFile in files:
            index.setdefault(frameFile.frameId.key, []).append(frameFile)
        return index
