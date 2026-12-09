# Scene files (.tnz)

`tahomer.scene.TnzScene` reads a Tahoma2D scene (`.tnz`, XML) without any dependency. It is read-only: Tahomer never writes scenes.

```python
from tahomer.scene import TnzScene

scene = TnzScene.load("My Cartoon/scenes/Medusa2.tnz")
scene.frameAt(0, 0)      # FrameId(level='Q', number=1); .label is "Q 1"
scene.framePaths()       # {"Q 1": Path(".../extras/Q.0001.png"), ...}
scene.usedPngs()         # sorted, unique PNG paths
```

| Method | Result |
| --- | --- |
| `TnzScene.load(path)` | Reads the scene and resolves PNG paths through the project's `tahomaproject.xml` |
| `frameAt(row, column)` | `FrameId` of the cell, or `None` for an empty cell |
| `cellAt(row, column)` | `SceneCell` (row, column, frame, PNG path), or `None` |
| `cells` | Cells of the main xsheet, ordered by column then row |
| `framePaths()` | Dictionary from a frame name such as `"A 1"` to its PNG path (`.name` gives the file name) |
| `usedPngs()` | Sorted list of the PNG files the scene uses |

Rows and columns start at 0 (Tahoma2D shows rows from 1).

## What is read

- Levels: name and file pattern (`+extras\A..png` means `<project>/extras/A.0001.png`). `+extras` is a project folder alias; without a project file the alias name is used as the folder.
- Cells: each `<cell>` is a run `row count level frame step`. The run covers `count` rows, and the frame grows by `step` per row (`0` holds the frame). A frame such as `0009b` keeps its letter in the file name (`A.0009b.png`).
- `framePaths()` and `usedPngs()` also include frames used inside sub-xsheets. `frameAt` and `cells` only describe the main xsheet.

## Limits

- Sub-xsheet cells and stop frames (`x`) have no frame in `frameAt`.
- A frame name drops the letter (`A 9` for `A.0009b.png`), so two files that differ only by letter share one name in `framePaths()`; the last one wins.
- Only level columns are read. Other column types (sound and so on) are skipped.
- A relative level folder is resolved against the scene's folder; this was not checked against Tahoma2D.
- The selected cell and current frame are not in the scene file (it only stores the scene, not the editor state), so they cannot be read from it.
