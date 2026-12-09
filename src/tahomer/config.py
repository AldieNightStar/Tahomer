import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

from tahomer.double_click import DEFAULT_DOUBLE_CLICK, DoubleClickAction, parseDoubleClickAction
from tahomer.editor import detectEditorCommand, detectInkscapePath

CONFIG_DIR_NAME = ".tahomer"
CONFIG_FILE_NAME = "config.json"
MAX_RECENT_PROJECTS = 10
DEFAULT_THUMBNAIL_SIZE = 128
DEFAULT_PAGE_SIZE = 60
JSON_INDENT = 2


@dataclass(frozen=True)
class Config:
    recentProjects: tuple[str, ...] = ()
    editorCommand: tuple[str, ...] = ()
    inkscapePath: str = ""
    doubleClickAction: str = DEFAULT_DOUBLE_CLICK.value
    exportFolder: str = ""
    thumbnailSize: int = DEFAULT_THUMBNAIL_SIZE
    pageSize: int = DEFAULT_PAGE_SIZE

    def withRecentProject(self, project: str) -> "Config":
        others = tuple(item for item in self.recentProjects if item != project)
        recent = (project,) + others
        return replace(self, recentProjects=recent[:MAX_RECENT_PROJECTS])

    def withEditorCommand(self, command: Sequence[str]) -> "Config":
        return replace(self, editorCommand=tuple(command))

    def withInkscapePath(self, path: str) -> "Config":
        return replace(self, inkscapePath=path)

    def withDoubleClickAction(self, action: DoubleClickAction) -> "Config":
        return replace(self, doubleClickAction=action.value)

    def withExportFolder(self, folder: str) -> "Config":
        return replace(self, exportFolder=folder)

    @property
    def doubleClick(self) -> DoubleClickAction:
        return parseDoubleClickAction(self.doubleClickAction)

    def toDict(self) -> dict[str, Any]:
        return asdict(self)

    @staticmethod
    def fromDict(data: dict[str, Any], defaults: "Config") -> "Config":
        return Config(
            recentProjects=tuple(data.get("recentProjects", defaults.recentProjects)),
            editorCommand=tuple(data.get("editorCommand", defaults.editorCommand)),
            inkscapePath=data.get("inkscapePath", defaults.inkscapePath),
            doubleClickAction=data.get("doubleClickAction", defaults.doubleClickAction),
            exportFolder=data.get("exportFolder", defaults.exportFolder),
            thumbnailSize=data.get("thumbnailSize", defaults.thumbnailSize),
            pageSize=data.get("pageSize", defaults.pageSize),
        )


def defaultConfig() -> Config:
    return Config(editorCommand=detectEditorCommand(), inkscapePath=detectInkscapePath())


def defaultConfigPath() -> Path:
    return Path.home() / CONFIG_DIR_NAME / CONFIG_FILE_NAME


class ConfigStore:
    def __init__(self, path: str | Path | None = None, defaults: Config | None = None) -> None:
        self.path = defaultConfigPath() if path is None else Path(path)
        self._defaults = defaultConfig() if defaults is None else defaults

    def load(self) -> Config:
        if not self.path.exists():
            self.save(self._defaults)
            return self._defaults
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return Config.fromDict(data, self._defaults)

    def save(self, config: Config) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(config.toDict(), indent=JSON_INDENT)
        self.path.write_text(text, encoding="utf-8")
