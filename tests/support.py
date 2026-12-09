import os
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

from tahomer.aliases import Result, Say
from tahomer.kra_workflow import KraWorkflow
from tahomer.session import ProjectSession
from tahomer.svg_workflow import SvgWorkflow

ONE_SECOND_NS = 1_000_000_000
LEVEL_TEMPLATE = '<level id="{id}">{name}<info/><path>"+extras\\\\{name}..png"</path></level>'
CELL_TEMPLATE = '<cell>{row} 1 <level id="{id}" />{frame:04d} 0</cell>'
SCENE_TEMPLATE = (
    '<tnz version="71.1"><levelSet><levels>{levels}</levels></levelSet>'
    '<xsheet><columns><levelColumn id="1"><cells>{cells}</cells></levelColumn></columns></xsheet></tnz>'
)


def okOpen(path: Path) -> Result:
    return True, f"opened {path.name}"


def okRender(sourcePath: Path, pngPath: Path) -> Result:
    return True, "compiled"


def okCreate(pngPath: Path, kraPath: Path) -> Result:
    kraPath.write_bytes(b"kra")
    return True, "created"


def makeSession(
    root: Path, say: Say, openFile: Callable[[Path], Result] = okOpen
) -> ProjectSession:
    svg = SvgWorkflow(openFile, okRender)
    kra = KraWorkflow(openFile, okCreate)
    return ProjectSession(root, say, svg, kra)


def buildSceneText(frames: tuple[tuple[str, int], ...]) -> bytes:
    ids: dict[str, int] = {}
    cells: list[str] = []
    for row, (name, number) in enumerate(frames):
        levelId = ids.setdefault(name, len(ids) + 1)
        cells.append(CELL_TEMPLATE.format(row=row, id=levelId, frame=number))
    levels: list[str] = []
    for name, levelId in ids.items():
        levels.append(LEVEL_TEMPLATE.format(id=levelId, name=name))
    text = SCENE_TEMPLATE.format(levels="".join(levels), cells="".join(cells))
    return text.encode("utf-8")


class TempDirTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.addCleanup(self._temp.cleanup)
        self.root = Path(self._temp.name)

    def touch(self, relativePath: str, content: bytes = b"") -> Path:
        path = self.root / relativePath
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return path

    def rewrite(self, relativePath: str, content: bytes) -> Path:
        path = self.touch(relativePath, content)
        stat = path.stat()
        os.utime(path, ns=(stat.st_atime_ns, stat.st_mtime_ns + ONE_SECOND_NS))
        return path
