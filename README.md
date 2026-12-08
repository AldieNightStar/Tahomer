# Tahomer

Browse the PNG frames of a Tahoma2D project, open any frame in an external editor (Krita by default) and export frames. No dependencies: only the Python standard library (tkinter).

## Run

```
./run.sh                 # start the app
./run.sh path/to/project # start and open a project directly
./run.sh test            # run the unit tests
```

Works on Linux and on Windows (git-bash). Requires [uv](https://docs.astral.sh/uv/) and a Python with tkinter (uv's managed Python on Windows has it; on Linux install your distro's `python3-tk` if missing).

## Usage

- Start screen: pick a recent project or click Browse.
- Nothing is loaded until you choose a folder in the Folders list on the left. Every folder that contains PNGs is its own category, shown by its path inside the project with its PNG count (for example `extras`, `extras/Kerf`, `scenes/sceneIcons`).
- Results are paged (60 thumbnails per page by default), so big projects stay fast.
- Type a frame name in the Frame box and press Enter or click Search. Typing alone does not search. `A1`, `A 1`, `A-1` and `A.0001` all find the same frame (`A.0001.png` as well as `A1.png`), and `A` lists every frame of level A. Search only looks inside the chosen folder.
- Open in editor opens the typed frame (for example `A1`) directly in the editor. If several files match, search for it and double-click the one you want.
- Double-click a thumbnail, or right-click it for Open, Copy name, Copy file name, Copy path. Delete... removes the file from disk after a confirmation (it cannot be undone; a scene that uses the frame will show it as missing). Thumbnails are captioned in the same `A 3` form that Copy name copies.
- Export results... copies all results of the current search (every page) to a folder you choose.
- Thumbnails refresh when the window gets focus again (for example after saving in Krita).
## Configuration

`~/.tahomer/config.json`, created with defaults on first start. See [doc/config.md](doc/config.md).

## Project layout

See [doc/architecture.md](doc/architecture.md).
