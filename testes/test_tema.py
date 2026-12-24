from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = json.loads((RAIZ / "hefesto-mod.json").read_text(encoding="utf-8"))
FOLHA = (RAIZ / MANIFESTO["tema"]["folhas_por_escolha"]["Claro"]).read_text(encoding="utf-8")
OPCOES = {o["id"]: o for o in MANIFESTO["opcoes"]}

TEXTOS = ("--fg", "--texto-suave", "--texto-mudo", "--comment", "--rot-campo")
FUNDOS = ("--app-bg", "--panel", "--elevated")
ACENTOS = ("--green", "--cyan", "--purple", "--orange", "--pink", "--red", "--yellow")
PROIBIDO = re.compile(r"url\(|@import|\\|var\(|!important", re.IGNORECASE)


def _tokens(folha: str) -> dict[str, str]:
    corpo = re.fullmatch(r"\s*:root\s*\{([^{}]*)\}\s*", folha)
    assert corpo, "a folha é um bloco :root{…} só"
    pares = (d.split(":", 1) for d in corpo.group(1).split(";") if d.strip())
    return {k.strip(): v.strip() for k, v in pares}


def _luminancia(cor: str) -> float:
    canais = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canais]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contraste(a: str, b: str) -> float:
    claro, escuro = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


TOKENS = _tokens(FOLHA)


def _regua_do_tema() -> Any:
    tema = pytest.importorskip("hefesto_dualsense4unix.mods.tema")
    pagina = getattr(tema, "PAGINA_DOS_TOKENS", None)
    if pagina is not None and not pagina.is_file():
        pytest.skip(f"o Hefesto do caminho é um clone sem as páginas geradas ({pagina.name}): "
                    "a régua do tema lê dela as cores da casa")
    return tema


def test_o_manifesto_e_so_tema_sem_processo() -> None:
    assert MANIFESTO["tipos"] == ["tema"]
    assert MANIFESTO["permissoes"] == ["tema"]
    assert "processo" not in MANIFESTO
    assert len(FOLHA.encode("utf-8")) <= 16 * 1024


def test_a_folha_nao_carrega_nada_de_fora() -> None:
    assert not PROIBIDO.search(FOLHA)
    assert not any(k.startswith(("--cosmic", "--starlight", "--galactic", "--white"))
                   for k in TOKENS), "as cores dos plásticos são do controle, não do tema"


@pytest.mark.parametrize(("grupo", "piso"), [(TEXTOS, 4.5), (ACENTOS, 3.0)])
def test_cada_texto_e_cada_destaque_passa_sobre_cada_fundo(grupo: tuple[str, ...],
                                                           piso: float) -> None:
    for cor in grupo:
        for fundo in FUNDOS:
            assert re.fullmatch(r"#[0-9a-f]{6}", TOKENS[cor]), cor
            assert _contraste(TOKENS[cor], TOKENS[fundo]) >= piso, (cor, fundo)


def test_o_rotulo_de_campo_segue_o_verde() -> None:
    assert TOKENS["--rot-campo"] == TOKENS["--green"]


def test_o_escuro_e_o_padrao_e_o_claro_esta_a_um_clique() -> None:
    bloco = MANIFESTO["tema"]
    tema = OPCOES[bloco["cor_pela_opcao"]]
    assert tema["tipo"] == "escolha" and tema["padrao"] == "Escuro"
    assert tema["escolhas"] == ["Escuro", "Claro", "Importado"]
    assert set(bloco["folhas_por_escolha"]) == {"Claro"}, "o Escuro é o da casa, sem folha"
    assert bloco["importados_por_escolha"] == {"Importado": "tema_importado"}


def test_os_botoes_ficam_do_lado_do_sistema_de_fabrica() -> None:
    bloco = MANIFESTO["tema"]
    botoes = OPCOES[bloco["botoes_pela_opcao"]]
    assert botoes["padrao"] == "Do sistema" and "Do sistema" not in bloco["lados_por_escolha"]
    assert bloco["lados_por_escolha"] == {"Esquerda": "esquerda", "Direita": "direita"}


def test_o_que_quem_usa_traz_entra_por_importar() -> None:
    bloco = MANIFESTO["tema"]
    assert OPCOES["tema_importado"]["formato"] == "tema"
    assert OPCOES[bloco["logo_pela_opcao"]]["formato"] == "logo"
    assert OPCOES[bloco["destaque_pela_opcao"]]["tipo"] == "cor"
    assert OPCOES[bloco["destaque_ligado_pela_opcao"]]["padrao"] is False


def test_a_troca_traz_as_escolhas_da_tema_claro() -> None:
    assert MANIFESTO["substitui"] == ["tema-claro"]
    assert OPCOES["tema"]["herda"] == {"cores_claras": {"true": "Claro", "false": "Escuro"}}
    assert OPCOES["botoes"]["herda"] == {"botoes_a_esquerda": {"true": "Esquerda"}}
    assert "meu_css" in OPCOES, "o meu.css passa pelo id igual"


def test_a_tela_tem_rotulo_curto_com_maiuscula_e_dica() -> None:
    grupos = {o["grupo"] for o in MANIFESTO["opcoes"]}
    for o in MANIFESTO["opcoes"]:
        assert o["rotulo"][0].isupper() and len(o["rotulo"]) <= 12, o["id"]
        chave_da_aba = o["tipo"] == "ligado" and o["rotulo"] in grupos
        assert chave_da_aba or o.get("dica"), f"{o['id']} sem dica"


def test_o_css_de_quem_usa_e_uma_opcao_so_e_vem_desligada() -> None:
    do_css = [o for o in MANIFESTO["opcoes"] if o["tipo"] == "css"]
    assert [o["id"] for o in do_css] == ["meu_css"]
    assert do_css[0]["padrao"] is False
    assert "meu_css" not in MANIFESTO["tema"].values()
    assert not (RAIZ / "meu.css").exists(), "o CSS de quem usa mora nos dados, não na extensão"


