from collections.abc import Callable
from pathlib import Path

Result = tuple[bool, str]
Say = Callable[[str], None]
OpenPath = Callable[[Path], Result]
RenderSvg = Callable[[Path, Path], Result]
