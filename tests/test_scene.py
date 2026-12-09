from pathlib import Path

from tahomer.scene import TnzScene
from tests.support import TempDirTestCase

SCENE = """<tnz version="71.1">
<levelSet><levels>
<level id="1">
  A
  <info dpix="120"/><path>"+extras\\\\A..png"</path></level>
<level id="7" />
<childLevel id="9"><xsheet id="10"><columns><levelColumn id="11"><cells>
<cell> 0 2 <level id="1" />0004 1 </cell>
</cells></levelColumn></columns></xsheet></childLevel>
</levels></levelSet>
<xsheet><columns>
<levelColumn id="2"><cells>
<cell>
  0 1 <level id="1" />0001 0
</cell>
<cell> 2 3 <level id="1" />0002 1 </cell>
<cell> 5 1 <level id="1" />x 0 </cell>
<cell> 8 1 <childLevel id="9" />0001 1 </cell>
<cell> 9 1 <level id="1" />0009b 0 </cell>
</cells></levelColumn>
<levelColumn id="3"><cells>
<cell> 0 4 <level id="7">
  P
  <info dpix="120"/><path>"+extras\\\\Sub\\\\P..png"</path></level>0001 0 </cell>
</cells></levelColumn>
</columns></xsheet></tnz>
"""
PROJECT = '<project><folders><folder name="extras" path="{path}"/></folders></project>'
SCENE_FILE = "scenes/test.tnz"


class TnzSceneTest(TempDirTestCase):
    def loadScene(self, extrasPath: str | None = "extras") -> TnzScene:
        if extrasPath is not None:
            self.touch("tahomaproject.xml", PROJECT.format(path=extrasPath).encode())
        scenePath = self.touch(SCENE_FILE, SCENE.encode())
        return TnzScene.load(scenePath)

    def labelAt(self, scene: TnzScene, row: int, column: int) -> str | None:
        frameId = scene.frameAt(row, column)
        if frameId is None:
            return None
        return frameId.label

    def test_cellPositionGivesFrameName(self) -> None:
        scene = self.loadScene()
        self.assertEqual(self.labelAt(scene, 0, 0), "A 1")
        self.assertEqual(self.labelAt(scene, 0, 1), "P 1")

    def test_emptyPositionHasNoFrame(self) -> None:
        self.assertIsNone(self.loadScene().frameAt(1, 0))

    def test_stepRunCountsFramesUp(self) -> None:
        scene = self.loadScene()
        self.assertEqual(self.labelAt(scene, 2, 0), "A 2")
        self.assertEqual(self.labelAt(scene, 4, 0), "A 4")

    def test_holdRunRepeatsTheFrame(self) -> None:
        scene = self.loadScene()
        self.assertEqual(self.labelAt(scene, 3, 1), "P 1")

    def test_stopFrameHasNoFrame(self) -> None:
        self.assertIsNone(self.loadScene().frameAt(5, 0))

    def test_subXsheetCellHasNoFrame(self) -> None:
        self.assertIsNone(self.loadScene().frameAt(8, 0))

    def test_framePathsMapNamesToPngs(self) -> None:
        paths = self.loadScene().framePaths()
        self.assertEqual(paths["A 1"], self.root / "extras" / "A.0001.png")
        self.assertEqual(paths["P 1"], self.root / "extras" / "Sub" / "P.0001.png")

    def test_framePathsKeepLetterSuffixInFileName(self) -> None:
        self.assertEqual(self.loadScene().framePaths()["A 9"].name, "A.0009b.png")

    def test_framePathsIncludeSubXsheetFrames(self) -> None:
        paths = self.loadScene().framePaths()
        self.assertEqual(paths["A 5"], self.root / "extras" / "A.0005.png")

    def test_usedPngsAreUniqueAndSorted(self) -> None:
        names: list[str] = []
        for path in self.loadScene().usedPngs():
            names.append(path.name)
        expected = ["A.0001.png", "A.0002.png", "A.0003.png", "A.0004.png"]
        self.assertEqual(names[:4], expected)
        self.assertEqual(len(names), len(set(names)))
        self.assertIn("A.0005.png", names)

    def test_projectFolderAliasIsResolved(self) -> None:
        paths = self.loadScene("art").framePaths()
        self.assertEqual(paths["A 1"], self.root / "art" / "A.0001.png")

    def test_withoutProjectFileAliasNameIsTheFolder(self) -> None:
        paths = self.loadScene(None).framePaths()
        self.assertEqual(paths["A 1"], self.root / "extras" / "A.0001.png")

    def test_cellsAreOrderedByColumnThenRow(self) -> None:
        cells = self.loadScene().cells
        order: list[tuple[int, int]] = []
        for cell in cells:
            order.append((cell.column, cell.row))
        self.assertEqual(order, sorted(order))
        self.assertIsInstance(cells[0].path, Path)
