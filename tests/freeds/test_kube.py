"""Tests for kube helpers that parse helm and helmfile output."""

import json
import subprocess
from pathlib import Path

import pytest

from freeds import kube

HELMFILE_LIST = [
    {"name": "cnpg", "namespace": "postgres", "labels": "name:cnpg,plugin:postgres"},
    {"name": "pgadmin", "namespace": "postgres", "labels": "plugin:pgadmin,name:pgadmin"},
]
HELM_LIST = [{"name": "cnpg", "namespace": "postgres"}, {"name": "traefik", "namespace": "x"}]


def _fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
    """Return canned helmfile/helm JSON output."""
    data = HELMFILE_LIST if cmd[0] == "helmfile" else HELM_LIST
    return subprocess.CompletedProcess(cmd, 0, json.dumps(data), "")


def test_deployed_plugins_by_release(monkeypatch: pytest.MonkeyPatch) -> None:
    """Releases map to plugins by label, others by release name; pgadmin is not deployed."""
    monkeypatch.setattr(kube, "run", _fake_run)
    assert kube.deployed_plugins(Path("/freeds")) == {"postgres", "traefik"}


def test_kubectl_pins_context(monkeypatch: pytest.MonkeyPatch) -> None:
    """Calls to kubectl always target the FreeDS context."""
    seen: list[list[str]] = []
    monkeypatch.setattr(
        kube, "run", lambda cmd, **kw: seen.append(cmd) or subprocess.CompletedProcess(cmd, 0)
    )
    kube.kubectl(["get", "pods"])
    assert seen == [["kubectl", "--context", "k3d-freeds", "get", "pods"]]
