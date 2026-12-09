# Configuration

File: `~/.tahomer/config.json` (File > Show config location in the app). Missing keys fall back to defaults; keys the app does not know are ignored.

| Key | Meaning | Default |
| --- | --- | --- |
| `recentProjects` | Recently opened project folders, newest first, at most 10 | `[]` |
| `editorCommand` | Program and arguments; `{file}` is replaced by the PNG path, and appended if absent | Krita if found |
| `inkscapePath` | Path of the Inkscape program, used to open SVGs and to compile them to PNG. File > Set Inkscape refuses any other program | Inkscape if found |
| `doubleClickAction` | What double-clicking a thumbnail does: `editor`, `inkscape` or `copyName`. Unknown values fall back to `editor` | `editor` |
| `exportFolder` | Last export destination | `""` |
| `thumbnailSize` | Thumbnail size in pixels | `128` |
| `pageSize` | Thumbnails per page | `60` |

Example:

```json
{
  "recentProjects": ["D:/Animation/My Cartoon"],
  "editorCommand": ["C:/Program Files/Krita (x64)/bin/krita.exe", "{file}"],
  "inkscapePath": "C:/Program Files/Inkscape/bin/inkscape.exe",
  "doubleClickAction": "editor",
  "exportFolder": "D:/Exports",
  "thumbnailSize": 128,
  "pageSize": 60
}
```

## Categories

There is nothing to configure: every folder that contains PNGs is a category, named by its path inside the project (`extras`, `extras/Kerf`, `scenes/sceneIcons`). Files directly in the project folder go to `(project root)`. A folder does not include its subfolders.