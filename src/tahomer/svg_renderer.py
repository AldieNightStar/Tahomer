import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

from tahomer.aliases import Result
from tahomer.editor import INKSCAPE_NOT_CONFIGURED_MESSAGE

EXPORT_TYPE_ARGUMENT = "--export-type=png"
EXPORT_FILE_ARGUMENT = "--export-filename={path}"
DECODE_ERRORS = "replace"


class SvgRenderer:
    def __init__(
        self, inkscapePath: str, runner: Callable[..., Any] = subprocess.run
    ) -> None:
        self._inkscapePath = inkscapePath
        self._runner = runner

    def render(self, svgPath: Path, pngPath: Path) -> Result:
        if self._inkscapePath == "":
            return False, INKSCAPE_NOT_CONFIGURED_MESSAGE
        try:
            result = self._runner(
                self._buildArguments(svgPath, pngPath),
                capture_output=True,
                text=True,
                errors=DECODE_ERRORS,
            )
        except OSError as error:
            return False, f"Cannot start Inkscape: {error}"
        if result.returncode != 0:
            return False, f"Inkscape failed: {result.stderr.strip()}"
        return True, f"Compiled {svgPath.name} to {pngPath.name}"

    def _buildArguments(self, svgPath: Path, pngPath: Path) -> list[str]:
        return [
            self._inkscapePath,
            str(svgPath),
            EXPORT_TYPE_ARGUMENT,
            EXPORT_FILE_ARGUMENT.format(path=pngPath),
        ]
