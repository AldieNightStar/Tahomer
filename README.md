# Tahomer

Browse the PNG frames of a Tahoma2D project, edit any frame in Krita (a .kra file next to the PNG), keep an SVG next to a frame (Inkscape) and export frames. No dependencies: only the Python standard library (tkinter).

## Run

```
./run.sh                 # start the app
./run.sh path/to/project # start and open a project directly
./run.sh test            # run the unit tests
uvx mypy                 # type check (strict, configured in pyproject.toml)
uvx pyright              # same checks as Pylance in VS Code (strict, configured in pyproject.toml)
```

Works on Linux and on Windows (git-bash). Requires [uv](https://docs.astral.sh/uv/) and a Python with tkinter (uv's managed Python on Windows has it; on Linux install your distro's `python3-tk` if missing).

## Usage

- Start screen: pick a recent project or click Browse.
- Nothing is loaded until you choose a folder in the Folders list on the left. Every folder that contains PNGs is its own category, shown by its path inside the project with its PNG count (for example `extras`, `extras/Kerf`, `scenes/sceneIcons`).
- Every scene (`.tnz`) in the project is also listed in the Folders list, after the folders, as `scene: scenes/Name`. Choosing it lists only the PNGs that scene uses (also inside its sub-scenes), so frames of other scenes do not get in the way. Search, export and the menus work the same inside a scene.
- Refresh (or returning to the window) rescans the PNGs and rereads every scene that was saved since, so a new image or a newly saved scene shows up. A scene that cannot be read is skipped and named in the status bar.
- Results are paged (60 thumbnails per page by default), so big projects stay fast.
- Type a frame name in the Frame box and press Enter or click Search. Typing alone does not search. `A1`, `A 1`, `A-1` and `A.0001` all find the same frame (`A.0001.png` as well as `A1.png`), and `A` lists every frame of level A. Search only looks inside the chosen folder.
- Edit in Krita opens the typed frame (for example `A1`) in Krita. If several files match, search for it and double-click the one you want.
- Double-click a thumbnail to run the double-click action: Edit in Krita (default), Edit in Inkscape or Copy name. Change it any time in File > Double-click action; the choice is saved. Right-click a thumbnail for the Krita and SVG actions, Copy name, Copy file name, Copy path. Delete... removes the file from disk after a confirmation (it cannot be undone; a scene that uses the frame will show it as missing). Thumbnails are captioned in the same `A 3` form that Copy name copies.
- Right-click a frame for the Krita actions. The KRA always sits next to the PNG with the same name (`A.0001.png` and `A.0001.kra`). KRA files are not listed and have no thumbnails.
  - Edit in Krita opens the KRA in Krita. If the KRA does not exist, Krita first creates it from the PNG (the PNG becomes its base layer; this takes a few seconds, longer while Krita is running), then it is opened. An existing KRA is opened as it is.
  - Krita is started for the creation with its own resource folder (`~/.tahomer/krita-resources`, option `--resource-location`). Without it, a Krita window that is already open locks Krita's resource database and the creation waits until that window is closed.
  - Compile from KRA takes the flattened image that Krita stores in the KRA when you save and replaces the PNG with it, so Tahoma2D shows the result. It needs no Krita install and works as soon as the KRA was saved.
  - Delete KRA... removes the KRA after a confirmation; the PNG stays. To start over from the PNG, delete the KRA and use Edit in Krita again.
  - Krita is found automatically on start. If it is not found, or you want another install, use File > Set Krita... and choose the krita program; any other program is refused.
- Right-click a frame for the SVG actions. The SVG always sits next to the PNG with the same name (`A.0001.png` and `A.0001.svg`). SVG files are not listed and have no thumbnails.
  - Edit SVG opens the SVG in Inkscape. If the SVG does not exist it is created first, empty and with the PNG's size. An existing SVG is opened as it is.
  - Edit SVG with image does the same, but a new SVG also gets the PNG embedded as base64 in a locked layer named Original, so the SVG does not depend on the PNG file any more.
  - Delete SVG... removes the SVG after a confirmation; the PNG stays. To start a frame's SVG over (for example to embed the image), delete it and use Edit SVG again.
  - Compile from SVG renders the SVG with Inkscape and replaces the PNG, so Tahoma2D shows the result. The background is transparent. An embedded Original layer is rendered too; hide it in Inkscape if you only want the drawing.
  - Inkscape is found automatically on start. If it is not found, or you want another install, use File > Set Inkscape... and choose the inkscape program; any other program is refused. Edit SVG and Compile from SVG both use it.
- Export results... copies all results of the current search (every page) to a folder you choose.
- Deleting a PNG also deletes its KRA and SVG; the confirmation names every file.
- File > Clean... lists the PNGs (and their KRAs and SVGs) that no scene uses any more and deletes them after a confirmation. Only folders that contain at least one PNG used by a scene are checked, so unrelated folders stay untouched. Nothing is cleaned if there are no scenes or a scene cannot be read. Save your scenes in Tahoma2D first.
- Thumbnails refresh when the window gets focus again (for example after saving in Krita).
## Configuration

`~/.tahomer/config.json`, created with defaults on first start. See [doc/config.md](doc/config.md).

## Scene files

Tahomer can read Tahoma2D scenes (`.tnz`) as a library: frame at a cell, frame name to PNG path, used PNGs. See [doc/scenes.md](doc/scenes.md). The app uses it for the scene entries in the Folders list.

## Project layout

See [doc/architecture.md](doc/architecture.md).
