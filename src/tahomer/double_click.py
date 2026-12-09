from enum import Enum


class DoubleClickAction(Enum):
    KRITA = "krita"
    INKSCAPE = "inkscape"
    COPY_NAME = "copyName"


DEFAULT_DOUBLE_CLICK = DoubleClickAction.KRITA
LEGACY_VALUES = {"svg": DoubleClickAction.INKSCAPE, "editor": DoubleClickAction.KRITA}
DOUBLE_CLICK_LABELS = {
    DoubleClickAction.KRITA: "Edit in Krita",
    DoubleClickAction.INKSCAPE: "Edit in Inkscape",
    DoubleClickAction.COPY_NAME: "Copy name",
}


def parseDoubleClickAction(value: str) -> DoubleClickAction:
    if value in LEGACY_VALUES:
        return LEGACY_VALUES[value]
    try:
        return DoubleClickAction(value)
    except ValueError:
        return DEFAULT_DOUBLE_CLICK
