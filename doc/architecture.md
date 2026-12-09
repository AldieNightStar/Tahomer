# Architecture

Logic is separate from the UI; the UI talks to logic only through callbacks.

## Logic (`src/tahomer`)

| Module | Responsibility |
| --- | --- |
| `aliases.py` | Shared types: `Result` (`(succeeded, message)`), `Say`, `OpenPath`, `Convert` (source path, target path) |
| `double_click.py` | `DoubleClickAction` (Krita, Inkscape, copy name), its menu labels and `parseDoubleClickAction` |
| `categories.py` | `categorize`: a PNG's category is the folder it is in, relative to the project |
| `frames.py` | `FrameId` and `parseFrameName`: `A1`, `A.0001` and `A_0001` all mean level `A`, frame 1 |
| `library.py` | `FrameLibrary`: scans a folder for PNGs, `find` (exact frame), `search` (filter) and `categoryCounts`, all optionally limited to a category. A category is a folder or a scene (a set of PNG paths) |
| `cleanup.py` | `buildPlan`: the list of unused PNGs to delete, or a problem text when cleaning would be unsafe (no scenes, unreadable scene) |
| `session.py` | `ProjectSession`: one open project; edits frames in Krita, SVG and KRA actions, deletes a PNG with its sidecar files, cleanup, exports, reports through a `say` callback |
| `editor.py` | `ExternalEditor`: starts a program with a file (Krita and Inkscape use the same class); detects Krita and Inkscape; `isKrita` and `isInkscape` check a chosen program |
| `program_runner.py` | `runProgram`: runs a program, returns `(succeeded, message)`, handles start errors, failures and a timeout |
| `sidecar.py` | `SidecarWorkflow`: the shared part of the SVG and KRA workflows (file next to the PNG: exists, delete, create-then-open, compile) |
| `kra.py` | `kraPathFor` and `extractMergedImage`: a `.kra` is a zip; its `mergedimage.png` (the flattened image Krita saves) replaces the PNG |
| `kra_creator.py` | `KraCreator`: runs `krita --resource-location <own folder> --export --export-filename file.kra file.png` to make a KRA from a PNG. The own resource folder (`defaultKritaResourceFolder` in `config.py`) keeps the process from waiting on the resource database that a running Krita window locks |
| `kra_workflow.py` | `KraWorkflow`: Edit in Krita (creates a missing KRA first), delete and compile |
| `svg.py` | `svgPathFor` (SVG next to the PNG), `readPngBytes`, `parsePngSize` (from the PNG header) and `buildSvgText` (SVG of that size, optionally with the PNG embedded as base64) |
| `svg_workflow.py` | `SvgWorkflow`: edit (creates a missing SVG, with or without the embedded image) and compile; Inkscape opening and the renderer come in as callbacks |
| `svg_renderer.py` | `SvgRenderer`: runs Inkscape (`--export-type=png --export-filename`) to render an SVG over its PNG |
| `deletion.py` | `deletePath`: deletes one file and returns `(deleted, message)`; used for PNGs, SVGs and KRAs |
| `scene.py` | `TnzScene`: frame at a cell position, frame name to PNG path dictionary, list of used PNGs; see [scenes.md](scenes.md) |
| `tnz_reader.py` | Parses a `.tnz` XML file into levels and cell runs |
| `tahoma_project.py` | Finds the project (`tahomaproject.xml`) and resolves folder aliases such as `+extras` |
| `scene_categories.py` | Scene categories: `readScenes` finds every `.tnz` and returns the PNGs each one uses; `SceneUsageCache` rereads a scene only when its modification time changed |
| `file_walk.py` | `walkFiles` (visible files with a suffix) and `pathKey` (normalized path for comparing) |
| `exporter.py` | `exportFiles`: copies PNGs, keeps names unique |
| `config.py` | Immutable `Config` and `ConfigStore` (JSON file, defaults generated if missing) |
| `paging.py` | `pageCount`, `clampPage`, `slicePage`: pure paging helpers |
| `thumbnails.py` | `ThumbnailCache`: tkinter thumbnails, invalidated when the file changes |

## UI (`src/tahomer/ui`)

| Module | Responsibility |
| --- | --- |
| `widgets.py` | Shared helpers: `addButton`, mouse wheel binding |
| `category_list.py` | `CategoryList`: folder list on the left with PNG counts, nothing selected at start |
| `page_bar.py` | `PageBar`: previous / next buttons and page label |
| `thumbnail_grid.py` | `ThumbnailGrid` and `ThumbnailCell`: scrollable, lazily loaded thumbnails |
| `start_view.py` | Recent projects list and Browse |
| `list_dialog.py` | `askConfirmList`: modal confirmation with a scrollable list, used by File > Clean |
| `project_view.py` | Search box, folder list, paged grid for one project; search runs only on Enter or the Search button |

`app.py` wires everything together: window, menu, status bar, config saving. `src/start.py` is the entry point used by `run.sh`.

## Typing

All code is fully typed and passes `mypy --strict` (`uvx mypy`) and `pyright` in strict mode (`uvx pyright`, the checker behind Pylance; `src` is its import root). New code must be typed too. Empty lists get an explicit type (`items: list[str] = []`) because pyright does not infer it from later `append` calls.

## Tests

`tests/` uses `unittest` only. Run with `./run.sh test`.
