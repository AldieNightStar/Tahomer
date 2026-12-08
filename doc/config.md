# Configuration

File: `~/.tahomer/config.json` (File > Show config location in the app). Missing keys fall back to defaults.

| Key | Meaning | Default |
| --- | --- | --- |
| `recentProjects` | Recently opened project folders, newest first, at most 10 | `[]` |
| `editorCommand` | Program and arguments; `{file}` is replaced by the PNG path, and appended if absent | Krita if found |
| `exportFolder` | Last export destination | `""` |
| `thumbnailSize` | Thumbnail size in pixels | `128` |

Example:

```json
{
  "recentProjects": ["D:/Animation/sandbox"],
  "editorCommand": ["C:/Program Files/Krita (x64)/bin/krita.exe", "{file}"],
  "exportFolder": "D:/Exports",
  "thumbnailSize": 128
}
```
