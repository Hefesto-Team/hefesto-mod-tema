from __future__ import annotations

import os
import shlex
import sys
from pathlib import Path

import pytest
from apoio import Casa

import hefesto_mod as kit


@pytest.fixture
def hefesto(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    if not os.environ.get("HEFESTO_COMANDO"):
        pytest.importorskip("hefesto_dualsense4unix.mods.kit", reason=(
            "sem o Hefesto no caminho do Python nem em HEFESTO_COMANDO, as provas com ele pulam"))
        monkeypatch.setenv("HEFESTO_COMANDO", shlex.join(
            [sys.executable, "-m", "hefesto_dualsense4unix.cli.app"]))
    return kit.comando_do_hefesto()


@pytest.fixture
def casa(hefesto: list[str], tmp_path: Path) -> Casa:
    return Casa(hefesto, tmp_path)
