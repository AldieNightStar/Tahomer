import xml.etree.ElementTree as ET
from pathlib import Path

from tahomer.file_walk import pathKey, walkFiles
from tahomer.scene import TnzScene

SCENE_SUFFIX = ".tnz"
SCENE_PREFIX = "scene: "
SCENE_READ_ERRORS = (ET.ParseError, OSError, ValueError)


def sceneCategoryName(root: Path, scenePath: Path) -> str:
    relative = scenePath.relative_to(root).with_suffix("")
    return SCENE_PREFIX + relative.as_posix()


def _readUsedPaths(scenePath: Path) -> frozenset[str]:
    keys: set[str] = set()
    for png in TnzScene.load(scenePath).usedPngs():
        keys.add(pathKey(png))
    return frozenset(keys)


class SceneUsageCache:
    def __init__(self) -> None:
        self._cache: dict[Path, tuple[int, frozenset[str]]] = {}

    def usedPaths(self, scenePath: Path) -> frozenset[str]:
        modified = scenePath.stat().st_mtime_ns
        cached = self._cache.get(scenePath)
        if cached is None or cached[0] != modified:
            cached = (modified, _readUsedPaths(scenePath))
            self._cache[scenePath] = cached
        return cached[1]


def readScenes(
    root: Path, cache: SceneUsageCache
) -> tuple[dict[str, frozenset[str]], list[str]]:
    scenes: dict[str, frozenset[str]] = {}
    problems: list[str] = []
    for scenePath in walkFiles(root, SCENE_SUFFIX):
        try:
            scenes[sceneCategoryName(root, scenePath)] = cache.usedPaths(scenePath)
        except SCENE_READ_ERRORS as error:
            problems.append(f"{scenePath.name}: {error}")
    return scenes, problems
