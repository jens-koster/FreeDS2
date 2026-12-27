"""Tests for plugin metadata loading and name resolution."""

from pathlib import Path

import pytest

from freeds.plugins import load_plugins, resolve, stacks


def _write(root: Path, name: str, body: str) -> None:
    """Write a plugin.yaml for plugin `name` under `root`."""
    folder = root / "plugins" / name
    folder.mkdir(parents=True)
    (folder / "plugin.yaml").write_text(body)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Create a plugin tree: infra openbao, postgres, pgadmin (needs postgres)."""
    _write(tmp_path, "openbao", "name: openbao\nnamespace: openbao\ninfra: true\n")
    _write(
        tmp_path,
        "postgres",
        "name: postgres\nnamespace: postgres\nstacks: [database]\n"
        "secrets: {serviceAccount: postgres-secrets}\n",
    )
    _write(
        tmp_path,
        "pgadmin",
        "name: pgadmin\nnamespace: postgres\nneeds: [postgres]\nstacks: [database]\n"
        "uis: [{name: pgAdmin, url: 'http://pgadmin.localhost'}]\n",
    )
    return tmp_path


def test_load_plugins(root: Path) -> None:
    """Metadata fields are read from plugin.yaml."""
    plugins = load_plugins(root)
    assert set(plugins) == {"openbao", "postgres", "pgadmin"}
    assert plugins["openbao"].infra
    assert plugins["postgres"].secrets_service_account == "postgres-secrets"
    assert plugins["pgadmin"].uis[0].url == "http://pgadmin.localhost"


def test_stacks(root: Path) -> None:
    """Stack membership is collected from plugins."""
    assert sorted(stacks(load_plugins(root))["database"]) == ["pgadmin", "postgres"]


def test_resolve_adds_needs_first(root: Path) -> None:
    """A plugin's dependencies come before it."""
    assert [p.name for p in resolve(["pgadmin"], load_plugins(root))] == ["postgres", "pgadmin"]


def test_resolve_without_needs(root: Path) -> None:
    """Dependencies are skipped when not requested."""
    names = [p.name for p in resolve(["pgadmin"], load_plugins(root), with_needs=False)]
    assert names == ["pgadmin"]


def test_resolve_stack(root: Path) -> None:
    """A stack expands to its members, dependencies first."""
    assert [p.name for p in resolve(["database"], load_plugins(root))] == ["postgres", "pgadmin"]


def test_stack_name_clash(tmp_path: Path) -> None:
    """A stack may not share a plugin's name."""
    _write(tmp_path, "a", "name: a\nnamespace: a\nstacks: [a]\n")
    with pytest.raises(ValueError, match="stack names must differ"):
        load_plugins(tmp_path)


def test_ready_checks(root: Path) -> None:
    """Readiness checks are read from plugin.yaml."""
    _write(
        root,
        "x",
        "name: x\nnamespace: x\nready: [{resource: deploy/x, for: condition=Available}]\n",
    )
    assert load_plugins(root)["x"].ready[0].condition == "condition=Available"


def test_resolve_unknown(root: Path) -> None:
    """Unknown names raise ValueError listing known names."""
    with pytest.raises(ValueError, match="unknown plugin or stack: nope"):
        resolve(["nope"], load_plugins(root))


def test_resolve_cycle(tmp_path: Path) -> None:
    """Dependency cycles are reported."""
    _write(tmp_path, "a", "name: a\nnamespace: a\nneeds: [b]\n")
    _write(tmp_path, "b", "name: b\nnamespace: b\nneeds: [a]\n")
    with pytest.raises(ValueError, match="cycle"):
        resolve(["a"], load_plugins(tmp_path))
