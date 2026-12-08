import tempfile
import unittest
from pathlib import Path


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)

    def touch(self, relativePath, content=b""):
        path = self.root / relativePath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path
