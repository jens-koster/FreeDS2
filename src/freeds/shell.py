"""Run external commands (k3d, helm, helmfile, kubectl) as subprocesses."""

import subprocess
from collections.abc import Sequence
from pathlib import Path

from loguru import logger


def run(
    cmd: Sequence[str],
    *,
    capture: bool = False,
    stdin: str | None = None,
    check: bool = True,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a command, optionally capturing output; raise on failure when `check` is set."""
    logger.debug("run: {}", " ".join(cmd))
    return subprocess.run(
        list(cmd),
        input=stdin,
        capture_output=capture,
        text=True,
        check=check,
        cwd=cwd,
    )
