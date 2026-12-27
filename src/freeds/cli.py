"""The `freeds` command line: cluster bootstrap and plugin/stack operations."""

import subprocess
import sys
from typing import Annotated

import typer
from loguru import logger

from freeds import kube, openbao, prereqs
from freeds.plugins import Plugin, load_plugins, project_root, resolve, stacks

app = typer.Typer(help="FreeDS: a pluggable local data stack on Kubernetes.", no_args_is_help=True)

Names = Annotated[list[str], typer.Argument(help="Plugin or stack names.")]


def _require_prereqs() -> None:
    """Exit with install instructions if a prerequisite is missing."""
    problems = prereqs.check()
    if problems:
        for p in problems:
            typer.secho(f"✗ {p}", fg="red", err=True)
        raise typer.Exit(1)


def _require_cluster() -> None:
    """Exit if the FreeDS cluster has not been created."""
    if not kube.cluster_exists():
        typer.secho("FreeDS cluster not found; run `freeds init` first.", fg="red", err=True)
        raise typer.Exit(1)


def _selectors(plugins: list[Plugin]) -> list[str]:
    """Return helmfile label selectors for the given plugins."""
    return [f"plugin={p.name}" for p in plugins]


@app.callback()
def _setup(verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False) -> None:
    """Configure logging."""
    logger.remove()
    logger.add(sys.stderr, level="DEBUG" if verbose else "INFO", format="{message}")


@app.command()
def check() -> None:
    """Check that docker, k3d, kubectl, helm and helmfile are installed."""
    _require_prereqs()
    typer.secho("All prerequisites found.", fg="green")


@app.command()
def init() -> None:
    """Create the cluster and deploy FreeDS infrastructure (OpenBao, External Secrets, Headlamp)."""
    _require_prereqs()
    root = project_root()
    plugins = load_plugins(root)
    infra = [p for p in plugins.values() if p.infra]

    if kube.cluster_exists():
        logger.info("cluster {} exists", kube.CLUSTER)
    else:
        logger.info("creating cluster {}", kube.CLUSTER)
        kube.create_cluster(root / "cluster" / "k3d.yaml")
    kube.kubectl(["apply", "-f", str(root / "cluster" / "traefik-config.yaml")])

    # OpenBao first: it must be initialised before anything can use secrets
    openbao.ensure_unseal_key()
    kube.helmfile(root, ["sync"], ["plugin=openbao"])
    openbao.initialize()
    openbao.configure()

    for p in infra:
        openbao.grant_plugin(p)
    kube.helmfile(root, ["sync"], _selectors(infra))
    typer.secho("FreeDS infrastructure is up.", fg="green")
    ui()


@app.command()
def up(names: Names) -> None:
    """Deploy plugins or stacks, including the plugins they need."""
    _require_cluster()
    root = project_root()
    selected = [p for p in resolve(names, load_plugins(root)) if not p.infra]
    for p in selected:
        openbao.grant_plugin(p)
    kube.helmfile(root, ["sync"], _selectors(selected))
    for p in selected:
        for r in p.ready:
            logger.info("waiting for {} {}", r.resource, r.condition)
            kube.kubectl(
                ["wait", "-n", p.namespace, r.resource, f"--for={r.condition}", "--timeout=600s"]
            )
    typer.secho(f"Deployed: {', '.join(p.name for p in selected)}", fg="green")


@app.command()
def down(names: Names) -> None:
    """Remove plugins or stacks (not the plugins they need). Data in OpenBao is kept."""
    _require_cluster()
    root = project_root()
    selected = [p for p in resolve(names, load_plugins(root), with_needs=False) if not p.infra]
    if not selected:
        typer.secho(
            "Nothing to remove (infrastructure is removed with `freeds destroy`).", fg="yellow"
        )
        return
    kube.helmfile(root, ["destroy"], _selectors(selected))


@app.command("list")
def list_() -> None:
    """List plugins and stacks."""
    plugins = load_plugins()
    for p in plugins.values():
        kind = "infra " if p.infra else "plugin"
        typer.echo(f"{kind}  {p.name:<18} {p.description}")
    for name, members in stacks(plugins).items():
        typer.echo(f"stack   {name:<18} {', '.join(members)}")


@app.command()
def status() -> None:
    """Show the deployed Helm releases and OpenBao state."""
    _require_cluster()
    for r in kube.helm_releases():
        typer.echo(f"{r['namespace']:<18} {r['name']:<28} {r['status']:<10} {r['chart']}")
    st = openbao.status()
    typer.echo(f"OpenBao: initialized={st.get('initialized')} sealed={st.get('sealed')}")


@app.command()
def ui() -> None:
    """List the web UIs of deployed components."""
    root = project_root()
    deployed = kube.deployed_plugins(root) if kube.cluster_exists() else set()
    for p in load_plugins(root).values():
        for u in p.uis:
            mark = "●" if p.name in deployed else "○"
            typer.echo(f"{mark} {u.name:<18} {u.url}")


@app.command()
def creds(name: Annotated[str, typer.Argument(help="Plugin name.")]) -> None:
    """Print a plugin's credentials from OpenBao."""
    _require_cluster()
    found = openbao.plugin_secrets(name)
    if not found:
        typer.secho(f"No secrets in OpenBao for {name}.", fg="yellow")
    for path, data in found.items():
        typer.echo(f"{openbao.KV_MOUNT}/{name}/{path}")
        for k, v in data.items():
            typer.echo(f"  {k}: {v}")
    if name == "openbao":
        typer.echo(f"root token: {openbao.root_token()}")


@app.command()
def token() -> None:
    """Print a Headlamp login token (valid 24h)."""
    _require_cluster()
    out = kube.kubectl(
        ["create", "token", "headlamp-admin", "-n", "headlamp", "--duration", "24h"]
    ).stdout
    typer.echo(out.strip())


@app.command()
def destroy(yes: Annotated[bool, typer.Option("--yes", "-y", help="Do not ask.")] = False) -> None:
    """Delete the FreeDS cluster and all its data."""
    if not yes:
        typer.confirm(f"Delete cluster {kube.CLUSTER} and all its data?", abort=True)
    kube.delete_cluster()


def main() -> None:
    """Entry point: run the CLI and report failed external commands without a traceback."""
    try:
        app()
    except subprocess.CalledProcessError as e:
        logger.error("command failed ({}): {}", e.returncode, " ".join(e.cmd))
        if e.stderr:
            logger.error(e.stderr.strip())
        sys.exit(1)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(2)
