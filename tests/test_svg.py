import base64
import struct
from types import SimpleNamespace

from tahomer.svg import buildSvgText, parsePngSize, readPngBytes, svgPathFor
from tahomer.svg_renderer import SvgRenderer
from tahomer.svg_workflow import SvgWorkflow
from tests.support import TempDirTestCase

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def makePng(width, height):
    header = struct.pack(">I4sII", 13, b"IHDR", width, height)
    return PNG_SIGNATURE + header


class SvgFilesTest(TempDirTestCase):
    def test_svgPathSitsNextToPng(self):
        self.assertEqual(svgPathFor(self.root / "A.0001.png"), self.root / "A.0001.svg")

    def test_pngSizeIsParsed(self):
        self.assertEqual(parsePngSize(makePng(640, 360)), (640, 360))

    def test_invalidPngHasNoSize(self):
        self.assertIsNone(parsePngSize(b"not a png"))

    def test_missingPngHasNoBytesAndNoSize(self):
        data = readPngBytes(self.root / "missing.png")
        self.assertIsNone(data)
        self.assertIsNone(parsePngSize(data))

    def test_templateUsesPngSize(self):
        text = buildSvgText(640, 360)
        self.assertIn('width="640px"', text)
        self.assertIn('viewBox="0 0 640 360"', text)

    def test_templateWithoutImageHasNoImageElement(self):
        self.assertNotIn("<image", buildSvgText(640, 360))

    def test_templateWithImageEmbedsBase64(self):
        data = makePng(2, 2)
        text = buildSvgText(2, 2, data)
        self.assertIn("data:image/png;base64," + base64.b64encode(data).decode("ascii"), text)
        self.assertIn('sodipodi:insensitive="true"', text)


class SvgWorkflowTest(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.png = self.touch("A.0001.png", makePng(100, 50))
        self.opened = []
        self.rendered = []
        self.workflow = SvgWorkflow(self.fakeOpen, self.fakeRender)

    def fakeOpen(self, path):
        self.opened.append(path.name)
        return True, "opened"

    def fakeRender(self, svgPath, pngPath):
        self.rendered.append((svgPath.name, pngPath.name))
        return True, "compiled"

    def test_createWritesSvgWithPngSize(self):
        created, _ = self.workflow.create(self.png)
        self.assertTrue(created)
        self.assertIn('width="100px"', (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_createWithoutImageDoesNotEmbedPng(self):
        self.workflow.create(self.png)
        self.assertNotIn("<image", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_createWithImageEmbedsPng(self):
        self.workflow.create(self.png, True)
        self.assertIn("<image", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_embeddedImageSurvivesDeletingPng(self):
        self.workflow.create(self.png, True)
        self.png.unlink()
        self.assertIn("base64,", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_createReplacesExistingSvg(self):
        self.touch("A.0001.svg", b"old")
        self.workflow.create(self.png)
        self.assertNotEqual((self.root / "A.0001.svg").read_bytes(), b"old")

    def test_createFailsForInvalidPng(self):
        broken = self.touch("B.png", b"broken")
        created, message = self.workflow.create(broken)
        self.assertFalse(created)
        self.assertIn("Cannot read the size", message)
        self.assertFalse((self.root / "B.svg").exists())

    def test_editCreatesMissingSvgThenOpensIt(self):
        self.assertTrue(self.workflow.edit(self.png)[0])
        self.assertTrue((self.root / "A.0001.svg").exists())
        self.assertEqual(self.opened, ["A.0001.svg"])

    def test_editWithImageEmbedsPngInNewSvg(self):
        self.workflow.edit(self.png, True)
        self.assertIn("<image", (self.root / "A.0001.svg").read_text(encoding="utf-8"))

    def test_editKeepsExistingSvg(self):
        self.touch("A.0001.svg", b"mine")
        self.workflow.edit(self.png)
        self.assertEqual((self.root / "A.0001.svg").read_bytes(), b"mine")

    def test_deleteRemovesOnlySvg(self):
        self.touch("A.0001.svg", b"<svg/>")
        deleted, _ = self.workflow.delete(self.png)
        self.assertTrue(deleted)
        self.assertFalse((self.root / "A.0001.svg").exists())
        self.assertTrue(self.png.exists())

    def test_deleteWithoutSvgFails(self):
        deleted, message = self.workflow.delete(self.png)
        self.assertFalse(deleted)
        self.assertIn("does not exist", message)

    def test_compileWithoutSvgFails(self):
        compiled, message = self.workflow.compile(self.png)
        self.assertFalse(compiled)
        self.assertIn("Create SVG first", message)
        self.assertEqual(self.rendered, [])

    def test_compileRendersSvgOverPng(self):
        self.touch("A.0001.svg", b"<svg/>")
        self.assertTrue(self.workflow.compile(self.png)[0])
        self.assertEqual(self.rendered, [("A.0001.svg", "A.0001.png")])


class SvgRendererTest(TempDirTestCase):
    def makeRunner(self, returncode=0, stderr=""):
        self.calls = []

        def runner(arguments, **options):
            self.calls.append(arguments)
            return SimpleNamespace(returncode=returncode, stderr=stderr)

        return runner

    def test_inkscapeIsCalledWithExportArguments(self):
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

    def test_unconfiguredRendererFails(self):
        rendered, message = SvgRenderer(()).render(self.root / "A.svg", self.root / "A.png")
        self.assertFalse(rendered)
        self.assertIn("No SVG editor", message)

    def test_failureCarriesInkscapeMessage(self):
        renderer = SvgRenderer(("ink",), self.makeRunner(1, "broken svg"))
        rendered, message = renderer.render(self.root / "A.svg", self.root / "A.png")
        self.assertFalse(rendered)
        self.assertIn("broken svg", message)

    def test_missingProgramFailsWithMessage(self):
        def failingRunner(arguments, **options):
            raise FileNotFoundError("nope")

        rendered, message = SvgRenderer(("ink",), failingRunner).render(
            self.root / "A.svg", self.root / "A.png"
        )
        self.assertFalse(rendered)
        self.assertIn("nope", message)
