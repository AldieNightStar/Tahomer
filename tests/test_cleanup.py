from tahomer.cleanup import NO_SCENES_PROBLEM, UNREADABLE_PROBLEM, buildPlan
from tahomer.library import FrameFile, FrameLibrary, makeFrameFile
from tests.support import TempDirTestCase, buildSceneText, makeSession

SCENE_FILE = "scenes/one.tnz"
SCENE_CATEGORY = "scene: scenes/one"
USED_PNG = "extras/A.0001.png"
UNUSED_PNG = "extras/A.0002.png"
OTHER_FOLDER_PNG = "icons/I.0001.png"


class CleanupTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch(USED_PNG)
        self.touch(UNUSED_PNG)
        self.touch("extras/A.0002.svg")
        self.touch(OTHER_FOLDER_PNG)
        self.touch(SCENE_FILE, buildSceneText((("A", 1),)))
        self.said: list[str] = []
        self.session = makeSession(self.root, self.said.append)

    def names(self, files: tuple[FrameFile, ...]) -> list[str]:
        return [f.path.relative_to(self.root).as_posix() for f in files]

    def test_planListsUnusedFilesInFoldersOfUsedOnes(self) -> None:
        plan = self.session.planCleanup()
        self.assertEqual(plan.problem, "")
        self.assertEqual(self.names(plan.files), [UNUSED_PNG])

    def test_labelMarksExistingSvg(self) -> None:
        plan = self.session.planCleanup()
        self.assertEqual(self.session.cleanupLabel(plan.files[0]), f"{UNUSED_PNG} (+ SVG)")

    def test_cleanUpDeletesPngAndSvg(self) -> None:
        plan = self.session.planCleanup()
        deleted, failures = self.session.cleanUp(plan.files)
        self.assertEqual((deleted, failures), (1, []))
        self.assertFalse((self.root / UNUSED_PNG).exists())
        self.assertFalse((self.root / "extras" / "A.0002.svg").exists())
        self.assertTrue((self.root / USED_PNG).exists())
        self.assertTrue((self.root / OTHER_FOLDER_PNG).exists())

    def test_cleanUpReportsFailures(self) -> None:
        missing = makeFrameFile(self.root / "gone.png")
        deleted, failures = self.session.cleanUp((missing,))
        self.assertEqual(deleted, 0)
        self.assertEqual(len(failures), 1)

    def test_labelListsEverySidecar(self) -> None:
        self.touch("extras/A.0002.kra")
        plan = self.session.planCleanup()
        self.assertEqual(self.session.cleanupLabel(plan.files[0]), f"{UNUSED_PNG} (+ SVG, KRA)")

    def test_cleanUpAlsoDeletesKra(self) -> None:
        self.touch("extras/A.0002.kra")
        plan = self.session.planCleanup()
        self.session.cleanUp(plan.files)
        self.assertFalse((self.root / "extras" / "A.0002.kra").exists())

    def test_noScenesMeansNoCleaning(self) -> None:
        library = FrameLibrary.scan(self.root, {})
        plan = buildPlan(library, [])
        self.assertEqual(plan.problem, NO_SCENES_PROBLEM)
        self.assertEqual(plan.files, ())

    def test_unreadableSceneMeansNoCleaning(self) -> None:
        library = FrameLibrary.scan(self.root, {})
        plan = buildPlan(library, ["bad.tnz"])
        self.assertEqual(plan.problem, UNREADABLE_PROBLEM)

    def test_deletingPngAlsoDeletesItsSvg(self) -> None:
        frameFile = makeFrameFile(self.root / UNUSED_PNG)
        ok, message = self.session.deleteFile(frameFile)
        self.assertTrue(ok)
        self.assertFalse((self.root / "extras" / "A.0002.svg").exists())
        self.assertIn(";", message)

    def test_fileNamesListThePngAndItsSidecars(self) -> None:
        self.touch("extras/A.0002.kra")
        frameFile = makeFrameFile(self.root / UNUSED_PNG)
        self.assertEqual(
            self.session.fileNames(frameFile), ["A.0002.png", "A.0002.svg", "A.0002.kra"]
        )