def test_a_regua_do_hefesto_aceita_a_folha() -> None:
    tema = _regua_do_tema()
    aceito = tema.validar(FOLHA)
    assert aceito.tokens["--app-bg"] == TOKENS["--app-bg"]


def test_a_logo_ganha_o_disco_escuro_de_sempre() -> None:
    assert TOKENS["--logo-fundo"] == "radial-gradient(circle at 35% 30%,#3b2d5c,#1a1b24 70%)"
    assert TOKENS["--logo-aro"] == TOKENS["--linha"]


def test_o_fundo_em_volta_da_janela_fica_um_tom_abaixo_do_fundo() -> None:
    assert TOKENS["--fundo-da-pagina"] == "#dde1ea"
    assert _luminancia(TOKENS["--fundo-da-pagina"]) < _luminancia(TOKENS["--app-bg"])
    assert _contraste(TOKENS["--fg"], TOKENS["--fundo-da-pagina"]) >= 4.5


def test_o_vazio_do_espectro_fica_um_tom_abaixo_do_painel_sem_pesar() -> None:
    vazio = TOKENS["--c-vazio"]
    assert _luminancia(vazio) < _luminancia(TOKENS["--panel"])
    assert all(_contraste(vazio, TOKENS[f]) < 1.3 for f in FUNDOS), "o vazio do espectro pesa como texto"


OS_PLASTICOS_MAIS_CLAROS = {"white": "#e4e0d8", "astro-bot": "#e8e4dc"}


def test_o_vazio_do_espectro_se_separa_do_controle_branco() -> None:
    vazio = TOKENS["--c-vazio"]
    juntos = {nome: round(_contraste(vazio, cor), 3) for nome, cor in OS_PLASTICOS_MAIS_CLAROS.items()
              if _contraste(vazio, cor) < 1.1}
    assert juntos == {}, f"a faixa livre some na faixa do controle claro: {juntos}"


def test_o_manifesto_passa_pela_regua_do_hefesto() -> None:
    manifesto = pytest.importorskip("hefesto_dualsense4unix.mods.manifesto")
    aceito = manifesto.ler_manifesto(RAIZ)
    assert aceito.id == "gerenciador-de-tema" and aceito.nome == "Gerenciador de Tema"
    assert [o.id for o in aceito.opcoes] == list(OPCOES)
    assert aceito.opcao_do_css is not None and aceito.opcao_do_css.id == "meu_css"


def _exemplo_do_meu_css() -> dict[str, str]:
    texto = (RAIZ / "README.md").read_text(encoding="utf-8")
    bloco = re.search(r"pronto para colar no Meu CSS:\n\n```css\n(.*?)```", texto, re.S)
    assert bloco, "o exemplo do Meu CSS saiu do README"
    regras = re.findall(r"^(headerbar button\.\w+(?::hover)?) \{([^}]*)\}", bloco.group(1), re.M)
    fundos = {}
    for seletor, corpo in regras:
        achado = re.search(r"background:\s*([^;]+);", corpo)
        if achado:
            fundos[seletor] = achado.group(1).strip()
    return {"texto": bloco.group(1), **fundos}


def test_o_exemplo_do_readme_guarda_o_hover_de_cada_botao() -> None:
    exemplo = _exemplo_do_meu_css()
    for botao in ("fechar", "minimizar", "maximizar"):
        repouso = exemplo.get(f"headerbar button.{botao}")
        sobre = exemplo.get(f"headerbar button.{botao}:hover")
        assert repouso and sobre and sobre != repouso, (botao, repouso, sobre)


def test_o_exemplo_do_readme_passa_pela_regua_do_meu_css() -> None:
    meu_css = pytest.importorskip("hefesto_dualsense4unix.mods.meu_css")
    aplicada = meu_css.aplicar(_exemplo_do_meu_css()["texto"])
    seletores = {s for s, _ in meu_css.regras_da_janela(aplicada)}
    assert {f"headerbar button.{b}:hover" for b in ("fechar", "minimizar", "maximizar")} <= seletores


def test_o_readme_diz_onde_mora_o_importado_e_o_que_o_hefesto_faz_com_o_important(
        tmp_path: Path) -> None:
    tema = _regua_do_tema()
    caminhos = pytest.importorskip("hefesto_dualsense4unix.utils.xdg_paths")
    importados = pytest.importorskip("hefesto_dualsense4unix.mods.importados")
    instalador = pytest.importorskip("hefesto_dualsense4unix.mods.instalador")
    leia = " ".join((RAIZ / "README.md").read_text(encoding="utf-8").split())
    lugares = instalador.Lugares(codigo=tmp_path / "código", dados=tmp_path / "dados" / "mods",
                                 registro=tmp_path / "config" / "mods.json",
                                 estado=tmp_path / "estado" / "mods.json")
    copia = importados.caminho(MANIFESTO["id"], "tema_importado", lugares)
    assert copia.parent == lugares.registro.parent / "mods" / MANIFESTO["id"]
    assert caminhos.mods_registro_path().parent == caminhos.config_dir()
    assert f"{caminhos.config_dir().name}/mods/{MANIFESTO['id']}/" in leia
    assert "mora na pasta de dados da extensão" not in leia
    marcada = FOLHA.replace(TOKENS["--fg"] + ";", TOKENS["--fg"] + " !important;", 1)
    assert marcada != FOLHA
    assert tema.validar(marcada).tokens == tema.validar(FOLHA).tokens
    assert "`!important` no fim de um valor se ignora" in leia
