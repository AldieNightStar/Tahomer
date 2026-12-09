import subprocess
from pathlib import Path

from tahomer.aliases import Result
from tahomer.editor import KRITA_NOT_CONFIGURED_MESSAGE
from tahomer.program_runner import Runner, runProgram

PROGRAM_NAME = "Krita"
RESOURCE_ARGUMENT = "--resource-location"
EXPORT_ARGUMENT = "--export"
EXPORT_FILE_ARGUMENT = "--export-filename"
NOT_CREATED_TEMPLATE = "Krita did not create {name}"
CREATED_TEMPLATE = "Created {name}"
FOLDER_FAILED_TEMPLATE = "Cannot create {path}: {error}"


class KraCreator:
    def __init__(
        self, kritaPath: str, resourceFolder: Path, runner: Runner = subprocess.run
    ) -> None:
        self._kritaPath = kritaPath
        self._resourceFolder = resourceFolder
        self._runner = runner

    def create(self, pngPath: Path, kraPath: Path) -> Result:
        if self._kritaPath == "":
            return False, KRITA_NOT_CONFIGURED_MESSAGE
        try:
            self._resourceFolder.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            return False, FOLDER_FAILED_TEMPLATE.format(path=self._resourceFolder, error=error)
        created, message = runProgram(
            PROGRAM_NAME, self._buildArguments(pngPath, kraPath), self._runner
        )
        if not created:
            return False, message
        if not kraPath.exists():
            return False, NOT_CREATED_TEMPLATE.format(name=kraPath.name)
        return True, CREATED_TEMPLATE.format(name=kraPath.name)

    def _buildArguments(self, pngPath: Path, kraPath: Path) -> list[str]:
        return [
            self._kritaPath,
            RESOURCE_ARGUMENT,
            str(self._resourceFolder),
            EXPORT_ARGUMENT,
            EXPORT_FILE_ARGUMENT,
            str(kraPath),
            str(pngPath),
        ]