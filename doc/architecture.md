# Architecture

Logic is separate from the UI; the UI talks to logic only through callbacks.

## Logic (`src/tahomer`)

| Module | Responsibility |
| --- | --- |
| `categories.py` | `categorize`: a PNG's category is the folder it is in, relative to the project |
| `frames.py` | `FrameId` and `parseFrameName`: `A1`, `A.0001` and `A_0001` all mean level `A`, frame 1 |
| `library.py` | `FrameLibrary`: scans a folder for PNGs, `find` (exact frame), `search` (filter) and `categoryCounts`, all optionally limited to a category |
| `session.py` | `ProjectSession`: one open project; opens frames, exports, reports through a `say` callback |
| `editor.py` | `ExternalEditor`: starts the editor program; detects Krita |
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
| `project_view.py` | Search box, folder list, paged grid for one project; search runs only on Enter or the Search button |

`app.py` wires everything together: window, menu, status bar, config saving. `src/start.py` is the entry point used by `run.sh`.

## Tests

`tests/` uses `unittest` only. Run with `./run.sh test`.
