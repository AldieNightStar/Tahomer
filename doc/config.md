# Configuration

File: `~/.tahomer/config.json` (File > Show config location in the app). Missing keys fall back to defaults; keys the app does not know are ignored.

| Key | Meaning | Default |
| --- | --- | --- |
| `recentProjects` | Recently opened project folders, newest first, at most 10 | `[]` |
| `editorCommand` | Program and arguments; `{file}` is replaced by the PNG path, and appended if absent | Krita if found |
| `svgEditorCommand` | Program and arguments of the SVG editor; `{file}` works as above. Compile from SVG runs only the program, so it must be Inkscape | Inkscape if found |
| `exportFolder` | Last export destination | `""` |
| `thumbnailSize` | Thumbnail size in pixels | `128` |
| `pageSize` | Thumbnails per page | `60` |

Example:

```json
{
  "recentProjects": ["D:/Animation/My Cartoon"],
  "editorCommand": ["C:/Program Files/Krita (x64)/bin/krita.exe", "{file}"],
  "svgEditorCommand": ["C:/Program Files/Inkscape/bin/inkscape.exe", "{file}"],
  "exportFolder": "D:/Exports",
  "thumbnailSize": 128,
  "pageSize": 60
}
```

## Categories

There is nothing to configure: every folder that contains PNGs is a category, named by its path inside the project (`extras`, `extras/Kerf`, `scenes/sceneIcons`). Files directly in the project folder go to `(project root)`. A folder does not include its subfolders.