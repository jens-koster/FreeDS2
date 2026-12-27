"""Plugin metadata (`plugins/<name>/plugin.yaml`) and resolution of plugin and stack names."""

import os
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT_MARKER = "helmfile.yaml.gotmpl"


def project_root() -> Path:
    """Return the FreeDS root folder: `$FREEDS_ROOT`, or the nearest parent holding the helmfile."""
    if env := os.environ.get("FREEDS_ROOT"):
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / ROOT_MARKER).is_file():
            return parent
    raise FileNotFoundError(
        f"FreeDS root not found; set FREEDS_ROOT to the folder with {ROOT_MARKER}"
    )


@dataclass(frozen=True)
class Ui:
    """A web UI exposed by a plugin."""

    name: str
    url: str


@dataclass(frozen=True)
class Ready:
    """A `kubectl wait` check that must pass before a plugin counts as up."""

    resource: str
    condition: str


@dataclass(frozen=True)
class Plugin:
    """A FreeDS component: infrastructure (always deployed) or an optional plugin."""

    name: str
    description: str
    namespace: str
    infra: bool = False
    needs: tuple[str, ...] = ()
    stacks: tuple[str, ...] = ()
    uis: tuple[Ui, ...] = ()
    secrets_service_account: str | None = None
    ready: tuple[Ready, ...] = ()


def load_plugins(root: Path | None = None) -> dict[str, Plugin]:
    """Load all plugin.yaml files under `<root>/plugins`, keyed by plugin name."""
    root = root or project_root()
    plugins: dict[str, Plugin] = {}
    for meta in sorted((root / "plugins").glob("*/plugin.yaml")):
        data = yaml.safe_load(meta.read_text())
        plugin = Plugin(
            name=data["name"],
            description=data.get("description", ""),
            namespace=data["namespace"],
            infra=data.get("infra", False),
            needs=tuple(data.get("needs", [])),
            stacks=tuple(data.get("stacks", [])),
            uis=tuple(Ui(u["name"], u["url"]) for u in data.get("uis", [])),
            secrets_service_account=(data.get("secrets") or {}).get("serviceAccount"),
            ready=tuple(Ready(r["resource"], r["for"]) for r in data.get("ready", [])),
        )
        plugins[plugin.name] = plugin
    if clashes := set(stacks(plugins)) & set(plugins):
        raise ValueError(f"stack names must differ from plugin names: {', '.join(sorted(clashes))}")
    return plugins


def stacks(plugins: dict[str, Plugin]) -> dict[str, list[str]]:
    """Return stack name -> member plugin names."""
    result: dict[str, list[str]] = {}
    for p in plugins.values():
        for s in p.stacks:
            result.setdefault(s, []).append(p.name)
    return result


def resolve(
    names: list[str], plugins: dict[str, Plugin], *, with_needs: bool = True
) -> list[Plugin]:
    """Expand stack and plugin names into plugins in dependency order, optionally adding needs."""
    stack_map = stacks(plugins)
    ordered: list[Plugin] = []

    def visit(name: str, chain: tuple[str, ...]) -> None:
        """Add `name` after its dependencies (depth first)."""
        if name in chain:
            raise ValueError(f"dependency cycle: {' -> '.join((*chain, name))}")
        if any(p.name == name for p in ordered):
            return
        if name not in plugins:
            raise ValueError(f"unknown plugin: {name}")
        if with_needs:
            for dep in plugins[name].needs:
                visit(dep, (*chain, name))
        ordered.append(plugins[name])

    for name in names:
        if name in stack_map:
            for member in stack_map[name]:
                visit(member, ())
        elif name in plugins:
            visit(name, ())
        else:
            known = sorted(set(plugins) | set(stack_map))
            raise ValueError(f"unknown plugin or stack: {name} (known: {', '.join(known)})")
    return ordered
