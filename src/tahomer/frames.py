import re
from dataclasses import dataclass

FRAME_PATTERN = re.compile(r"^(?P<level>.*?)[._-]?(?P<number>\d+)$")
NUMBER_SEPARATOR = "."


@dataclass(frozen=True)
class FrameId:
    level: str
    number: int | None = None

    @property
    def key(self):
        return (self.level.lower(), self.number)

    @property
    def label(self):
        if self.number is None:
            return self.level
        return self.level + self._separator() + str(self.number)

    def _separator(self):
        if self.level.endswith(tuple("0123456789")):
            return NUMBER_SEPARATOR
        return ""


def parseFrameName(text):
    text = text.strip()
    match = FRAME_PATTERN.match(text)
    if match is None:
        return FrameId(text)
    return FrameId(match.group("level"), int(match.group("number")))
