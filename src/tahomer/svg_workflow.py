from pathlib import Path

from tahomer.deletion import deletePath
from tahomer.svg import buildSvgText, parsePngSize, readPngBytes, svgPathFor

CREATED_TEMPLATE = "Created {name}"
SIZE_FAILED_TEMPLATE = "Cannot read the size of {name}"
WRITE_FAILED_TEMPLATE = "Cannot write {name}: {error}"
NOTHING_TO_DELETE_TEMPLATE = "{name} does not exist"
MISSING_TEMPLATE = "{name} does not exist. Use Create SVG first."


class SvgWorkflow:
    def __init__(self, openSvg, render):
        self._openSvg = openSvg
        self._render = render

    def exists(self, pngPath):
        return svgPathFor(pngPath).exists()

    def create(self, pngPath, withImage=False):
        pngPath = Path(pngPath)
        svgPath = svgPathFor(pngPath)
        data = readPngBytes(pngPath)
        size = parsePngSize(data)
        if size is None:
            return False, SIZE_FAILED_TEMPLATE.format(name=pngPath.name)
        text = buildSvgText(*size, data if withImage else None)
        try:
            svgPath.write_text(text, encoding="utf-8")
        except OSError as error:
            return False, WRITE_FAILED_TEMPLATE.format(name=svgPath.name, error=error)
        return True, CREATED_TEMPLATE.format(name=svgPath.name)

    def edit(self, pngPath, withImage=False):
        if not self.exists(pngPath):
            created, message = self.create(pngPath, withImage)
            if not created:
                return False, message
        return self._openSvg(svgPathFor(pngPath))

    def delete(self, pngPath):
        svgPath = svgPathFor(pngPath)
        if not svgPath.exists():
            return False, NOTHING_TO_DELETE_TEMPLATE.format(name=svgPath.name)
        return deletePath(svgPath)

    def compile(self, pngPath):
        svgPath = svgPathFor(pngPath)
        if not svgPath.exists():
            return False, MISSING_TEMPLATE.format(name=svgPath.name)
        return self._render(svgPath, Path(pngPath))
