from pathlib import Path

from tahomer.aliases import Result
from tahomer.editor import ExternalEditor, isInkscape, isKrita, programCommand
from tahomer.exporter import exportFiles
from tahomer.library import makeFrameFile
from tests.support import TempDirTestCase, makeSession

NOT_CONFIGURED = "not configured"


class ExternalEditorTest(TempDirTestCase):
    def test_fileIsAppendedToTheCommand(self) -> None:
        launched: list[list[str]] = []
        editor = ExternalEditor(("krita",), NOT_CONFIGURED, launched.append)
        opened, _ = editor.open(self.root / "A.kra")
        self.assertTrue(opened)
        self.assertEqual(launched[0], ["krita", str(self.root / "A.kra")])

    def test_unconfiguredEditorFailsWithItsMessage(self) -> None:
        opened, message = ExternalEditor((), NOT_CONFIGURED).open("A.svg")
        self.assertFalse(opened)
        self.assertEqual(message, NOT_CONFIGURED)

    def test_missingProgramFailsWithMessage(self) -> None:
        def failingLauncher(arguments: list[str]) -> None:
            raise FileNotFoundError("nope")

        opened, message = ExternalEditor(("x",), NOT_CONFIGURED, failingLauncher).open("A.png")
        self.assertFalse(opened)
        self.assertIn("nope", message)


class InkscapeTest(TempDirTestCase):
    def test_inkscapeProgramNamesAreAccepted(self) -> None:
        self.assertTrue(isInkscape("C:/Program Files/Inkscape/bin/inkscape.exe"))
        self.assertTrue(isInkscape("/usr/bin/Inkscape"))

    def test_otherProgramsAreRejected(self) -> None:
        self.assertFalse(isInkscape("C:/Program Files/Krita (x64)/bin/krita.exe"))
        self.assertFalse(isInkscape("inkscape-helper.exe"))

    def test_commandIsJustThePath(self) -> None:
        self.assertEqual(programCommand("ink"), ("ink",))

    def test_emptyPathGivesNoCommand(self) -> None:
        self.assertEqual(programCommand(""), ())


class KritaTest(TempDirTestCase):
    def test_kritaProgramNamesAreAccepted(self) -> None:
        self.assertTrue(isKrita("C:/Program Files/Krita (x64)/bin/krita.exe"))
        self.assertTrue(isKrita("/usr/bin/Krita"))
        self.assertTrue(isKrita("krita.com"))

    def test_otherProgramsAreRejected(self) -> None:
        self.assertFalse(isKrita("C:/Program Files/Inkscape/bin/inkscape.exe"))
        self.assertFalse(isKrita("kritarunner.exe"))


class ExporterTest(TempDirTestCase):
    def test_sameNamesFromDifferentFoldersAreKept(self) -> None:
        first = makeFrameFile(self.touch("one/A.0001.png", b"1"))
        second = makeFrameFile(self.touch("two/A.0001.png", b"2"))
        copied = exportFiles([first, second], self.root / "out")
        self.assertEqual([p.name for p in copied], ["A.0001.png", "A.0001_1.png"])
        self.assertEqual(copied[1].read_bytes(), b"2")


class ProjectSessionTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch("A.0001.png")
        self.touch("sub/A1.png")
        self.touch("B.0002.png")
        self.opened: list[str] = []
        self.said: list[str] = []
        self.session = makeSession(self.root, self.said.append, self.fakeOpen)

    def fakeOpen(self, path: Path) -> Result:
        self.opened.append(path.name)
        return True, f"opened {path.name}"

    def test_uniqueFrameIsOpened(self) -> None:
        self.assertTrue(self.session.openFrame("B2"))
        self.assertEqual(self.opened, ["B.0002.kra"])
        self.assertTrue((self.root / "B.0002.kra").exists())

    def test_ambiguousFrameIsNotOpened(self) -> None:
        self.assertFalse(self.session.openFrame("A1"))
        self.assertEqual(self.opened, [])
        self.assertIn("2 files match", self.said[-1])

    def test_sameFrameInTwoFoldersOpensTheChosenOne(self) -> None:
        self.assertTrue(self.session.openFrame("A1", "sub"))
        self.assertEqual(self.opened, ["A1.kra"])

    def test_frameFromAnotherFolderIsNotFound(self) -> None:
        self.assertFalse(self.session.openFrame("B2", "sub"))
        self.assertIn("not found", self.said[-1])

    def test_deleteRemovesFile(self) -> None:
        ok, message = self.session.deleteFile(makeFrameFile(self.root / "A.0001.png"))
        self.assertTrue(ok)
        self.assertFalse((self.root / "A.0001.png").exists())

    def test_deleteMissingFileReportsError(self) -> None:
        ok, message = self.session.deleteFile(makeFrameFile(self.root / "missing.png"))
        self.assertFalse(ok)
        self.assertIn("Cannot delete", message)

    def test_unknownFrameIsReported(self) -> None:
        self.assertFalse(self.session.openFrame("Z1"))
        self.assertIn("not found", self.said[-1])
