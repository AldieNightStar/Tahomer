# Configuration

File: `~/.tahomer/config.json` (File > Show config location in the app). Missing keys fall back to defaults; keys the app does not know are ignored.

| Key | Meaning | Default |
| --- | --- | --- |
| `recentProjects` | Recently opened project folders, newest first, at most 10 | `[]` |
| `kritaPath` | Path of the Krita program, used to edit frames (it also creates the KRA from the PNG). File > Set Krita refuses any other program. An earlier `editorCommand` that points to Krita is taken over | Krita if found |
| `inkscapePath` | Path of the Inkscape program, used to open SVGs and to compile them to PNG. File > Set Inkscape refuses any other program | Inkscape if found |
| `doubleClickAction` | What double-clicking a thumbnail does: `krita`, `inkscape` or `copyName`. Unknown values fall back to `krita` (the earlier values `editor` and `svg` still work) | `krita` |
| `exportFolder` | Last export destination | `""` |
| `thumbnailSize` | Thumbnail size in pixels | `128` |
| `pageSize` | Thumbnails per page | `60` |

Example:

```json
{
  "recentProjects": ["D:/Animation/My Cartoon"],
  "kritaPath": "C:/Program Files/Krita (x64)/bin/krita.exe",
  "inkscapePath": "C:/Program Files/Inkscape/bin/inkscape.exe",
  "doubleClickAction": "krita",
  "exportFolder": "D:/Exports",
  "thumbnailSize": 128,
  "pageSize": 60
}
```

## Krita resource folder

Creating a KRA runs the Krita command line with `--resource-location ~/.tahomer/krita-resources`. This folder is created automatically and is not configurable. It is separate from the folder your Krita window uses, so both can run at the same time. Deleting it is safe; Krita fills it again.

## Categories

There is nothing to configure: every folder that contains PNGs is a category, named by its path inside the project (`extras`, `extras/Kerf`, `scenes/sceneIcons`). Files directly in the project folder go to `(project root)`. A folder does not include its subfolders.