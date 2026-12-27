"""Tests for the prerequisite check and install hints."""

import pytest

from freeds import prereqs


def test_all_present(monkeypatch: pytest.MonkeyPatch) -> None:
    """No problems when every tool exists and docker answers."""
    monkeypatch.setattr(prereqs.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(prereqs, "docker_running", lambda: True)
    assert prereqs.check() == []


def test_missing_tool_gets_pacman_hint(monkeypatch: pytest.MonkeyPatch) -> None:
    """A missing tool is reported with the pacman/yay command on Arch."""
    monkeypatch.setattr(prereqs.platform, "system", lambda: "Linux")
    monkeypatch.setattr(
        prereqs.shutil, "which", lambda name: None if name == "k3d" else f"/usr/bin/{name}"
    )
    monkeypatch.setattr(prereqs, "docker_running", lambda: True)
    problems = prereqs.check()
    assert len(problems) == 1
    assert "k3d is not installed" in problems[0]
    assert "yay -S k3d-bin" in problems[0]


def test_brew_hint_on_macos(monkeypatch: pytest.MonkeyPatch) -> None:
    """On macOS with Homebrew the brew command is suggested."""
    monkeypatch.setattr(prereqs.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(prereqs.shutil, "which", lambda name: "/opt/homebrew/bin/brew")
    tool = next(t for t in prereqs.TOOLS if t.name == "helmfile")
    assert prereqs.install_hint(tool).startswith("brew install helmfile")


def test_docs_hint_without_package_manager(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without a known package manager the docs URL is given."""
    monkeypatch.setattr(prereqs.platform, "system", lambda: "Linux")
    monkeypatch.setattr(prereqs.shutil, "which", lambda name: None)
    tool = next(t for t in prereqs.TOOLS if t.name == "helm")
    assert prereqs.install_hint(tool) == "see https://helm.sh/docs/intro/install/"


def test_docker_daemon_down(monkeypatch: pytest.MonkeyPatch) -> None:
    """An installed but unreachable docker daemon is reported."""
    monkeypatch.setattr(prereqs.shutil, "which", lambda name: f"/usr/bin/{name}")
    monkeypatch.setattr(prereqs, "docker_running", lambda: False)
    problems = prereqs.check()
    assert len(problems) == 1
    assert "daemon is not reachable" in problems[0]
