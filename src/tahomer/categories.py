ROOT_CATEGORY_NAME = "(project root)"
CURRENT_FOLDER = "."


def categorize(relativePath):
    folder = relativePath.parent.as_posix()
    if folder == CURRENT_FOLDER:
        return ROOT_CATEGORY_NAME
    return folder
