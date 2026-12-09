import subprocess
from pathlib import Path

from tahomer.aliases import Result
from tahomer.editor import INKSCAPE_NOT_CONFIGURED_MESSAGE
from tahomer.program_runner import Runner, runProgram

PROGRAM_NAME = "Inkscape"
EXPORT_TYPE_ARGUMENT = "--export-type=png"
EXPORT_FILE_ARGUMENT = "--export-filename={path}"


class SvgRenderer:
    def __init__(self, inkscapePath: str, runner: Runner = subprocess.run) -> None:
        self._inkscapePath = inkscapePath
        self._runner = runner

    def render(self, svgPath: Path, pngPath: Path) -> Result:
        if self._inkscapePath == "":
            return False, INKSCAPE_NOT_CONFIGURED_MESSAGE
        rendered, message = runProgram(
            PROGRAM_NAME, self._buildArguments(svgPath, pngPath), self._runner
        )
        if not rendered:
            return False, message
        return True, f"Compiled {svgPath.name} to {pngPath.name}"

    def _buildArguments(self, svgPath: Path, pngPath: Path) -> list[str]:
        return [
            self._inkscapePath,
            str(svgPath),
            EXPORT_TYPE_ARGUMENT,
            EXPORT_FILE_ARGUMENT.format(path=pngPath),
        ]