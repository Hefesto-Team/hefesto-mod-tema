from __future__ import annotations

from apoio import RAIZ

import hefesto_mod as kit


def test_nada_da_extensao_importa_o_hefesto_por_dentro() -> None:
    assert [str(a) for a in kit.importacoes_de_dentro(RAIZ)] == []
