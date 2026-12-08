DELETE_FAILED_TEMPLATE = "Cannot delete {name}: {error}"
DELETED_TEMPLATE = "Deleted {name}"


def deletePath(path):
    try:
        path.unlink()
    except OSError as error:
        return False, DELETE_FAILED_TEMPLATE.format(name=path.name, error=error)
    return True, DELETED_TEMPLATE.format(name=path.name)
