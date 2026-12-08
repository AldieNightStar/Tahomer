import subprocess

from tahomer.editor import SVG_NOT_CONFIGURED_MESSAGE

EXPORT_TYPE_ARGUMENT = "--export-type=png"
EXPORT_FILE_ARGUMENT = "--export-filename={path}"
DECODE_ERRORS = "replace"


class SvgRenderer:
    def __init__(self, command, runner=subprocess.run):
        self._command = tuple(command)
        self._runner = runner

    def render(self, svgPath, pngPath):
        if len(self._command) == 0:
            return False, SVG_NOT_CONFIGURED_MESSAGE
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

    def _buildArguments(self, svgPath, pngPath):
        return [
            self._command[0],
            str(svgPath),
            EXPORT_TYPE_ARGUMENT,
            EXPORT_FILE_ARGUMENT.format(path=pngPath),
        ]
