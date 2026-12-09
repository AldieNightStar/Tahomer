from enum import Enum


class DoubleClickAction(Enum):
    EDITOR = "editor"
    INKSCAPE = "inkscape"
    COPY_NAME = "copyName"


DEFAULT_DOUBLE_CLICK = DoubleClickAction.EDITOR
LEGACY_VALUES = {"svg": DoubleClickAction.INKSCAPE}
DOUBLE_CLICK_LABELS = {
    DoubleClickAction.EDITOR: "Open in editor",
    DoubleClickAction.INKSCAPE: "Open in Inkscape",
    DoubleClickAction.COPY_NAME: "Copy name",
}


def parseDoubleClickAction(value: str) -> DoubleClickAction:
    if value in LEGACY_VALUES:
        return LEGACY_VALUES[value]
    try:
        return DoubleClickAction(value)
    except ValueError:
        return DEFAULT_DOUBLE_CLICK
