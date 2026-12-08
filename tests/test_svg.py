import base64
import struct
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from tahomer.aliases import Result
from tahomer.svg import buildSvgText, parsePngSize, readPngBytes, svgPathFor
from tahomer.svg_renderer import SvgRenderer
from tahomer.svg_workflow import SvgWorkflow
from tests.support import TempDirTestCase

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def makePng(width: int, height: int) -> bytes:
    header = struct.pack(">I4sII", 13, b"IHDR", width, height)
    return PNG_SIGNATURE + header


class SvgFilesTest(TempDirTestCase):
    def test_svgPathSitsNextToPng(self) -> None:
        self.assertEqual(svgPathFor(self.root / "A.0001.png"), self.root / "A.0001.svg")

    def test_pngSizeIsParsed(self) -> None:
        self.assertEqual(parsePngSize(makePng(640, 360)), (640, 360))

    def test_invalidPngHasNoSize(self) -> None:
        self.assertIsNone(parsePngSize(b"not a png"))

    def test_missingPngHasNoBytesAndNoSize(self) -> None:
        data = readPngBytes(self.root / "missing.png")
        self.assertIsNone(data)
        self.assertIsNone(parsePngSize(data))

    def test_templateUsesPngSize(self) -> None:
        text = buildSvgText(640, 360)
        self.assertIn('width="640px"', text)
        self.assertIn('viewBox="0 0 640 360"', text)

    def test_templateWithoutImageHasNoImageElement(self) -> None:
        self.assertNotIn("<image", buildSvgText(640, 360))

    def test_templateWithImageEmbedsBase64(self) -> None:
        data = makePng(2, 2)
        text = buildSvgText(2, 2, data)
        self.assertIn("data:image/png;base64," + base64.b64encode(data).decode("ascii"), text)
        self.assertIn('sodipodi:insensitive="true"', text)


class SvgWorkflowTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.png = self.touch("A.0001.png", makePng(100, 50))
        self.opened: list[str] = []
        self.rendered: list[tuple[str, str]] = []
        self.workflow = SvgWorkflow(self.fakeOpen, self.fakeRender)

    def fakeOpen(self, path: Path) -> Result:
        self.opened.append(path.name)
        return True, "opened"

    def fakeRender(self, svgPath: Path, pngPath: Path) -> Result:
        self.rendered.append((svgPath.name, pngPath.name))
        return True, "compiled"

    def test_editWritesSvgWithPngSize(self) -> None:
        self.workflow.edit(self.png)
        self.assertIn('width="100px"', (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_editWithoutImageDoesNotEmbedPng(self) -> None:
        self.workflow.edit(self.png)
        self.assertNotIn("<image", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_embeddedImageSurvivesDeletingPng(self) -> None:
        self.workflow.edit(self.png, True)
        self.png.unlink()
        self.assertIn("base64,", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_editFailsForInvalidPng(self) -> None:
        broken = self.touch("B.png", b"broken")
        edited, message = self.workflow.edit(broken)
        self.assertFalse(edited)
        self.assertIn("Cannot read the size", message)
        self.assertFalse((self.root / "B.svg").exists())
        self.assertEqual(self.opened, [])

    def test_editCreatesMissingSvgThenOpensIt(self) -> None:
        self.assertTrue(self.workflow.edit(self.png)[0])
        self.assertTrue((self.root / "A.0001.svg").exists())
        self.assertEqual(self.opened, ["A.0001.svg"])

    def test_editWithImageEmbedsPngInNewSvg(self) -> None:
        self.workflow.edit(self.png, True)
        self.assertIn("<image", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_editKeepsExistingSvg(self) -> None:
        self.touch("A.0001.svg", b"mine")
        self.workflow.edit(self.png)
        self.assertEqual((self.root / "A.0001.svg").read_bytes(), b"mine")

    def test_deleteRemovesOnlySvg(self) -> None:
        self.touch("A.0001.svg", b"<svg/>")
        deleted, _ = self.workflow.delete(self.png)
        self.assertTrue(deleted)
        self.assertFalse((self.root / "A.0001.svg").exists())
        self.assertTrue(self.png.exists())

    def test_deleteWithoutSvgFails(self) -> None:
        deleted, message = self.workflow.delete(self.png)
        self.assertFalse(deleted)
        self.assertIn("does not exist", message)

    def test_compileWithoutSvgFails(self) -> None:
        compiled, message = self.workflow.compile(self.png)
        self.assertFalse(compiled)
        self.assertIn("Edit SVG first", message)
        self.assertEqual(self.rendered, [])

    def test_compileRendersSvgOverPng(self) -> None:
        self.touch("A.0001.svg", b"<svg/>")
        self.assertTrue(self.workflow.compile(self.png)[0])
        self.assertEqual(self.rendered, [("A.0001.svg", "A.0001.png")])


class SvgRendererTest(TempDirTestCase):
    def makeRunner(self, returncode: int = 0, stderr: str = "") -> Callable[..., Any]:
        self.calls: list[list[str]] = []

        def runner(arguments: list[str], **options: Any) -> SimpleNamespace:
            self.calls.append(arguments)
            return SimpleNamespace(returncode=returncode, stderr=stderr)

        return runner

    def test_inkscapeIsCalledWithExportArguments(self) -> None:
        renderer = SvgRenderer(("ink", "{file}"), self.makeRunner())
        rendered, _ = renderer.render(self.root / "A.svg", self.root / "A.png")
        self.assertTrue(rendered)
        self.assertEqual(
            self.calls[0],
            [
                "ink",
                str(self.root / "A.svg"),
                "--export-type=png",
                f"--export-filename={self.root / 'A.png'}",
            ],
        )

    def test_unconfiguredRendererFails(self) -> None:
        rendered, message = SvgRenderer(()).render(self.root / "A.svg", self.root / "A.png")
        self.assertFalse(rendered)
        self.assertIn("No SVG editor", message)

    def test_failureCarriesInkscapeMessage(self) -> None:
        renderer = SvgRenderer(("ink",), self.makeRunner(1, "broken svg"))
        rendered, message = renderer.render(self.root / "A.svg", self.root / "A.png")
        self.assertFalse(rendered)
        self.assertIn("broken svg", message)

    def test_missingProgramFailsWithMessage(self) -> None:
        def failingRunner(arguments: list[str], **options: Any) -> SimpleNamespace:
            raise FileNotFoundError("nope")

        rendered, message = SvgRenderer(("ink",), failingRunner).render(
            self.root / "A.svg", self.root / "A.png"
        )
        self.assertFalse(rendered)
        self.assertIn("nope", message)
