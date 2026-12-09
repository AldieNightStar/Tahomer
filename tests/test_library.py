from collections.abc import Iterable

from tahomer.file_walk import pathKey
from tahomer.frames import parseFrameName
from tahomer.library import FrameFile, FrameLibrary
from tests.support import TempDirTestCase


class FrameLibraryTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch("extras/A.0001.png")
        self.touch("extras/A.0002.png")
        self.touch("extras/A.0010.png")
        self.touch("drawings/B1.png")
        self.touch("drawings/notes.txt")
        self.touch(".hidden/A.0001.png")
        self.library = FrameLibrary.scan(self.root)

    def names(self, files: Iterable[FrameFile]) -> list[str]:
        return [f.path.name for f in files]

    def test_scanSkipsHiddenFoldersAndNonPng(self) -> None:
        self.assertEqual(len(self.library.files), 4)

    def test_filesAreSortedByLevelThenNumber(self) -> None:
        self.assertEqual(
            self.names(self.library.files),
            ["A.0001.png", "A.0002.png", "A.0010.png", "B1.png"],
        )

    def test_findMatchesBothNamingForms(self) -> None:
        self.assertEqual(self.names(self.library.find(parseFrameName("A1"))), ["A.0001.png"])
        self.assertEqual(self.names(self.library.find(parseFrameName("B.0001"))), ["B1.png"])

    def test_searchWithNumberIsExact(self) -> None:
        self.assertEqual(self.names(self.library.search("A1")), ["A.0001.png"])

    def test_searchWithLevelOnlyIsPrefix(self) -> None:
        self.assertEqual(len(self.library.search("a")), 3)

    def test_emptySearchReturnsEverything(self) -> None:
        self.assertEqual(len(self.library.search("  ")), 4)

    def test_unknownFrameFindsNothing(self) -> None:
        self.assertEqual(self.library.find(parseFrameName("Z9")), ())


class SceneCategoryTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch("extras/A.0001.png")
        self.touch("extras/A.0002.png")
        self.touch("extras/B.0001.png")
        used = frozenset({pathKey(self.root / "extras" / "A.0001.png")})
        self.library = FrameLibrary.scan(self.root, {"scene: s": used})

    def names(self, files: Iterable[FrameFile]) -> list[str]:
        return [f.path.name for f in files]

    def test_sceneIsListedAfterFoldersWithItsOwnCount(self) -> None:
        self.assertEqual(self.library.categoryCounts(), (("extras", 3), ("scene: s", 1)))

    def test_sceneListsOnlyItsFiles(self) -> None:
        self.assertEqual(self.names(self.library.search("", "scene: s")), ["A.0001.png"])
        self.assertEqual(self.names(self.library.search("a", "scene: s")), ["A.0001.png"])

    def test_frameOutsideTheSceneIsNotFound(self) -> None:
        self.assertEqual(self.library.find(parseFrameName("A2"), "scene: s"), ())
        self.assertEqual(len(self.library.find(parseFrameName("A2"), "extras")), 1)

    def test_folderStillListsEverything(self) -> None:
        self.assertEqual(len(self.library.search("", "extras")), 3)
