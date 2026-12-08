import os
from dataclasses import dataclass
from pathlib import Path

from tahomer.frames import FrameId, parseFrameName

PNG_SUFFIX = ".png"
HIDDEN_PREFIX = "."
NO_NUMBER_ORDER = -1


@dataclass(frozen=True)
class FrameFile:
    frameId: FrameId
    path: Path


def makeFrameFile(path):
    return FrameFile(parseFrameName(path.stem), path)


def _sortKey(frameFile):
    number = frameFile.frameId.number
    order = NO_NUMBER_ORDER if number is None else number
    return (frameFile.frameId.level.lower(), order, str(frameFile.path).lower())


def _visibleNames(names):
    return [name for name in names if not name.startswith(HIDDEN_PREFIX)]


def _pngPathsIn(root):
    for directory, directoryNames, fileNames in os.walk(root):
        directoryNames[:] = _visibleNames(directoryNames)
        for fileName in _visibleNames(fileNames):
            if fileName.lower().endswith(PNG_SUFFIX):
                yield Path(directory, fileName)


class FrameLibrary:
    def __init__(self, files):
        self._files = tuple(sorted(files, key=_sortKey))
        self._byKey = self._indexByKey(self._files)

    @staticmethod
    def scan(root):
        return FrameLibrary(makeFrameFile(path) for path in _pngPathsIn(root))

    @property
    def files(self):
        return self._files

    def find(self, frameId):
        return tuple(self._byKey.get(frameId.key, ()))

    def search(self, text):
        if text.strip() == "":
            return self._files
        query = parseFrameName(text)
        if query.number is not None:
            return self.find(query)
        return self._startingWith(query.level.lower())

    def _startingWith(self, prefix):
        return tuple(f for f in self._files if f.frameId.level.lower().startswith(prefix))

    @staticmethod
    def _indexByKey(files):
        index = {}
        for frameFile in files:
            index.setdefault(frameFile.frameId.key, []).append(frameFile)
        return index
