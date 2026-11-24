"""Locations of datasets and caches.

Defaults live inside the repository folder, but both can be redirected with
environment variables. IMPORTANT: this repository sits in a OneDrive folder, so
large datasets/caches should preferably be placed OUTSIDE OneDrive (otherwise
OneDrive tries to sync tens of GB):

    CTXEMO_EMOTIC_ROOT   folder holding the EMOTIC images (and Annotations.mat)
    CTXEMO_MELD_ROOT     folder holding MELD
    CTXEMO_CACHE_ROOT    folder for annotations tables, detections, features
"""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _env_path(var: str, default: Path) -> Path:
    value = os.environ.get(var)
    return Path(value).expanduser() if value else default


def emotic_root() -> Path:
    return _env_path("CTXEMO_EMOTIC_ROOT", REPO_ROOT / "emotic")


def meld_root() -> Path:
    return _env_path("CTXEMO_MELD_ROOT", REPO_ROOT / "meld")


def cache_root() -> Path:
    return _env_path("CTXEMO_CACHE_ROOT", REPO_ROOT / "cache")
