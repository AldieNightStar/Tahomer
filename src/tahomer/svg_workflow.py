from pathlib import Path

from tahomer.aliases import Convert, OpenPath, Result
from tahomer.sidecar import SidecarWorkflow
from tahomer.svg import SVG_SUFFIX, buildSvgText, parsePngSize, readPngBytes

EDIT_NAME = "Edit SVG"
CREATED_TEMPLATE = "Created {name}"
SIZE_FAILED_TEMPLATE = "Cannot read the size of {name}"
WRITE_FAILED_TEMPLATE = "Cannot write {name}: {error}"


class SvgWorkflow(SidecarWorkflow):
    def __init__(self, openSvg: OpenPath, render: Convert) -> None:
        super().__init__(SVG_SUFFIX, EDIT_NAME, openSvg)
        self._render = render

    def edit(self, pngPath: str | Path, withImage: bool = False) -> Result:
        return self._editWith(pngPath, lambda png, svg: self._create(png, svg, withImage))

    def compile(self, pngPath: str | Path) -> Result:
        return self._compileWith(pngPath, self._render)

    def _create(self, pngPath: Path, svgPath: Path, withImage: bool) -> Result:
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