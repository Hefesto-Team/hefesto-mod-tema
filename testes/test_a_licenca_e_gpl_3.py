"""A extensão é GPL-3.0-or-later, e o ``LICENSE``, o manifesto e o ``README.md`` dizem o mesmo.

D-2611-AS-EXTENSOES-DA-CASA-SAO-GPL-3: o ``LICENSE`` é o texto da GPL-3, o ``licenca`` do
``hefesto-mod.json`` e a seção «Licença» do ``README.md`` trazem o identificador SPDX.
"""
from __future__ import annotations

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SPDX = "GPL-3.0-or-later"


def test_o_license_e_o_texto_da_gpl_3() -> None:
    """D-2611-AS-EXTENSOES-DA-CASA-SAO-GPL-3: o ``LICENSE`` é a GPL-3 e já não é a MIT."""
    texto = (RAIZ / "LICENSE").read_text(encoding="utf-8")
    assert "GNU GENERAL PUBLIC LICENSE" in texto and "Version 3, 29 June 2007" in texto
    assert "MIT License" not in texto


def test_o_manifesto_e_o_readme_dizem_a_mesma_licenca() -> None:
    """D-2611-AS-EXTENSOES-DA-CASA-SAO-GPL-3: o manifesto e a seção «Licença» trazem o SPDX da GPL-3."""
    manifesto = json.loads((RAIZ / "hefesto-mod.json").read_text(encoding="utf-8"))
    assert manifesto["licenca"] == SPDX
    readme = (RAIZ / "README.md").read_text(encoding="utf-8")
    secao = readme.split("## Licença", 1)[1]
    assert SPDX in secao
