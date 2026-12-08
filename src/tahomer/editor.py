import shutil
import subprocess
from pathlib import Path

FILE_PLACEHOLDER = "{file}"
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


def _detectCommand(candidates):
    for candidate in candidates:
        found = shutil.which(candidate)
        if found is not None:
            return (found, FILE_PLACEHOLDER)
    return ()


def detectEditorCommand():
    return _detectCommand(EDITOR_CANDIDATES)


def detectSvgEditorCommand():
    return _detectCommand(SVG_EDITOR_CANDIDATES)


class ExternalEditor:
    def __init__(
        self, command, launcher=subprocess.Popen, notConfiguredMessage=NOT_CONFIGURED_MESSAGE
    ):
        self._command = tuple(command)
        self._launcher = launcher
        self._notConfiguredMessage = notConfiguredMessage

    def open(self, path):
        if len(self._command) == 0:
            return False, self._notConfiguredMessage
        try:
            self._launcher(self._buildArguments(path))
        except OSError as error:
            return False, f"Cannot start editor: {error}"
        return True, f"Opened {Path(path).name}"

    def _buildArguments(self, path):
        arguments = []
        for argument in self._command:
            arguments.append(argument.replace(FILE_PLACEHOLDER, str(path)))
        if not self._hasPlaceholder():
            arguments.append(str(path))
        return arguments

    def _hasPlaceholder(self):
        return any(FILE_PLACEHOLDER in argument for argument in self._command)
