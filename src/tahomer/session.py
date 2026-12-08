from pathlib import Path

from tahomer.exporter import exportFiles
from tahomer.frames import parseFrameName
from tahomer.library import FrameLibrary

DELETE_FAILED_TEMPLATE = "Cannot delete {name}: {error}"
DELETED_TEMPLATE = "Deleted {name}"


class ProjectSession:
    def __init__(self, root, openFile, say):
        self.root = Path(root)
        self._openFile = openFile
        self._say = say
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
        opened, message = self._openFile(frameFile.path)
        self._say(message)
        return opened

    def deleteFile(self, frameFile):
        try:
            frameFile.path.unlink()
        except OSError as error:
            return False, DELETE_FAILED_TEMPLATE.format(name=frameFile.path.name, error=error)
        return True, DELETED_TEMPLATE.format(name=frameFile.path.name)

    def export(self, frameFiles, destination):
        copied = exportFiles(frameFiles, destination)
        self._say(f"Exported {len(copied)} files to {destination}")
        return copied

    @staticmethod
    def _describeMatches(text, count):
        if count == 0:
            return f"'{text}' not found in this folder"
        return f"{count} files match '{text}', double-click the one you want"
