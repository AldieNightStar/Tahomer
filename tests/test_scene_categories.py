import os

from tahomer.file_walk import pathKey
from tahomer.library import FrameLibrary
from tahomer.scene_categories import SceneUsageCache, readScenes, sceneCategoryName
from tahomer.session import ProjectSession
from tahomer.svg_workflow import SvgWorkflow
from tests.support import TempDirTestCase, buildSceneText

SCENE_FILE = "scenes/one.tnz"
SCENE_CATEGORY = "scene: scenes/one"


class SceneCategoriesTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch("extras/A.0001.png")
        self.touch("extras/A.0002.png")
        self.touch("extras/B.0001.png")
        self.touch(SCENE_FILE, buildSceneText((("A", 1), ("B", 1))))
        self.cache = SceneUsageCache()

    def test_categoryNameIsTheRelativeScenePath(self) -> None:
        self.assertEqual(sceneCategoryName(self.root, self.root / SCENE_FILE), SCENE_CATEGORY)

    def test_sceneGivesOnlyItsUsedPngs(self) -> None:
        scenes, problems = readScenes(self.root, self.cache)
        self.assertEqual(problems, [])
        keys = scenes[SCENE_CATEGORY]
        self.assertIn(pathKey(self.root / "extras" / "A.0001.png"), keys)
        self.assertNotIn(pathKey(self.root / "extras" / "A.0002.png"), keys)

    def test_changedSceneIsReadAgain(self) -> None:
        readScenes(self.root, self.cache)
        self.rewrite(SCENE_FILE, buildSceneText((("A", 1), ("A", 2))))
        keys = readScenes(self.root, self.cache)[0][SCENE_CATEGORY]
        self.assertIn(pathKey(self.root / "extras" / "A.0002.png"), keys)

    def test_unchangedSceneIsNotParsedAgain(self) -> None:
        readScenes(self.root, self.cache)
        scenePath = self.root / SCENE_FILE
        stat = scenePath.stat()
        scenePath.write_bytes(b"broken")
        os.utime(scenePath, ns=(stat.st_atime_ns, stat.st_mtime_ns))
        scenes, problems = readScenes(self.root, self.cache)
        self.assertEqual(problems, [])
        self.assertIn(SCENE_CATEGORY, scenes)

    def test_unreadableSceneIsReportedAndOthersStay(self) -> None:
        self.touch("scenes/bad.tnz", b"<tnz")
        scenes, problems = readScenes(self.root, self.cache)
        self.assertEqual(len(problems), 1)
        self.assertIn("bad.tnz", problems[0])
        self.assertIn(SCENE_CATEGORY, scenes)

    def test_libraryListsSceneAfterFolders(self) -> None:
        scenes, _ = readScenes(self.root, self.cache)
        counts = FrameLibrary.scan(self.root, scenes).categoryCounts()
        self.assertEqual(counts, (("extras", 3), (SCENE_CATEGORY, 2)))


class SceneSessionTest(TempDirTestCase):
    def test_refreshPicksUpAddedImageAndChangedScene(self) -> None:
        self.touch("extras/A.0001.png")
        self.touch(SCENE_FILE, buildSceneText((("A", 1),)))
        svg = SvgWorkflow(lambda path: (True, "opened"), lambda svgPath, pngPath: (True, "ok"))
        said: list[str] = []
        session = ProjectSession(self.root, lambda path: (True, "opened"), said.append, svg)
        self.assertEqual(dict(session.categoryCounts())[SCENE_CATEGORY], 1)
        self.touch("extras/A.0002.png")
        self.rewrite(SCENE_FILE, buildSceneText((("A", 1), ("A", 2))))
        session.refresh()
        self.assertEqual(dict(session.categoryCounts())[SCENE_CATEGORY], 2)
        self.assertEqual(len(session.search("A", SCENE_CATEGORY)), 2)

    def test_unreadableSceneIsMentionedInTheStatus(self) -> None:
        self.touch("extras/A.0001.png")
        self.touch("scenes/bad.tnz", b"<tnz")
        svg = SvgWorkflow(lambda path: (True, "opened"), lambda svgPath, pngPath: (True, "ok"))
        said: list[str] = []
        ProjectSession(self.root, lambda path: (True, "opened"), said.append, svg)
        self.assertIn("cannot read 1 scene", said[-1])
