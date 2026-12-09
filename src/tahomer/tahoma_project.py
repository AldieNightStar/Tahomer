import xml.etree.ElementTree as ET
from pathlib import Path

PROJECT_FILE_NAME = "tahomaproject.xml"
FOLDER_ELEMENTS = "folders/folder"
ALIAS_PREFIX = "+"
PATH_SEPARATOR = "/"


def findProjectRoot(start: Path) -> Path | None:
    for folder in (start, *start.parents):
        if (folder / PROJECT_FILE_NAME).is_file():
            return folder
    return None


def readFolderAliases(root: Path) -> dict[str, str]:
    aliases: dict[str, str] = {}
    projectFile = root / PROJECT_FILE_NAME
    if not projectFile.is_file():
        return aliases
    for folder in ET.parse(projectFile).getroot().findall(FOLDER_ELEMENTS):
        name = folder.get("name")
        path = folder.get("path")
        if name is not None and path is not None:
            aliases[name] = path
    return aliases


def resolveFolder(
    folder: str, root: Path, sceneFolder: Path, aliases: dict[str, str]
) -> Path:
    if folder.startswith(ALIAS_PREFIX):
        return _resolveAlias(folder, root, aliases)
    path = Path(folder)
    if path.is_absolute():
        return path
    return sceneFolder / path


def _resolveAlias(folder: str, root: Path, aliases: dict[str, str]) -> Path:
    parts = folder.split(PATH_SEPARATOR)
    alias = parts[0][len(ALIAS_PREFIX):]
    base = Path(aliases.get(alias, alias))
    if not base.is_absolute():
        base = root / base
    return base.joinpath(*parts[1:])
