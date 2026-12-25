from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pytest
from apoio import RAIZ

import hefesto_mod as kit

DA_PASTA = RAIZ / "hefesto_mod.py"


def _o_kit_do_hefesto() -> Any:
    return pytest.importorskip(
        "hefesto_dualsense4unix.mods.kit.hefesto_mod",
        reason="sem o Hefesto no caminho do Python, a cópia do kit não se compara com a dele")


def _md5(arquivo: Path) -> str:
    return hashlib.md5(arquivo.read_bytes(), usedforsecurity=False).hexdigest()


def test_o_kit_da_pasta_nao_fica_atras_do_kit_do_hefesto() -> None:
    do_hefesto = int(_o_kit_do_hefesto().VERSAO_DO_KIT)
    assert Path(kit.__file__).resolve() == DA_PASTA
    assert kit.VERSAO_DO_KIT >= do_hefesto, (
        f"o hefesto_mod.py da pasta é o kit {kit.VERSAO_DO_KIT} e o Hefesto do caminho traz o "
        f"{do_hefesto}: copie o arquivo de novo")


def test_o_kit_do_mesmo_numero_e_a_copia_sem_mudar() -> None:
    do_hefesto = _o_kit_do_hefesto()
    if int(do_hefesto.VERSAO_DO_KIT) != kit.VERSAO_DO_KIT:
        pytest.skip(f"o Hefesto do caminho traz o kit {do_hefesto.VERSAO_DO_KIT} e a pasta o "
                    f"{kit.VERSAO_DO_KIT}: só a cópia do mesmo número se compara byte a byte")
    assert _md5(DA_PASTA) == _md5(Path(do_hefesto.__file__)), (
        f"o hefesto_mod.py da pasta e o do Hefesto do caminho são o kit {kit.VERSAO_DO_KIT} "
        "com conteúdo diferente: o kit se copia sem mudar, copie o arquivo de novo")
