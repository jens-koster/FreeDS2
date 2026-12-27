"""End-to-end test against a real k3d cluster: `uv run pytest -m integration`.

Creates the cluster if missing (init is idempotent) and leaves it running.
"""

import subprocess

import httpx
import psycopg
import pytest

from freeds import openbao

pytestmark = pytest.mark.integration


def freeds(*args: str) -> None:
    """Run the freeds CLI and fail the test on a non-zero exit."""
    subprocess.run(["freeds", *args], check=True)


@pytest.fixture(scope="module")
def stack() -> None:
    """Bring up infrastructure plus the database stack."""
    freeds("init")
    freeds("up", "database")


def test_openbao_unsealed(stack: None) -> None:
    """OpenBao is initialised and auto-unsealed."""
    status = openbao.status()
    assert status["initialized"] and not status["sealed"]


def test_postgres_on_localhost(stack: None) -> None:
    """Postgres accepts the OpenBao-stored superuser password on localhost:5432."""
    password = openbao.plugin_secrets("postgres")["admin"]["password"]
    with psycopg.connect(
        host="localhost", port=5432, user="postgres", password=password, dbname="freeds"
    ) as conn:
        assert conn.execute("select 1").fetchone() == (1,)


@pytest.mark.parametrize(
    "url",
    [
        "http://openbao.localhost/ui/",
        "http://headlamp.localhost/",
        "http://pgadmin.localhost/login",
        "http://traefik.localhost/dashboard/",
    ],
)
def test_web_uis(stack: None, url: str) -> None:
    """Web UIs answer through Traefik."""
    assert httpx.get(url, follow_redirects=True, timeout=30).status_code == 200
