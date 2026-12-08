from pathlib import Path

from tahomer.exporter import exportFiles
from tahomer.frames import parseFrameName
from tahomer.library import FrameLibrary


class ProjectSession:
    def __init__(self, root, openFile, say):
        self.root = Path(root)
        self._openFile = openFile
        self._say = say
        self._library = FrameLibrary(())
        self.refresh()

    def refresh(self):
        self._library = FrameLibrary.scan(self.root)
        self._say(f"{len(self._library.files)} frames in {self.root}")

    def search(self, text):
        return self._library.search(text)

    def openFrame(self, text):
        matches = self._library.find(parseFrameName(text))
        if len(matches) != 1:
            self._say(self._describeMatches(text, len(matches)))
            return False
        return self.openFile(matches[0])

    def openFile(self, frameFile):
        opened, message = self._openFile(frameFile.path)
        self._say(message)
        return opened

    def export(self, frameFiles, destination):
        copied = exportFiles(frameFiles, destination)
        self._say(f"Exported {len(copied)} files to {destination}")
        return copied

    @staticmethod
    def _describeMatches(text, count):
        if count == 0:
            return f"Frame '{text}' not found"
        return f"{count} files match '{text}', double-click the one you want"
