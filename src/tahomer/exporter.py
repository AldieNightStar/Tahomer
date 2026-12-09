import shutil
from collections.abc import Iterable
from pathlib import Path

from tahomer.library import FrameFile


def _uniqueName(source: Path, usedNames: set[str]) -> str:
    candidate = source.name
    index = 1
    while candidate.lower() in usedNames:
        candidate = f"{source.stem}_{index}{source.suffix}"
        index += 1
    usedNames.add(candidate.lower())
    return candidate


def exportFiles(frameFiles: Iterable[FrameFile], destination: str | Path) -> tuple[Path, ...]:
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    usedNames: set[str] = set()
    copied: list[Path] = []
    for frameFile in frameFiles:
        target = destination / _uniqueName(frameFile.path, usedNames)
        shutil.copy2(frameFile.path, target)
        copied.append(target)
    return tuple(copied)
