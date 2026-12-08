import os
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


def makeFrameFile(path, category=ROOT_CATEGORY_NAME):
    return FrameFile(parseFrameName(path.stem), path, category)


def _sortKey(frameFile):
    number = frameFile.frameId.number
    order = NO_NUMBER_ORDER if number is None else number
    return (frameFile.frameId.level.lower(), order, str(frameFile.path).lower())


def _categoryOrder(name):
    return (name != ROOT_CATEGORY_NAME, name.lower())


def _visibleNames(names):
    return [name for name in names if not name.startswith(HIDDEN_PREFIX)]


def _pngPathsIn(root):
    for directory, directoryNames, fileNames in os.walk(root):
        directoryNames[:] = _visibleNames(directoryNames)
        for fileName in _visibleNames(fileNames):
            if fileName.lower().endswith(PNG_SUFFIX):
                yield Path(directory, fileName)


def _inCategory(frameFiles, category):
    if category is None:
        return tuple(frameFiles)
    return tuple(f for f in frameFiles if f.category == category)


class FrameLibrary:
    def __init__(self, files):
        self._files = tuple(sorted(files, key=_sortKey))
        self._byKey = self._indexByKey(self._files)

    @staticmethod
    def scan(root):
        files = []
        for path in _pngPathsIn(root):
            category = categorize(path.relative_to(root))
            files.append(makeFrameFile(path, category))
        return FrameLibrary(files)

    @property
    def files(self):
        return self._files

    def categoryCounts(self):
        counts = {}
        for frameFile in self._files:
            counts[frameFile.category] = counts.get(frameFile.category, 0) + 1
        result = []
        for name in sorted(counts, key=_categoryOrder):
            result.append((name, counts[name]))
        return tuple(result)

    def find(self, frameId, category=None):
        return _inCategory(self._byKey.get(frameId.key, ()), category)

    def search(self, text, category=None):
        if text.strip() == "":
            return _inCategory(self._files, category)
        query = parseFrameName(text)
        if query.number is not None:
            return self.find(query, category)
        return self._startingWith(query.level.lower(), category)

    def _startingWith(self, prefix, category):
        files = _inCategory(self._files, category)
        return tuple(f for f in files if f.frameId.level.lower().startswith(prefix))

    @staticmethod
    def _indexByKey(files):
        index = {}
        for frameFile in files:
            index.setdefault(frameFile.frameId.key, []).append(frameFile)
        return index
