import math
import tkinter as tk


class ThumbnailCache:
    def __init__(self, size):
        self._size = size
        self._images = {}

    def get(self, path):
        modified = self._modifiedAt(path)
        if modified is None:
            return None
        cached = self._images.get(path)
        if cached is None or cached[0] != modified:
            cached = (modified, self._load(path))
            self._images[path] = cached
        return cached[1]

    @staticmethod
    def _modifiedAt(path):
        try:
            return path.stat().st_mtime_ns
        except OSError:
            return None

    def _load(self, path):
        try:
            image = tk.PhotoImage(file=str(path))
        except tk.TclError:
            return None
        return self._shrink(image)

    def _shrink(self, image):
        longest = max(image.width(), image.height())
        factor = max(1, math.ceil(longest / self._size))
        if factor == 1:
            return image
        return image.subsample(factor)
