from pathlib import Path

from tahomer.deletion import deletePath
from tahomer.exporter import exportFiles
from tahomer.frames import parseFrameName
from tahomer.library import FrameLibrary


class ProjectSession:
    def __init__(self, root, openFile, say, svg):
        self.root = Path(root)
        self._openFile = openFile
        self._say = say
        self._svg = svg
        self._library = FrameLibrary(())
        self.refresh()

    def refresh(self):
        self._library = FrameLibrary.scan(self.root)
        self._say(f"{len(self._library.files)} files in {self.root}")

    def categoryCounts(self):
        return self._library.categoryCounts()

    def search(self, text, category=None):
        return self._library.search(text, category)

    def openFrame(self, text, category=None):
        matches = self._library.find(parseFrameName(text), category)
        if len(matches) != 1:
            self._say(self._describeMatches(text, len(matches)))
            return False
        return self.openFile(matches[0])

    def openFile(self, frameFile):
        return self._report(self._openFile(frameFile.path))

    def svgExists(self, frameFile):
        return self._svg.exists(frameFile.path)

    def createSvg(self, frameFile, withImage=False):
        return self._report(self._svg.create(frameFile.path, withImage))

    def editSvg(self, frameFile, withImage=False):
        return self._report(self._svg.edit(frameFile.path, withImage))

    def compileSvg(self, frameFile):
        return self._report(self._svg.compile(frameFile.path))

    def deleteFile(self, frameFile):
        return deletePath(frameFile.path)

    def deleteSvg(self, frameFile):
        return self._report(self._svg.delete(frameFile.path))

    def export(self, frameFiles, destination):
        copied = exportFiles(frameFiles, destination)
        self._say(f"Exported {len(copied)} files to {destination}")
        return copied

    def _report(self, result):
        succeeded, message = result
        self._say(message)
        return succeeded

    @staticmethod
    def _describeMatches(text, count):
        if count == 0:
            return f"'{text}' not found in this folder"
        return f"{count} files match '{text}', double-click the one you want"
