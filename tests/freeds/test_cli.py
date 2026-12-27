"""Tests for the CLI command orchestration, with cluster calls mocked."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from freeds import cli
from freeds.plugins import Plugin, Ready

runner = CliRunner()

PLUGINS = {
    "openbao": Plugin("openbao", "vault", "openbao", infra=True),
    "external-secrets": Plugin("external-secrets", "eso", "external-secrets", infra=True),
    "postgres": Plugin(
        "postgres",
        "db",
        "postgres",
        stacks=("database",),
        secrets_service_account="pg",
        ready=(Ready("cluster/postgres", "condition=Ready"),),
    ),
    "pgadmin": Plugin(
        "pgadmin",
        "ui",
        "postgres",
        needs=("postgres",),
        stacks=("database",),
        secrets_service_account="pga",
    ),
}


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    """Record cluster-side calls instead of running them."""
    log: list[tuple] = []
    monkeypatch.setattr(cli, "project_root", lambda: Path("/freeds"))
    monkeypatch.setattr(cli, "load_plugins", lambda root=None: PLUGINS)
    monkeypatch.setattr(cli.prereqs, "check", lambda: [])
    monkeypatch.setattr(cli.kube, "cluster_exists", lambda: False)
    monkeypatch.setattr(cli.kube, "create_cluster", lambda cfg: log.append(("create", cfg)))
    monkeypatch.setattr(cli.kube, "helm_releases", lambda: [])
    monkeypatch.setattr(cli.kube, "kubectl", lambda args, **kw: log.append(("kubectl", *args)))
    monkeypatch.setattr(
        cli.kube, "helmfile", lambda root, args, sel=(): log.append(("helmfile", *args, *sel))
    )
    for name in ("ensure_unseal_key", "initialize", "configure"):
        monkeypatch.setattr(cli.openbao, name, lambda n=name: log.append((n,)))
    monkeypatch.setattr(cli.openbao, "grant_plugin", lambda p: log.append(("grant", p.name)))
    return log


def test_init_order(calls: list[tuple]) -> None:
    """Init creates the cluster, bootstraps OpenBao, then syncs all infrastructure."""
    result = runner.invoke(cli.app, ["init"])
    assert result.exit_code == 0, result.output
    assert calls == [
        ("create", Path("/freeds/cluster/k3d.yaml")),
        ("kubectl", "apply", "-f", "/freeds/cluster/traefik-config.yaml"),
        ("ensure_unseal_key",),
        ("helmfile", "sync", "plugin=openbao"),
        ("initialize",),
        ("configure",),
        ("grant", "openbao"),
        ("grant", "external-secrets"),
        ("helmfile", "sync", "plugin=openbao", "plugin=external-secrets"),
    ]


def test_init_reports_missing_prereqs(calls: list[tuple], monkeypatch: pytest.MonkeyPatch) -> None:
    """Init stops with the install hints when a tool is missing."""
    monkeypatch.setattr(cli.prereqs, "check", lambda: ["k3d is not installed. Install: x"])
    result = runner.invoke(cli.app, ["init"])
    assert result.exit_code == 1
    assert "k3d is not installed" in result.output
    assert calls == []


def test_up_stack_grants_and_syncs(calls: list[tuple], monkeypatch: pytest.MonkeyPatch) -> None:
    """Up grants OpenBao access and syncs the plugin and its needs."""
    monkeypatch.setattr(cli.kube, "cluster_exists", lambda: True)
    result = runner.invoke(cli.app, ["up", "pgadmin"])
    assert result.exit_code == 0, result.output
    assert calls == [
        ("grant", "postgres"),
        ("grant", "pgadmin"),
        ("helmfile", "sync", "plugin=postgres", "plugin=pgadmin"),
        (
            "kubectl",
            "wait",
            "-n",
            "postgres",
            "cluster/postgres",
            "--for=condition=Ready",
            "--timeout=600s",
        ),
    ]


def test_up_needs_cluster(calls: list[tuple]) -> None:
    """Up refuses to run without a cluster."""
    result = runner.invoke(cli.app, ["up", "postgres"])
    assert result.exit_code == 1
    assert "freeds init" in result.output


def test_down_skips_needs_and_infra(calls: list[tuple], monkeypatch: pytest.MonkeyPatch) -> None:
    """Down removes only the named plugins, never infrastructure."""
    monkeypatch.setattr(cli.kube, "cluster_exists", lambda: True)
    result = runner.invoke(cli.app, ["down", "pgadmin", "openbao"])
    assert result.exit_code == 0, result.output
    assert calls == [("helmfile", "destroy", "plugin=pgadmin")]
