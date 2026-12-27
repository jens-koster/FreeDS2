"""The k3d cluster and kubectl/helm/helmfile calls, always pinned to the FreeDS kube context."""

import base64
import json
import subprocess
from collections.abc import Sequence
from pathlib import Path

from freeds.shell import run

CLUSTER = "freeds"
CONTEXT = f"k3d-{CLUSTER}"


def cluster_exists() -> bool:
    """Return True if the FreeDS k3d cluster exists."""
    out = run(["k3d", "cluster", "list", "-o", "json"], capture=True).stdout
    return any(c.get("name") == CLUSTER for c in json.loads(out or "[]"))


def create_cluster(config: Path) -> None:
    """Create the FreeDS k3d cluster from its config file."""
    run(["k3d", "cluster", "create", "--config", str(config)])


def delete_cluster() -> None:
    """Delete the FreeDS k3d cluster and its data."""
    run(["k3d", "cluster", "delete", CLUSTER])


def kubectl(
    args: Sequence[str], *, capture: bool = True, stdin: str | None = None, check: bool = True
) -> subprocess.CompletedProcess[str]:
    """Run kubectl against the FreeDS context."""
    return run(["kubectl", "--context", CONTEXT, *args], capture=capture, stdin=stdin, check=check)


def ensure_namespace(namespace: str) -> None:
    """Create `namespace` if it does not exist."""
    manifest = kubectl(["create", "namespace", namespace, "--dry-run=client", "-o", "yaml"]).stdout
    kubectl(["apply", "-f", "-"], stdin=manifest)


def secret_exists(namespace: str, name: str) -> bool:
    """Return True if the Secret exists."""
    return kubectl(["get", "secret", name, "-n", namespace], check=False).returncode == 0


def create_secret(namespace: str, name: str, literals: dict[str, str]) -> None:
    """Create a generic Secret from literal key/value pairs."""
    args = ["create", "secret", "generic", name, "-n", namespace]
    args += [f"--from-literal={k}={v}" for k, v in literals.items()]
    kubectl(args)


def read_secret(namespace: str, name: str, key: str) -> str:
    """Return one decoded value of a Secret."""
    raw = kubectl(
        ["get", "secret", name, "-n", namespace, "-o", f"jsonpath={{.data.{key}}}"]
    ).stdout
    return base64.b64decode(raw).decode()


def helmfile(root: Path, args: Sequence[str], selectors: Sequence[str] = ()) -> None:
    """Run helmfile from the FreeDS root with label selectors (OR-ed)."""
    sel = [a for s in selectors for a in ("-l", s)]
    run(
        [
            "helmfile",
            "--kube-context",
            CONTEXT,
            "-f",
            str(root / "helmfile.yaml.gotmpl"),
            *sel,
            *args,
        ],
        cwd=root,
    )


def helm_releases() -> list[dict]:
    """Return deployed Helm releases in all namespaces."""
    out = run(["helm", "--kube-context", CONTEXT, "list", "-A", "-o", "json"], capture=True).stdout
    return json.loads(out or "[]")


def release_plugins(root: Path) -> dict[tuple[str, str], str]:
    """Map (namespace, release) to its `plugin` label, from the helmfile."""
    out = run(
        ["helmfile", "-f", str(root / "helmfile.yaml.gotmpl"), "list", "--output", "json"],
        capture=True,
        cwd=root,
    ).stdout
    result: dict[tuple[str, str], str] = {}
    for rel in json.loads(out or "[]"):
        labels = dict(kv.split(":", 1) for kv in rel["labels"].split(",") if ":" in kv)
        if "plugin" in labels:
            result[(rel["namespace"], rel["name"])] = labels["plugin"]
    return result


def deployed_plugins(root: Path) -> set[str]:
    """Return names of plugins with a deployed release (releases outside the helmfile by name)."""
    owners = release_plugins(root)
    return {owners.get((r["namespace"], r["name"]), r["name"]) for r in helm_releases()}
