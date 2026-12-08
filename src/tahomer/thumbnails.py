import math
import tkinter as tk
from pathlib import Path


class ThumbnailCache:
    def __init__(self, size: int) -> None:
        self._size = size
        self._images: dict[Path, tuple[int, tk.PhotoImage | None]] = {}

    def get(self, path: Path) -> tk.PhotoImage | None:
        modified = self._modifiedAt(path)
        if modified is None:
            return None
        cached = self._images.get(path)
        if cached is None or cached[0] != modified:
            cached = (modified, self._load(path))
            self._images[path] = cached
        return cached[1]

    @staticmethod
    def _modifiedAt(path: Path) -> int | None:
        try:
            return path.stat().st_mtime_ns
        except OSError:
            return None

    def _load(self, path: Path) -> tk.PhotoImage | None:
        try:
            image = tk.PhotoImage(file=str(path))
        except tk.TclError:
            return None
        return self._shrink(image)

    def _shrink(self, image: tk.PhotoImage) -> tk.PhotoImage:
        longest = max(image.width(), image.height())
        factor = max(1, math.ceil(longest / self._size))
        if factor == 1:
            return image
        return image.subsample(factor)
