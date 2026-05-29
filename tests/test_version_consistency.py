"""brain/config/canonical.yaml versions match what's actually installed."""
import importlib.metadata
import os
import pathlib

import pytest
import yaml

CANONICAL_PATH = pathlib.Path(
    os.environ.get(
        "CANONICAL_YAML",
        str(
            pathlib.Path(__file__).resolve().parents[4]
            / "brain"
            / "config"
            / "canonical.yaml"
        ),
    )
)


def test_canonical_matches_installed():
    if not CANONICAL_PATH.exists():
        pytest.skip(
            f"canonical.yaml not found at {CANONICAL_PATH}"
            " — set CANONICAL_YAML env var"
        )
    with open(CANONICAL_PATH) as f:
        canonical = yaml.safe_load(f)
    for pkg, pin in canonical["shared_deps"].items():
        if not pkg.startswith("aethon-"):
            continue
        expected = pin.lstrip("==")
        try:
            installed = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            continue  # package not in chassis deps (yet)
        assert installed == expected, (
            f"{pkg}: canonical={expected}, installed={installed}"
        )
