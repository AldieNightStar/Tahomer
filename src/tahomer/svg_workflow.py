from pathlib import Path

from tahomer.aliases import OpenPath, RenderSvg, Result
from tahomer.deletion import deletePath
from tahomer.svg import buildSvgText, parsePngSize, readPngBytes, svgPathFor

CREATED_TEMPLATE = "Created {name}"
SIZE_FAILED_TEMPLATE = "Cannot read the size of {name}"
WRITE_FAILED_TEMPLATE = "Cannot write {name}: {error}"
NOTHING_TO_DELETE_TEMPLATE = "{name} does not exist"
MISSING_TEMPLATE = "{name} does not exist. Use Edit SVG first."


class SvgWorkflow:
    def __init__(self, openSvg: OpenPath, render: RenderSvg) -> None:
        self._openSvg = openSvg
        self._render = render

    def exists(self, pngPath: str | Path) -> bool:
        return svgPathFor(pngPath).exists()

    def _create(self, pngPath: str | Path, withImage: bool = False) -> Result:
        pngPath = Path(pngPath)
        svgPath = svgPathFor(pngPath)
        data = readPngBytes(pngPath)
        size = parsePngSize(data)
        if size is None:
            return False, SIZE_FAILED_TEMPLATE.format(name=pngPath.name)
        text = buildSvgText(size[0], size[1], data if withImage else None)
        try:
            svgPath.write_text(text, encoding="utf-8")
        except OSError as error:
            return False, WRITE_FAILED_TEMPLATE.format(name=svgPath.name, error=error)
        return True, CREATED_TEMPLATE.format(name=svgPath.name)

    def edit(self, pngPath: str | Path, withImage: bool = False) -> Result:
        if not self.exists(pngPath):
            created, message = self._create(pngPath, withImage)
            if not created:
                return False, message
        return self._openSvg(svgPathFor(pngPath))

    def delete(self, pngPath: str | Path) -> Result:
        svgPath = svgPathFor(pngPath)
        if not svgPath.exists():
            return False, NOTHING_TO_DELETE_TEMPLATE.format(name=svgPath.name)
        return deletePath(svgPath)

    def compile(self, pngPath: str | Path) -> Result:
        svgPath = svgPathFor(pngPath)
        if not svgPath.exists():
            return False, MISSING_TEMPLATE.format(name=svgPath.name)
        return self._render(svgPath, Path(pngPath))
