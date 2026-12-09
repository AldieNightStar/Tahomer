import base64
import struct
from pathlib import Path

from tahomer.sidecar import sidecarPath

SVG_SUFFIX = ".svg"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_HEADER_SIZE = 24
PNG_SIZE_OFFSET = 16
PNG_SIZE_FORMAT = ">II"
SVG_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:xlink="http://www.w3.org/1999/xlink"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd"
     width="{width}px" height="{height}px" viewBox="0 0 {width} {height}">
{layers}</svg>
"""
DRAWING_LAYER = '  <g id="layer2" inkscape:groupmode="layer" inkscape:label="Drawing"/>\n'
ORIGINAL_LAYER = """  <g id="layer1" inkscape:groupmode="layer" inkscape:label="Original" sodipodi:insensitive="true">
    <image id="original" x="0" y="0" width="{width}" height="{height}" xlink:href="data:image/png;base64,{data}"/>
  </g>
"""


def svgPathFor(pngPath: str | Path) -> Path:
    return sidecarPath(pngPath, SVG_SUFFIX)


def readPngBytes(pngPath: str | Path) -> bytes | None:
    try:
        return Path(pngPath).read_bytes()
    except OSError:
        return None


def parsePngSize(data: bytes | None) -> tuple[int, int] | None:
    if data is None or len(data) < PNG_HEADER_SIZE or not data.startswith(PNG_SIGNATURE):
        return None
    width, height = struct.unpack(PNG_SIZE_FORMAT, data[PNG_SIZE_OFFSET:PNG_HEADER_SIZE])
    return width, height


def buildSvgText(width: int, height: int, pngData: bytes | None = None) -> str:
    layers = DRAWING_LAYER
    if pngData is not None:
        encoded = base64.b64encode(pngData).decode("ascii")
        layers = ORIGINAL_LAYER.format(width=width, height=height, data=encoded) + layers
    return SVG_TEMPLATE.format(width=width, height=height, layers=layers)
