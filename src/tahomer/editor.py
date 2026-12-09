import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

from tahomer.aliases import Result

FILE_PLACEHOLDER = "{file}"
Launcher = Callable[[list[str]], object]
EDITOR_CANDIDATES = (
    "krita",
    "C:/Program Files/Krita (x64)/bin/krita.exe",
    "/usr/bin/krita",
)
INKSCAPE_CANDIDATES = (
    "inkscape",
    "C:/Program Files/Inkscape/bin/inkscape.exe",
    "/usr/bin/inkscape",
)
INKSCAPE_PROGRAM_NAME = "inkscape"
NOT_CONFIGURED_MESSAGE = "No editor configured. Use File > Set editor."
INKSCAPE_NOT_CONFIGURED_MESSAGE = "Inkscape not found. Use File > Set Inkscape."


def _findProgram(candidates: tuple[str, ...]) -> str | None:
    for candidate in candidates:
        found = shutil.which(candidate)
        if found is not None:
            return found
    return None


def detectEditorCommand() -> tuple[str, ...]:
    found = _findProgram(EDITOR_CANDIDATES)
    if found is None:
        return ()
    return (found, FILE_PLACEHOLDER)


def detectInkscapePath() -> str:
    return _findProgram(INKSCAPE_CANDIDATES) or ""


def isInkscape(program: str | Path) -> bool:
    return Path(program).stem.lower() == INKSCAPE_PROGRAM_NAME


def inkscapeCommand(inkscapePath: str) -> tuple[str, ...]:
    if inkscapePath == "":
        return ()
    return (inkscapePath,)


class ExternalEditor:
    def __init__(
        self,
        command: Sequence[str],
        launcher: Launcher = subprocess.Popen,
        notConfiguredMessage: str = NOT_CONFIGURED_MESSAGE,
    ) -> None:
        self._command = tuple(command)
        self._launcher = launcher
        self._notConfiguredMessage = notConfiguredMessage

    def open(self, path: str | Path) -> Result:
        if len(self._command) == 0:
            return False, self._notConfiguredMessage
        try:
            self._launcher(self._buildArguments(path))
        except OSError as error:
            return False, f"Cannot start editor: {error}"
        return True, f"Opened {Path(path).name}"

    def _buildArguments(self, path: str | Path) -> list[str]:
        arguments = []
        for argument in self._command:
            arguments.append(argument.replace(FILE_PLACEHOLDER, str(path)))
        if not self._hasPlaceholder():
            arguments.append(str(path))
        return arguments

    def _hasPlaceholder(self) -> bool:
        return any(FILE_PLACEHOLDER in argument for argument in self._command)
