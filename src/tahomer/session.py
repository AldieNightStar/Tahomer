from collections.abc import Sequence
from pathlib import Path

from tahomer.aliases import Result, Say
from tahomer.cleanup import CleanupPlan, buildPlan
from tahomer.deletion import deletePath
from tahomer.exporter import exportFiles
from tahomer.frames import parseFrameName
from tahomer.library import FrameFile, FrameLibrary
from tahomer.kra_workflow import KraWorkflow
from tahomer.scene_categories import SceneUsageCache, readScenes
from tahomer.sidecar import SidecarWorkflow
from tahomer.svg_workflow import SvgWorkflow


class ProjectSession:
    def __init__(self, root: str | Path, say: Say, svg: SvgWorkflow, kra: KraWorkflow) -> None:
        self.root = Path(root)
        self._say = say
        self._svg = svg
        self._kra = kra
        self._sidecars: tuple[SidecarWorkflow, ...] = (svg, kra)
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
        return self.editKra(matches[0])

    def editKra(self, frameFile: FrameFile) -> bool:
        return self._report(self._kra.edit(frameFile.path))

    def compileKra(self, frameFile: FrameFile) -> bool:
        return self._report(self._kra.compile(frameFile.path))

    def deleteKra(self, frameFile: FrameFile) -> bool:
        return self._report(self._kra.delete(frameFile.path))

    def kraExists(self, frameFile: FrameFile) -> bool:
        return self._kra.exists(frameFile.path)

    def svgExists(self, frameFile: FrameFile) -> bool:
        return self._svg.exists(frameFile.path)

    def editSvg(self, frameFile: FrameFile, withImage: bool = False) -> bool:
        return self._report(self._svg.edit(frameFile.path, withImage))

    def compileSvg(self, frameFile: FrameFile) -> bool:
        return self._report(self._svg.compile(frameFile.path))

    def deleteFile(self, frameFile: FrameFile) -> Result:
        deleted, message = deletePath(frameFile.path)
        if not deleted:
            return False, message
        messages = [message]
        for workflow in self._existingSidecars(frameFile):
            messages.append(workflow.delete(frameFile.path)[1])
        return True, "; ".join(messages)

    def fileNames(self, frameFile: FrameFile) -> list[str]:
        names = [frameFile.path.name]
        for workflow in self._existingSidecars(frameFile):
            names.append(workflow.pathFor(frameFile.path).name)
        return names

    def planCleanup(self) -> CleanupPlan:
        self.refresh()
        return buildPlan(self._library, self._sceneProblems)

    def cleanupLabel(self, frameFile: FrameFile) -> str:
        label = frameFile.path.relative_to(self.root).as_posix()
        labels: list[str] = []
        for workflow in self._existingSidecars(frameFile):
            labels.append(workflow.label)
        if len(labels) == 0:
            return label
        return f"{label} (+ {', '.join(labels)})"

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

    def _existingSidecars(self, frameFile: FrameFile) -> list[SidecarWorkflow]:
        existing: list[SidecarWorkflow] = []
        for workflow in self._sidecars:
            if workflow.exists(frameFile.path):
                existing.append(workflow)
        return existing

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
