import subprocess
from collections.abc import Callable
from typing import Any

from tahomer.aliases import Result

DECODE_ERRORS = "replace"
TIMEOUT_SECONDS = 180
START_FAILED_TEMPLATE = "Cannot start {program}: {error}"
FAILED_TEMPLATE = "{program} failed: {message}"
TIMEOUT_TEMPLATE = "{program} did not finish in {seconds} seconds"
Runner = Callable[..., Any]


def runProgram(program: str, arguments: list[str], runner: Runner = subprocess.run) -> Result:
    try:
        result = runner(
            arguments,
            capture_output=True,
            text=True,
            errors=DECODE_ERRORS,
            timeout=TIMEOUT_SECONDS,
        )
    except OSError as error:
        return False, START_FAILED_TEMPLATE.format(program=program, error=error)
    except subprocess.TimeoutExpired:
        return False, TIMEOUT_TEMPLATE.format(program=program, seconds=TIMEOUT_SECONDS)
    if result.returncode != 0:
        return False, FAILED_TEMPLATE.format(program=program, message=result.stderr.strip())
    return True, ""