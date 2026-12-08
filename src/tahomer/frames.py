import re
from dataclasses import dataclass

FRAME_PATTERN = re.compile(r"^(?P<level>.*?)\s*[._-]?\s*(?P<number>\d+)$")
LABEL_SEPARATOR = " "


@dataclass(frozen=True)
class FrameId:
    level: str
    number: int | None = None

    @property
    def key(self) -> tuple[str, int | None]:
        return (self.level.lower(), self.number)

    @property
    def label(self) -> str:
        if self.number is None:
            return self.level
        return self.level + LABEL_SEPARATOR + str(self.number)


def parseFrameName(text: str) -> FrameId:
    text = text.strip()
    match = FRAME_PATTERN.match(text)
    if match is None:
        return FrameId(text)
    return FrameId(match.group("level"), int(match.group("number")))
