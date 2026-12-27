"""Bootstrap and configure OpenBao: init, KV store, Kubernetes auth, per-plugin policies.

All `bao` commands run inside the OpenBao pod via `kubectl exec`; no local `bao` binary is needed.
"""

import json
import secrets
import time

from loguru import logger

from freeds import kube
from freeds.plugins import Plugin

NAMESPACE = "openbao"
POD = "openbao-0"
UNSEAL_SECRET = "openbao-unseal-key"
ROOT_SECRET = "openbao-root-token"
KV_MOUNT = "freeds"

POLICY_TEMPLATE = """\
path "{mount}/data/{name}/*" {{
  capabilities = ["create", "read", "update", "delete", "list"]
}}
path "{mount}/metadata/{name}/*" {{
  capabilities = ["create", "read", "update", "delete", "list"]
}}
path "{mount}/metadata/{name}" {{
  capabilities = ["read", "list"]
}}
"""


def bao(
    args: list[str], *, token: str | None = None, stdin: str | None = None, check: bool = True
) -> str:
    """Run a `bao` command in the OpenBao pod and return its stdout."""
    env = ["env", f"BAO_TOKEN={token}"] if token else []
    result = kube.kubectl(
        ["exec", "-i", "-n", NAMESPACE, POD, "--", *env, "bao", *args], stdin=stdin, check=check
    )
    return result.stdout


def ensure_unseal_key() -> None:
    """Create the static auto-unseal key Secret, mounted into the OpenBao pod, if missing."""
    kube.ensure_namespace(NAMESPACE)
    if not kube.secret_exists(NAMESPACE, UNSEAL_SECRET):
        logger.info("generating OpenBao unseal key")
        kube.create_secret(NAMESPACE, UNSEAL_SECRET, {"key": secrets.token_hex(32)})


def status() -> dict:
    """Return `bao status` as a dict (works while sealed or uninitialised)."""
    return json.loads(bao(["status", "-format=json"], check=False) or "{}")


def wait_until_responding(timeout: int = 300) -> dict:
    """Wait until the OpenBao pod runs and answers `bao status`; return the status."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        phase = kube.kubectl(
            ["get", "pod", POD, "-n", NAMESPACE, "-o", "jsonpath={.status.phase}"], check=False
        ).stdout
        if phase == "Running" and (st := status()):
            return st
        time.sleep(3)
    raise TimeoutError(f"OpenBao pod {POD} did not respond within {timeout}s")


def initialize() -> None:
    """Initialise OpenBao once and keep the root token and recovery key in a Kubernetes Secret."""
    if wait_until_responding().get("initialized"):
        return
    logger.info("initialising OpenBao")
    out = json.loads(
        bao(["operator", "init", "-format=json", "-recovery-shares=1", "-recovery-threshold=1"])
    )
    kube.create_secret(
        NAMESPACE,
        ROOT_SECRET,
        {"token": out["root_token"], "recovery-key": out["recovery_keys_b64"][0]},
    )
    deadline = time.monotonic() + 120
    while status().get("sealed", True):
        if time.monotonic() > deadline:
            raise TimeoutError("OpenBao stayed sealed after init; check the static seal config")
        time.sleep(2)


def root_token() -> str:
    """Return the OpenBao root token (lab shortcut: stored in a Kubernetes Secret)."""
    return kube.read_secret(NAMESPACE, ROOT_SECRET, "token")


def configure() -> None:
    """Enable the FreeDS KV v2 store and the Kubernetes auth method (idempotent)."""
    token = root_token()
    mounts = json.loads(bao(["secrets", "list", "-format=json"], token=token))
    if f"{KV_MOUNT}/" not in mounts:
        bao(["secrets", "enable", f"-path={KV_MOUNT}", "kv-v2"], token=token)
    auths = json.loads(bao(["auth", "list", "-format=json"], token=token))
    if "kubernetes/" not in auths:
        bao(["auth", "enable", "kubernetes"], token=token)
    bao(
        ["write", "auth/kubernetes/config", "kubernetes_host=https://kubernetes.default.svc"],
        token=token,
    )


def grant_plugin(plugin: Plugin) -> None:
    """Create the plugin's policy and Kubernetes auth role for its secrets service account."""
    if not plugin.secrets_service_account:
        return
    token = root_token()
    policy = f"freeds-{plugin.name}"
    bao(
        ["policy", "write", policy, "-"],
        token=token,
        stdin=POLICY_TEMPLATE.format(mount=KV_MOUNT, name=plugin.name),
    )
    bao(
        [
            "write",
            f"auth/kubernetes/role/{plugin.name}",
            f"bound_service_account_names={plugin.secrets_service_account}",
            f"bound_service_account_namespaces={plugin.namespace}",
            f"policies={policy}",
            "ttl=1h",
        ],
        token=token,
    )


def plugin_secrets(name: str) -> dict[str, dict[str, str]]:
    """Return all secrets stored for a plugin, keyed by path below `freeds/<name>/`."""
    token = root_token()
    listing = bao(
        ["kv", "list", "-format=json", f"-mount={KV_MOUNT}", name], token=token, check=False
    )
    result: dict[str, dict[str, str]] = {}
    for key in json.loads(listing or "[]"):
        data = json.loads(
            bao(["kv", "get", "-format=json", f"-mount={KV_MOUNT}", f"{name}/{key}"], token=token)
        )
        result[key] = data["data"]["data"]
    return result
