from pathlib import PurePath

ROOT_CATEGORY_NAME = "(project root)"
CURRENT_FOLDER = "."


def categorize(relativePath: PurePath) -> str:
    folder = relativePath.parent.as_posix()
    if folder == CURRENT_FOLDER:
        return ROOT_CATEGORY_NAME
    return folder
