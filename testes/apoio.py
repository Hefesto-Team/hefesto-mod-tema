from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

PRAZO_S = 120
DO_HEFESTO = "hefesto-dualsense4unix"
PAGINA_DOS_TOKENS = "01-jogar.html"


class Casa:
    def __init__(self, comando: list[str], pasta: Path) -> None:
        self.comando = comando
        self.lar = pasta / "lar"
        self.extensoes = pasta / "extensoes"
        self.config = self.lar / ".config" / DO_HEFESTO
        (self.lar / "run").mkdir(parents=True, mode=0o700)
        self.extensoes.mkdir()

    def rodar(self, *pedido: str) -> subprocess.CompletedProcess[str]:
        lar = self.lar
        ambiente = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "COLUMNS": "400",
                    "HOME": str(lar), "XDG_CONFIG_HOME": str(lar / ".config"),
                    "XDG_STATE_HOME": str(lar / ".state"), "XDG_DATA_HOME": str(lar / ".data"),
                    "XDG_CACHE_HOME": str(lar / ".cache"), "XDG_RUNTIME_DIR": str(lar / "run")}
        return subprocess.run([*self.comando, "mod", *pedido], capture_output=True, text=True,
                              env=ambiente, stdin=subprocess.DEVNULL, timeout=PRAZO_S, check=False)

    def instalar(self, pasta: Path) -> None:
        feito = self.rodar("instalar", str(pasta))
        assert feito.returncode == 0, feito.stdout + feito.stderr

    def ligar(self, mod_id: str) -> tuple[int, str]:
        feito = self.rodar("ligar", mod_id, "--sim")
        dito = feito.stdout + feito.stderr
        if "FileNotFoundError" in dito and PAGINA_DOS_TOKENS in dito:
            pytest.skip(f"o Hefesto do caminho é um clone sem as páginas geradas "
                        f"({PAGINA_DOS_TOKENS}): a régua do tema lê dela as cores da casa")
        return feito.returncode, dito

    def copia_do_tema(self, nome: str, folha: str) -> Path:
        pasta = self.extensoes / nome
        pasta.mkdir()
        for arquivo in ("hefesto-mod.json", "LICENSE"):
            shutil.copy(RAIZ / arquivo, pasta / arquivo)
        (pasta / "tema.css").write_text(folha, encoding="utf-8")
        return pasta

    def da_extensao(self, mod_id: str) -> Path:
        return self.config / "mods" / mod_id

    def escolhas(self, mod_id: str) -> dict[str, Any]:
        lidas = json.loads((self.da_extensao(mod_id) / "opcoes.json").read_text(encoding="utf-8"))
        assert isinstance(lidas, dict)
        return lidas
