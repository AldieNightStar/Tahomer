from pathlib import Path

from tahomer.aliases import Convert, OpenPath, Result
from tahomer.kra import KRA_SUFFIX, extractMergedImage
from tahomer.sidecar import SidecarWorkflow

EDIT_NAME = "Edit in Krita"


class KraWorkflow(SidecarWorkflow):
    def __init__(self, openKra: OpenPath, create: Convert) -> None:
        super().__init__(KRA_SUFFIX, EDIT_NAME, openKra)
        self._create = create

    def edit(self, pngPath: str | Path) -> Result:
        return self._editWith(pngPath, self._create)

    def compile(self, pngPath: str | Path) -> Result:
        return self._compileWith(pngPath, extractMergedImage)