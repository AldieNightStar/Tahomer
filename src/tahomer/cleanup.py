from dataclasses import dataclass

from tahomer.library import FrameFile, FrameLibrary

NO_SCENES_PROBLEM = "No scenes found, so every PNG would look unused. Nothing was cleaned."
UNREADABLE_PROBLEM = (
    "A scene cannot be read, so its PNGs cannot be told apart from unused ones. "
    "Nothing was cleaned."
)


@dataclass(frozen=True)
class CleanupPlan:
    files: tuple[FrameFile, ...] = ()
    problem: str = ""


def buildPlan(library: FrameLibrary, sceneProblems: list[str]) -> CleanupPlan:
    if len(sceneProblems) > 0:
        return CleanupPlan(problem=UNREADABLE_PROBLEM)
    if not library.hasScenes:
        return CleanupPlan(problem=NO_SCENES_PROBLEM)
    return CleanupPlan(files=library.unusedFiles())
