import math
from collections.abc import Sequence
from typing import TypeVar

Item = TypeVar("Item")


def pageCount(total: int, pageSize: int) -> int:
    return max(1, math.ceil(total / pageSize))


def clampPage(page: int, total: int, pageSize: int) -> int:
    return min(max(page, 0), pageCount(total, pageSize) - 1)


def slicePage(items: Sequence[Item], page: int, pageSize: int) -> tuple[Item, ...]:
    start = page * pageSize
    return tuple(items[start:start + pageSize])
