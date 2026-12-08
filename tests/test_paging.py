import unittest

from tahomer.paging import clampPage, pageCount, slicePage


class PagingTest(unittest.TestCase):
    def test_pageCountRoundsUpAndHasAtLeastOnePage(self) -> None:
        self.assertEqual(pageCount(0, 10), 1)
        self.assertEqual(pageCount(10, 10), 1)
        self.assertEqual(pageCount(11, 10), 2)

    def test_clampPageStaysInRange(self) -> None:
        self.assertEqual(clampPage(-1, 25, 10), 0)
        self.assertEqual(clampPage(5, 25, 10), 2)
        self.assertEqual(clampPage(1, 0, 10), 0)

    def test_slicePage(self) -> None:
        items = tuple(range(25))
        self.assertEqual(slicePage(items, 0, 10), tuple(range(10)))
        self.assertEqual(slicePage(items, 2, 10), (20, 21, 22, 23, 24))