from tahomer.editor import ExternalEditor
from tahomer.exporter import exportFiles
from tahomer.library import makeFrameFile
from tahomer.session import ProjectSession
from tahomer.svg_workflow import SvgWorkflow
from tests.support import TempDirTestCase


class ExternalEditorTest(TempDirTestCase):
    def test_placeholderIsReplaced(self):
        launched = []
        editor = ExternalEditor(("krita", "--open", "{file}"), launched.append)
        opened, _ = editor.open(self.root / "A.png")
        self.assertTrue(opened)
        self.assertEqual(launched[0], ["krita", "--open", str(self.root / "A.png")])

    def test_fileIsAppendedWithoutPlaceholder(self):
        launched = []
        ExternalEditor(("krita",), launched.append).open("A.png")
        self.assertEqual(launched[0], ["krita", "A.png"])

    def test_unconfiguredEditorFails(self):
        opened, _ = ExternalEditor(()).open("A.png")
        self.assertFalse(opened)

    def test_notConfiguredMessageIsCustomizable(self):
        _, message = ExternalEditor((), notConfiguredMessage="none").open("A.svg")
        self.assertEqual(message, "none")

    def test_missingProgramFailsWithMessage(self):
        def failingLauncher(arguments):
            raise FileNotFoundError("nope")

        opened, message = ExternalEditor(("x",), failingLauncher).open("A.png")
        self.assertFalse(opened)
        self.assertIn("nope", message)


class ExporterTest(TempDirTestCase):
    def test_sameNamesFromDifferentFoldersAreKept(self):
        first = makeFrameFile(self.touch("one/A.0001.png", b"1"))
        second = makeFrameFile(self.touch("two/A.0001.png", b"2"))
        copied = exportFiles([first, second], self.root / "out")
        self.assertEqual([p.name for p in copied], ["A.0001.png", "A.0001_1.png"])
        self.assertEqual(copied[1].read_bytes(), b"2")


class ProjectSessionTest(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.touch("A.0001.png")
        self.touch("sub/A1.png")
        self.touch("B.0002.png")
        self.opened = []
        self.said = []
        svg = SvgWorkflow(self.fakeOpen, lambda svgPath, pngPath: (True, "compiled"))
        self.session = ProjectSession(self.root, self.fakeOpen, self.said.append, svg)

    def fakeOpen(self, path):
        self.opened.append(path.name)
        return True, f"opened {path.name}"

    def test_uniqueFrameIsOpened(self):
        self.assertTrue(self.session.openFrame("B2"))
        self.assertEqual(self.opened, ["B.0002.png"])

    def test_ambiguousFrameIsNotOpened(self):
        self.assertFalse(self.session.openFrame("A1"))
        self.assertEqual(self.opened, [])
        self.assertIn("2 files match", self.said[-1])

    def test_sameFrameInTwoFoldersOpensTheChosenOne(self):
        self.assertTrue(self.session.openFrame("A1", "sub"))
        self.assertEqual(self.opened, ["A1.png"])

    def test_frameFromAnotherFolderIsNotFound(self):
        self.assertFalse(self.session.openFrame("B2", "sub"))
        self.assertIn("not found", self.said[-1])

    def test_deleteRemovesFile(self):
        ok, message = self.session.deleteFile(makeFrameFile(self.root / "A.0001.png"))
        self.assertTrue(ok)
        self.assertFalse((self.root / "A.0001.png").exists())

    def test_deleteMissingFileReportsError(self):
        ok, message = self.session.deleteFile(makeFrameFile(self.root / "missing.png"))
        self.assertFalse(ok)
        self.assertIn("Cannot delete", message)

    def test_unknownFrameIsReported(self):
        self.assertFalse(self.session.openFrame("Z1"))
        self.assertIn("not found", self.said[-1])
