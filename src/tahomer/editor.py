import shutil
import subprocess
from pathlib import Path

FILE_PLACEHOLDER = "{file}"
EDITOR_CANDIDATES = (
    "krita",
    "C:/Program Files/Krita (x64)/bin/krita.exe",
    "/usr/bin/krita",
)
NOT_CONFIGURED_MESSAGE = "No editor configured. Use File > Set editor."


def detectEditorCommand():
    for candidate in EDITOR_CANDIDATES:
        found = shutil.which(candidate)
        if found is not None:
            return (found, FILE_PLACEHOLDER)
    return ()


class ExternalEditor:
    def __init__(self, command, launcher=subprocess.Popen):
        self._command = tuple(command)
        self._launcher = launcher

    def open(self, path):
        if len(self._command) == 0:
            return False, NOT_CONFIGURED_MESSAGE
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
