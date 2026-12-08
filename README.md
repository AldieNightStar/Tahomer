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
- Type a frame name in the Frame box. `A1` finds `A.0001.png` as well as `A1.png`. The grid filters while you type; `A` shows every frame of level A.
- Enter, or Open in editor, opens the typed frame. If several files match, double-click the one you want.
- Double-click a thumbnail or right-click it for Open, Copy name, Copy file name, Copy path.
- Export shown... copies every thumbnail currently shown to a folder you choose.
- Thumbnails refresh when the window gets focus again (for example after saving in Krita).

## Configuration

`~/.tahomer/config.json`, created with defaults on first start. See [doc/config.md](doc/config.md).

## Project layout

See [doc/architecture.md](doc/architecture.md).
