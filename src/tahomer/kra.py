import zipfile
from pathlib import Path

from tahomer.aliases import Result
from tahomer.sidecar import sidecarPath

KRA_SUFFIX = ".kra"
MERGED_IMAGE_NAME = "mergedimage.png"
NO_IMAGE_TEMPLATE = "{name} has no {image}. Save it in Krita first."
READ_FAILED_TEMPLATE = "Cannot read {name}: {error}"
WRITE_FAILED_TEMPLATE = "Cannot write {name}: {error}"
COMPILED_TEMPLATE = "Compiled {kra} to {png}"


def kraPathFor(pngPath: str | Path) -> Path:
    return sidecarPath(pngPath, KRA_SUFFIX)


def _readMergedImage(kraPath: Path) -> tuple[bytes | None, str]:
    try:
        with zipfile.ZipFile(kraPath) as archive:
            return archive.read(MERGED_IMAGE_NAME), ""
    except KeyError:
        return None, NO_IMAGE_TEMPLATE.format(name=kraPath.name, image=MERGED_IMAGE_NAME)
    except (OSError, zipfile.BadZipFile) as error:
        return None, READ_FAILED_TEMPLATE.format(name=kraPath.name, error=error)


def extractMergedImage(kraPath: Path, pngPath: Path) -> Result:
    data, problem = _readMergedImage(kraPath)
    if data is None:
        return False, problem
    try:
        pngPath.write_bytes(data)
    except OSError as error:
        return False, WRITE_FAILED_TEMPLATE.format(name=pngPath.name, error=error)
    return True, COMPILED_TEMPLATE.format(kra=kraPath.name, png=pngPath.name)