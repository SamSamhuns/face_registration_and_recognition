"""The service addresses have no default. A wrong default would hide a missing setting."""

import runpy

import pytest


@pytest.mark.parametrize(
    "name",
    [f"{service}_{part}" for service in ("TRITON_SERVER", "REDIS", "MYSQL", "MILVUS") for part in ("HOST", "PORT")],
)
def test_a_missing_address_stops_the_start(name, monkeypatch):
    monkeypatch.delenv(name)
    with pytest.raises(KeyError, match=name):
        runpy.run_path("app/config.py")
