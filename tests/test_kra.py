import subprocess
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from tahomer.aliases import Result
from tahomer.kra import MERGED_IMAGE_NAME, extractMergedImage, kraPathFor
from tahomer.kra_creator import KraCreator
from tahomer.kra_workflow import KraWorkflow
from tahomer.program_runner import runProgram
from tests.support import TempDirTestCase, okCreate

MERGED_BYTES = b"merged png bytes"


class KraFilesTest(TempDirTestCase):
    def makeKra(self, name: str, entries: dict[str, bytes]) -> Path:
        path = self.root / name
        with zipfile.ZipFile(path, "w") as archive:
            for entryName, data in entries.items():
                archive.writestr(entryName, data)
        return path

    def test_kraPathSitsNextToPng(self) -> None:
        self.assertEqual(kraPathFor(self.root / "A.0001.png"), self.root / "A.0001.kra")

    def test_mergedImageReplacesPng(self) -> None:
        kra = self.makeKra("A.kra", {MERGED_IMAGE_NAME: MERGED_BYTES})
        png = self.touch("A.png", b"old")
        extracted, message = extractMergedImage(kra, png)
        self.assertTrue(extracted)
        self.assertEqual(png.read_bytes(), MERGED_BYTES)
        self.assertIn("A.kra", message)

    def test_kraWithoutMergedImageFailsAndKeepsPng(self) -> None:
        kra = self.makeKra("A.kra", {"other": b"x"})
        png = self.touch("A.png", b"old")
        extracted, message = extractMergedImage(kra, png)
        self.assertFalse(extracted)
        self.assertIn(MERGED_IMAGE_NAME, message)
        self.assertEqual(png.read_bytes(), b"old")

    def test_brokenKraFailsAndKeepsPng(self) -> None:
        kra = self.touch("A.kra", b"not a zip")
        png = self.touch("A.png", b"old")
        self.assertFalse(extractMergedImage(kra, png)[0])
        self.assertEqual(png.read_bytes(), b"old")


class KraWorkflowTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.png = self.touch("A.0001.png", b"png")
        self.opened: list[str] = []
        self.created: list[str] = []
        self.workflow = KraWorkflow(self.fakeOpen, self.fakeCreate)

    def fakeOpen(self, path: Path) -> Result:
        self.opened.append(path.name)
        return True, "opened"

    def fakeCreate(self, pngPath: Path, kraPath: Path) -> Result:
        self.created.append(kraPath.name)
        return okCreate(pngPath, kraPath)

    def test_editCreatesMissingKraThenOpensIt(self) -> None:
        self.assertTrue(self.workflow.edit(self.png)[0])
        self.assertEqual(self.created, ["A.0001.kra"])
        self.assertEqual(self.opened, ["A.0001.kra"])

    def test_editKeepsExistingKra(self) -> None:
        self.touch("A.0001.kra", b"mine")
        self.workflow.edit(self.png)
        self.assertEqual(self.created, [])
        self.assertEqual((self.root / "A.0001.kra").read_bytes(), b"mine")
        self.assertEqual(self.opened, ["A.0001.kra"])

    def test_failedCreationDoesNotOpen(self) -> None:
        workflow = KraWorkflow(self.fakeOpen, lambda pngPath, kraPath: (False, "no krita"))
        edited, message = workflow.edit(self.png)
        self.assertFalse(edited)
        self.assertEqual(message, "no krita")
        self.assertEqual(self.opened, [])

    def test_compileWithoutKraFails(self) -> None:
        compiled, message = self.workflow.compile(self.png)
        self.assertFalse(compiled)
        self.assertIn("Edit in Krita first", message)

    def test_compileReplacesPngWithMergedImage(self) -> None:
        with zipfile.ZipFile(self.root / "A.0001.kra", "w") as archive:
            archive.writestr(MERGED_IMAGE_NAME, MERGED_BYTES)
        self.assertTrue(self.workflow.compile(self.png)[0])
        self.assertEqual(self.png.read_bytes(), MERGED_BYTES)

    def test_deleteRemovesOnlyKra(self) -> None:
        self.touch("A.0001.kra", b"x")
        self.assertTrue(self.workflow.delete(self.png)[0])
        self.assertFalse((self.root / "A.0001.kra").exists())
        self.assertTrue(self.png.exists())

    def test_deleteWithoutKraFails(self) -> None:
        self.assertFalse(self.workflow.delete(self.png)[0])


class KraCreatorTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.resources = self.root / "krita-resources"

    def makeRunner(self, returncode: int = 0, writes: bool = True) -> Any:
        self.calls: list[list[str]] = []

        def runner(arguments: list[str], **options: Any) -> SimpleNamespace:
            self.calls.append(arguments)
            if writes:
                Path(arguments[-2]).write_bytes(b"kra")
            return SimpleNamespace(returncode=returncode, stderr="krita broke")

        return runner

    def test_kritaIsCalledWithItsOwnResourceFolderAndExportArguments(self) -> None:
        creator = KraCreator("krita", self.resources, self.makeRunner())
        created, _ = creator.create(self.root / "A.png", self.root / "A.kra")
        self.assertTrue(created)
        self.assertEqual(
            self.calls[0],
            [
                "krita",
                "--resource-location",
                str(self.resources),
                "--export",
                "--export-filename",
                str(self.root / "A.kra"),
                str(self.root / "A.png"),
            ],
        )

    def test_resourceFolderIsCreated(self) -> None:
        creator = KraCreator("krita", self.resources, self.makeRunner())
        creator.create(self.root / "A.png", self.root / "A.kra")
        self.assertTrue(self.resources.is_dir())

    def test_unconfiguredCreatorFails(self) -> None:
        created, message = KraCreator("", self.resources).create(self.root / "A.png", self.root / "A.kra")
        self.assertFalse(created)
        self.assertIn("Krita not found", message)

    def test_failureCarriesKritaMessage(self) -> None:
        creator = KraCreator("krita", self.resources, self.makeRunner(returncode=1))
        created, message = creator.create(self.root / "A.png", self.root / "A.kra")
        self.assertFalse(created)
        self.assertIn("krita broke", message)

    def test_missingOutputIsAFailure(self) -> None:
        creator = KraCreator("krita", self.resources, self.makeRunner(writes=False))
        created, message = creator.create(self.root / "A.png", self.root / "A.kra")
        self.assertFalse(created)
        self.assertIn("did not create", message)


class ProgramRunnerTest(TempDirTestCase):
    def test_timeoutIsReported(self) -> None:
        def slowRunner(arguments: list[str], **options: Any) -> SimpleNamespace:
            raise subprocess.TimeoutExpired(arguments, options["timeout"])

        ran, message = runProgram("Krita", ["krita"], slowRunner)
        self.assertFalse(ran)
        self.assertIn("did not finish", message)

    def test_missingProgramIsReported(self) -> None:
        def missingRunner(arguments: list[str], **options: Any) -> SimpleNamespace:
            raise FileNotFoundError("nope")

        ran, message = runProgram("Krita", ["krita"], missingRunner)
        self.assertFalse(ran)
        self.assertIn("nope", message)