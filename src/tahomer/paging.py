import math


def pageCount(total, pageSize):
    return max(1, math.ceil(total / pageSize))


def clampPage(page, total, pageSize):
    return min(max(page, 0), pageCount(total, pageSize) - 1)


def slicePage(items, page, pageSize):
    start = page * pageSize
    return tuple(items[start:start + pageSize])
