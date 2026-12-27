"""Check that the external tools FreeDS needs are installed, with install hints."""

import platform
import shutil
from dataclasses import dataclass

from freeds.shell import run


@dataclass(frozen=True)
class Tool:
    """An external command-line tool FreeDS depends on."""

    name: str
    purpose: str
    docs: str
    pacman: str
    brew: str


TOOLS: tuple[Tool, ...] = (
    Tool(
        "docker",
        "runs the cluster nodes",
        "https://docs.docker.com/engine/install/",
        "sudo pacman -S docker && sudo systemctl enable --now docker.service",
        "",
    ),
    Tool(
        "k3d",
        "creates the local k3s cluster",
        "https://k3d.io/#installation",
        "yay -S k3d-bin",
        "brew install k3d",
    ),
    Tool(
        "kubectl",
        "talks to the cluster",
        "https://kubernetes.io/docs/tasks/tools/",
        "sudo pacman -S kubectl",
        "brew install kubectl",
    ),
    Tool(
        "helm",
        "installs the charts",
        "https://helm.sh/docs/intro/install/",
        "sudo pacman -S helm",
        "brew install helm",
    ),
    Tool(
        "helmfile",
        "deploys plugins and stacks",
        "https://helmfile.readthedocs.io/en/latest/#installation",
        "sudo pacman -S helmfile",
        "brew install helmfile",
    ),
)


def install_hint(tool: Tool) -> str:
    """Return how to install `tool` on this operating system."""
    if tool.brew and platform.system() == "Darwin" and shutil.which("brew"):
        return f"{tool.brew}   (docs: {tool.docs})"
    if tool.pacman and shutil.which("pacman"):
        return f"{tool.pacman}   (docs: {tool.docs})"
    return f"see {tool.docs}"


def docker_running() -> bool:
    """Return True if the Docker daemon answers."""
    return run(["docker", "info"], capture=True, check=False).returncode == 0


def check() -> list[str]:
    """Return one problem description per missing prerequisite; empty when all is well."""
    problems = [
        f"{t.name} is not installed ({t.purpose}). Install: {install_hint(t)}"
        for t in TOOLS
        if shutil.which(t.name) is None
    ]
    if shutil.which("docker") and not docker_running():
        problems.append(
            "docker is installed but the daemon is not reachable. Start it "
            "(e.g. `sudo systemctl start docker`) and make sure your user may use it "
            "(e.g. `sudo usermod -aG docker $USER`, then log in again)."
        )
    return problems
