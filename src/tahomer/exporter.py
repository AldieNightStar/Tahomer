import shutil
from pathlib import Path


def _uniqueName(source, usedNames):
    candidate = source.name
    index = 1
    while candidate.lower() in usedNames:
        candidate = f"{source.stem}_{index}{source.suffix}"
        index += 1
    usedNames.add(candidate.lower())
    return candidate


def exportFiles(frameFiles, destination):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    usedNames = set()
    copied = []
    for frameFile in frameFiles:
        target = destination / _uniqueName(frameFile.path, usedNames)
        shutil.copy2(frameFile.path, target)
        copied.append(target)
    return tuple(copied)
