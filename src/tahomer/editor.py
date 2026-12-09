import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

from tahomer.aliases import Result

Launcher = Callable[[list[str]], object]
KRITA_CANDIDATES = (
    "krita",
    "C:/Program Files/Krita (x64)/bin/krita.exe",
    "/usr/bin/krita",
)
INKSCAPE_CANDIDATES = (
    "inkscape",
    "C:/Program Files/Inkscape/bin/inkscape.exe",
    "/usr/bin/inkscape",
)
KRITA_PROGRAM_NAME = "krita"
INKSCAPE_PROGRAM_NAME = "inkscape"
KRITA_NOT_CONFIGURED_MESSAGE = "Krita not found. Use File > Set Krita."
INKSCAPE_NOT_CONFIGURED_MESSAGE = "Inkscape not found. Use File > Set Inkscape."


def _findProgram(candidates: tuple[str, ...]) -> str:
    for candidate in candidates:
        found = shutil.which(candidate)
        if found is not None:
            return found
    return ""


def detectKritaPath() -> str:
    return _findProgram(KRITA_CANDIDATES)


def detectInkscapePath() -> str:
    return _findProgram(INKSCAPE_CANDIDATES)


def _isProgram(program: str | Path, name: str) -> bool:
    return Path(program).stem.lower() == name


def isKrita(program: str | Path) -> bool:
    return _isProgram(program, KRITA_PROGRAM_NAME)


def isInkscape(program: str | Path) -> bool:
    return _isProgram(program, INKSCAPE_PROGRAM_NAME)


def programCommand(programPath: str) -> tuple[str, ...]:
    if programPath == "":
        return ()
    return (programPath,)


class ExternalEditor:
    def __init__(
        self,
        command: Sequence[str],
        notConfiguredMessage: str,
        launcher: Launcher = subprocess.Popen,
    ) -> None:
        self._command = tuple(command)
        self._notConfiguredMessage = notConfiguredMessage
        self._launcher = launcher

    def open(self, path: str | Path) -> Result:
        if len(self._command) == 0:
            return False, self._notConfiguredMessage
        try:
            self._launcher([*self._command, str(path)])
        except OSError as error:
            return False, f"Cannot start editor: {error}"
        return True, f"Opened {Path(path).name}"