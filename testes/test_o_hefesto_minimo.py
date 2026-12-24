from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
DO_MINIMO = "HEFESTO_DO_MINIMO"


def _minimo() -> str:
    bruto = json.loads((RAIZ / "hefesto-mod.json").read_text(encoding="utf-8"))
    return str(bruto.get("hefesto", ""))


def _numeros(versao: str) -> tuple[int, ...]:
    partes = [int(n) for n in versao.strip().split(".")]
    return tuple(partes + [0] * (4 - len(partes)))


def _hefesto(fonte: Path, casa: Path, *args: str) -> subprocess.CompletedProcess[str]:
    ambiente = {**os.environ, "PYTHONPATH": str(fonte), "PYTHONDONTWRITEBYTECODE": "1",
                "HOME": str(casa), "XDG_CONFIG_HOME": str(casa / ".config"),
                "XDG_STATE_HOME": str(casa / ".state"), "XDG_DATA_HOME": str(casa / ".data"),
                "XDG_CACHE_HOME": str(casa / ".cache")}
    return subprocess.run([sys.executable, "-m", "hefesto_dualsense4unix.cli.app", *args],
                          capture_output=True, text=True, env=ambiente, timeout=120, check=False)


def test_o_manifesto_diz_o_hefesto_que_pede() -> None:
    assert re.fullmatch(r"\d+(\.\d+){1,3}", _minimo()), "o manifesto não diz o Hefesto que pede"


def test_o_hefesto_da_versao_minima_aceita_o_manifesto(tmp_path: Path) -> None:
    minimo = _minimo()
    fonte = os.environ.get(DO_MINIMO, "")
    if not fonte:
        pytest.skip(f"sem {DO_MINIMO}: falta a pasta src do Hefesto {minimo}, com o pyproject.toml "
                    "da mesma versão ao lado")
    assert (Path(fonte) / "hefesto_dualsense4unix").is_dir(), f"{DO_MINIMO} não é a pasta src: {fonte}"
    versao = _hefesto(Path(fonte), tmp_path, "--version")
    dita = versao.stdout.strip().splitlines()[-1] if versao.stdout.strip() else versao.stderr
    assert versao.returncode == 0 and re.fullmatch(r"\d+(\.\d+){1,3}", dita), dita
    assert _numeros(dita) == _numeros(minimo), (
        f"a fonte em {DO_MINIMO} é do Hefesto {dita} e o manifesto pede o {minimo}")
    feito = _hefesto(Path(fonte), tmp_path, "mod", "validar", str(RAIZ))
    assert feito.returncode == 0 and " confere." in feito.stdout, feito.stdout + feito.stderr
