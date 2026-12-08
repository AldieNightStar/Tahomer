import unittest
from pathlib import Path

from tahomer.categories import ROOT_CATEGORY_NAME, categorize
from tahomer.frames import parseFrameName
from tahomer.library import FrameLibrary
from tests.support import TempDirTestCase


class CategorizeTest(unittest.TestCase):
    def test_categoryIsTheFolderOfTheFile(self) -> None:
        self.assertEqual(categorize(Path("extras/Kerf/A.0001.png")), "extras/Kerf")

    def test_filesInProjectRootHaveRootCategory(self) -> None:
        self.assertEqual(categorize(Path("A.0001.png")), ROOT_CATEGORY_NAME)


class FolderLibraryTest(TempDirTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.touch("extras/A.0001.png")
        self.touch("extras/A.0002.png")
        self.touch("extras/Kerf/A.0001.png")
        self.touch("scenes/sceneIcons/Kerf.png")
        self.touch("root.png")
        self.library = FrameLibrary.scan(self.root)

    def test_everyFolderWithPngsIsACategoryRootFirst(self) -> None:
        self.assertEqual(
            self.library.categoryCounts(),
            (
                (ROOT_CATEGORY_NAME, 1),
                ("extras", 2),
                ("extras/Kerf", 1),
                ("scenes/sceneIcons", 1),
            ),
        )

    def test_subfoldersAreNotMergedIntoTheirParent(self) -> None:
        self.assertEqual(len(self.library.search("", "extras")), 2)

    def test_sameFrameInTwoFoldersIsFoundSeparately(self) -> None:
        frameId = parseFrameName("A1")
        self.assertEqual(len(self.library.find(frameId)), 2)
        self.assertEqual(len(self.library.find(frameId, "extras")), 1)
        self.assertEqual(len(self.library.find(frameId, "extras/Kerf")), 1)

    def test_searchIsLimitedToFolder(self) -> None:
        self.assertEqual(len(self.library.search("A", "extras/Kerf")), 1)
        self.assertEqual(self.library.search("A1", "scenes/sceneIcons"), ())