import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from tahomer.editor import detectEditorCommand, detectSvgEditorCommand

CONFIG_DIR_NAME = ".tahomer"
CONFIG_FILE_NAME = "config.json"
MAX_RECENT_PROJECTS = 10
DEFAULT_THUMBNAIL_SIZE = 128
DEFAULT_PAGE_SIZE = 60
JSON_INDENT = 2


@dataclass(frozen=True)
class Config:
    recentProjects: tuple = ()
    editorCommand: tuple = ()
    svgEditorCommand: tuple = ()
    exportFolder: str = ""
    thumbnailSize: int = DEFAULT_THUMBNAIL_SIZE
    pageSize: int = DEFAULT_PAGE_SIZE

    def withRecentProject(self, project):
        others = tuple(item for item in self.recentProjects if item != project)
        recent = (project,) + others
        return replace(self, recentProjects=recent[:MAX_RECENT_PROJECTS])

    def withEditorCommand(self, command):
        return replace(self, editorCommand=tuple(command))

    def withSvgEditorCommand(self, command):
        return replace(self, svgEditorCommand=tuple(command))

    def withExportFolder(self, folder):
        return replace(self, exportFolder=folder)

    def toDict(self):
        return asdict(self)

    @staticmethod
    def fromDict(data, defaults):
        return Config(
            recentProjects=tuple(data.get("recentProjects", defaults.recentProjects)),
            editorCommand=tuple(data.get("editorCommand", defaults.editorCommand)),
            svgEditorCommand=tuple(data.get("svgEditorCommand", defaults.svgEditorCommand)),
            exportFolder=data.get("exportFolder", defaults.exportFolder),
            thumbnailSize=data.get("thumbnailSize", defaults.thumbnailSize),
            pageSize=data.get("pageSize", defaults.pageSize),
        )


def defaultConfig():
    return Config(
        editorCommand=detectEditorCommand(), svgEditorCommand=detectSvgEditorCommand()
    )


def defaultConfigPath():
    return Path.home() / CONFIG_DIR_NAME / CONFIG_FILE_NAME


class ConfigStore:
    def __init__(self, path=None, defaults=None):
        self.path = defaultConfigPath() if path is None else Path(path)
        self._defaults = defaultConfig() if defaults is None else defaults

    def load(self):
        if not self.path.exists():
            self.save(self._defaults)
            return self._defaults
        data = json.loads(self.path.read_text(encoding="utf-8"))
        return Config.fromDict(data, self._defaults)

    def save(self, config):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(config.toDict(), indent=JSON_INDENT)
        self.path.write_text(text, encoding="utf-8")
