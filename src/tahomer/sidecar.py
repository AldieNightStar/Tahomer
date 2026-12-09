from pathlib import Path

from tahomer.aliases import Convert, OpenPath, Result
from tahomer.deletion import deletePath

NOTHING_TO_DELETE_TEMPLATE = "{name} does not exist"
MISSING_TEMPLATE = "{name} does not exist. Use {edit} first."


def sidecarPath(pngPath: str | Path, suffix: str) -> Path:
    return Path(pngPath).with_suffix(suffix)


class SidecarWorkflow:
    def __init__(self, suffix: str, editName: str, openFile: OpenPath) -> None:
        self._suffix = suffix
        self._editName = editName
        self._openFile = openFile

    @property
    def label(self) -> str:
        return self._suffix.lstrip(".").upper()

    def pathFor(self, pngPath: str | Path) -> Path:
        return sidecarPath(pngPath, self._suffix)

    def exists(self, pngPath: str | Path) -> bool:
        return self.pathFor(pngPath).exists()

    def delete(self, pngPath: str | Path) -> Result:
        path = self.pathFor(pngPath)
        if not path.exists():
            return False, NOTHING_TO_DELETE_TEMPLATE.format(name=path.name)
        return deletePath(path)

    def _editWith(self, pngPath: str | Path, create: Convert) -> Result:
        path = self.pathFor(pngPath)
        if not path.exists():
            created, message = create(Path(pngPath), path)
            if not created:
                return False, message
        return self._openFile(path)

    def _compileWith(self, pngPath: str | Path, convert: Convert) -> Result:
        path = self.pathFor(pngPath)
        if not path.exists():
            return False, MISSING_TEMPLATE.format(name=path.name, edit=self._editName)
        return convert(path, Path(pngPath))