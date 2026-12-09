from collections.abc import Sequence
from pathlib import Path

from tahomer.aliases import OpenPath, Result, Say
from tahomer.cleanup import CleanupPlan, buildPlan
from tahomer.deletion import deletePath
from tahomer.exporter import exportFiles
from tahomer.frames import parseFrameName
from tahomer.library import FrameFile, FrameLibrary
from tahomer.scene_categories import SceneUsageCache, readScenes
from tahomer.svg_workflow import SvgWorkflow


class ProjectSession:
    def __init__(self, root: str | Path, openFile: OpenPath, say: Say, svg: SvgWorkflow) -> None:
        self.root = Path(root)
        self._openFile = openFile
        self._say = say
        self._svg = svg
        self._sceneCache = SceneUsageCache()
        self._sceneProblems: list[str] = []
        self._library = FrameLibrary(())
        self.refresh()

    def refresh(self) -> None:
        scenes, problems = readScenes(self.root, self._sceneCache)
        self._sceneProblems = problems
        self._library = FrameLibrary.scan(self.root, scenes)
        self._say(self._describeRefresh(problems))

    def categoryCounts(self) -> tuple[tuple[str, int], ...]:
        return self._library.categoryCounts()

    def search(self, text: str, category: str | None = None) -> tuple[FrameFile, ...]:
        return self._library.search(text, category)

    def openFrame(self, text: str, category: str | None = None) -> bool:
        matches = self._library.find(parseFrameName(text), category)
        if len(matches) != 1:
            self._say(self._describeMatches(text, len(matches)))
            return False
        return self.openFile(matches[0])

    def openFile(self, frameFile: FrameFile) -> bool:
        return self._report(self._openFile(frameFile.path))

    def svgExists(self, frameFile: FrameFile) -> bool:
        return self._svg.exists(frameFile.path)

    def editSvg(self, frameFile: FrameFile, withImage: bool = False) -> bool:
        return self._report(self._svg.edit(frameFile.path, withImage))

    def compileSvg(self, frameFile: FrameFile) -> bool:
        return self._report(self._svg.compile(frameFile.path))

    def deleteFile(self, frameFile: FrameFile) -> Result:
        deleted, message = deletePath(frameFile.path)
        if not deleted or not self._svg.exists(frameFile.path):
            return deleted, message
        _, svgMessage = self._svg.delete(frameFile.path)
        return deleted, f"{message}; {svgMessage}"

    def planCleanup(self) -> CleanupPlan:
        self.refresh()
        return buildPlan(self._library, self._sceneProblems)

    def cleanupLabel(self, frameFile: FrameFile) -> str:
        label = frameFile.path.relative_to(self.root).as_posix()
        if self._svg.exists(frameFile.path):
            return f"{label} (+ SVG)"
        return label

    def cleanUp(self, frameFiles: Sequence[FrameFile]) -> tuple[int, list[str]]:
        deleted = 0
        failures: list[str] = []
        for frameFile in frameFiles:
            done, message = self.deleteFile(frameFile)
            if done:
                deleted += 1
            else:
                failures.append(message)
        return deleted, failures

    def deleteSvg(self, frameFile: FrameFile) -> bool:
        return self._report(self._svg.delete(frameFile.path))

    def export(self, frameFiles: Sequence[FrameFile], destination: str | Path) -> tuple[Path, ...]:
        copied = exportFiles(frameFiles, destination)
        self._say(f"Exported {len(copied)} files to {destination}")
        return copied

    def _report(self, result: Result) -> bool:
        succeeded, message = result
        self._say(message)
        return succeeded

    def _describeRefresh(self, problems: list[str]) -> str:
        message = f"{len(self._library.files)} files in {self.root}"
        if len(problems) == 0:
            return message
        return f"{message}; cannot read {len(problems)} scene(s), first: {problems[0]}"

    @staticmethod
    def _describeMatches(text: str, count: int) -> str:
        if count == 0:
            return f"'{text}' not found in this folder"
        return f"{count} files match '{text}', double-click the one you want"
