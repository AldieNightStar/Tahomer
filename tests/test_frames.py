import unittest

from tahomer.frames import FrameId, parseFrameName


class ParseFrameNameTest(unittest.TestCase):
    def test_shortForm(self):
        self.assertEqual(parseFrameName("A1"), FrameId("A", 1))

    def test_tahomaSequenceForm(self):
        self.assertEqual(parseFrameName("A.0001"), FrameId("A", 1))

    def test_shortAndSequenceFormsShareKey(self):
        self.assertEqual(parseFrameName("A1").key, parseFrameName("a.0001").key)

    def test_levelEndingWithDigit(self):
        self.assertEqual(parseFrameName("A2.5"), FrameId("A2", 5))

    def test_withoutNumber(self):
        self.assertEqual(parseFrameName("background"), FrameId("background", None))

    def test_labelRoundTrip(self):
        for text in ("A1", "A2.5", "background"):
            self.assertEqual(parseFrameName(parseFrameName(text).label), parseFrameName(text))
