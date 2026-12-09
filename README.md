# Tahomer

Browse the PNG frames of a Tahoma2D project, edit them in Krita, draw SVGs in Inkscape and export frames. No dependencies except Python with tkinter.

## Run

```
./run.sh                  # start the app
./run.sh path/to/project  # open a project directly
```

Needs [uv](https://docs.astral.sh/uv/). Works on Windows (git-bash) and Linux.

## Basics

- Choose a project, then a folder or a scene (`scene: ...`) in the list on the left.
- Type a frame name (`A1`, `A 1` or `A.0001`) and press Enter to search.
- Double-click a frame to edit it in Krita. The `.kra` is created next to the PNG on first use. Change the double-click action in File > Double-click action.
- Right-click a frame for the rest: Compile from KRA (writes the result back to the PNG), the same actions for SVG with Inkscape, Copy name, Delete.
- Export results... copies the found frames to a folder.
- File > Clean... deletes PNGs that no scene uses any more.

More: [usage](doc/usage.md), [config](doc/config.md), [scene files](doc/scenes.md), [architecture and tests](doc/architecture.md).
