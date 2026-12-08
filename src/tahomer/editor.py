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
SVG_EDITOR_CANDIDATES = (
    "inkscape",
    "C:/Program Files/Inkscape/bin/inkscape.exe",
    "/usr/bin/inkscape",
)
NOT_CONFIGURED_MESSAGE = "No editor configured. Use File > Set editor."
SVG_NOT_CONFIGURED_MESSAGE = "No SVG editor configured. Use File > Set SVG editor."


def _detectCommand(candidates: tuple[str, ...]) -> tuple[str, ...]:
    for candidate in candidates:
        found = shutil.which(candidate)
        if found is not None:
            return (found, FILE_PLACEHOLDER)
    return ()


def detectEditorCommand() -> tuple[str, ...]:
    return _detectCommand(EDITOR_CANDIDATES)


def detectSvgEditorCommand() -> tuple[str, ...]:
    return _detectCommand(SVG_EDITOR_CANDIDATES)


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
