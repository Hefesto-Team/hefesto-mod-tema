from __future__ import annotations

import json
import re
import shutil
import subprocess

import pytest
from apoio import RAIZ, Casa

MANIFESTO = json.loads((RAIZ / "hefesto-mod.json").read_text(encoding="utf-8"))
FOLHA = (RAIZ / MANIFESTO["tema"]["folhas_por_escolha"]["Claro"]).read_text(encoding="utf-8")
OPCOES = {o["id"]: o for o in MANIFESTO["opcoes"]}

TEXTOS = ("--fg", "--texto-suave", "--texto-mudo", "--comment")
FUNDOS = ("--app-bg", "--panel", "--elevated")
DO_NUCLEO = ("--rot-campo",)
ACENTOS = ("--green", "--cyan", "--purple", "--orange", "--pink", "--red", "--yellow")
DA_BARRA = {"color", "background", "border-bottom", "border-radius", "font-weight"}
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


def test_a_folha_nao_escreve_o_papel_que_e_do_nucleo() -> None:
    fixados = sorted(set(DO_NUCLEO) & set(TOKENS))
    assert fixados == [], f"a folha fixa a cor de um papel que o Hefesto decide: {fixados}"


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


def test_o_hefesto_liga_o_tema_com_a_folha_da_pasta(casa: Casa) -> None:
    casa.instalar(casa.copia_do_tema("inteira", FOLHA))
    codigo, dito = casa.ligar(MANIFESTO["id"])
    assert codigo == 0 and "ligada" in dito, dito


@pytest.mark.parametrize("estrago", ["#dddddd", "url(x)"])
def test_o_hefesto_nao_liga_o_tema_com_a_folha_estragada(casa: Casa, estrago: str) -> None:
    folha = FOLHA.replace(f"--fg:{TOKENS['--fg']};", f"--fg:{estrago};", 1)
    assert folha != FOLHA
    casa.instalar(casa.copia_do_tema("estragada", folha))
    codigo, dito = casa.ligar(MANIFESTO["id"])
    assert codigo != 0 and "não liga" in dito, dito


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


def test_o_mod_validar_do_hefesto_confere(hefesto: list[str]) -> None:
    feito = subprocess.run([*hefesto, "mod", "validar", str(RAIZ)], capture_output=True, text=True,
                           timeout=60, check=False)
    assert feito.returncode == 0 and "confere" in feito.stdout, feito.stdout + feito.stderr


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


def test_o_exemplo_do_readme_so_usa_o_que_o_readme_diz_que_vale_na_barra() -> None:
    texto = _exemplo_do_meu_css()["texto"]
    assert not re.search(r"url\(|@import|expression\(|\\|<|gradient\(", texto)
    assert len(texto.encode("utf-8")) <= 16 * 1024
    regras = re.findall(r"^([^{}\n]+?) \{([^{}]*)\}$", texto, re.M)
    assert len(regras) == texto.count("{") == texto.count("}")
    da_barra = {seletor: corpo for seletor, corpo in regras if seletor.startswith("headerbar")}
    assert {f"headerbar button.{b}:hover"
            for b in ("fechar", "minimizar", "maximizar")} <= set(da_barra)
    for seletor, corpo in da_barra.items():
        nomes = {d.split(":", 1)[0].strip() for d in corpo.split(";") if d.strip()}
        assert nomes <= DA_BARRA, (seletor, nomes - DA_BARRA)
        assert set(re.findall(r"var\((--[\w-]+)\)", corpo)) <= set(TOKENS), seletor


def test_a_troca_da_tema_claro_leva_as_escolhas_e_o_meu_css(casa: Casa) -> None:
    antiga = casa.extensoes / "antiga"
    antiga.mkdir()
    (antiga / "hefesto-mod.json").write_text(json.dumps({
        "id": "tema-claro", "nome": "Tema claro", "versao": "1.2.0", "api": ">=2,<3",
        "licenca": MANIFESTO["licenca"], "descricao": "A de antes.",
        "tipos": ["tema"], "permissoes": ["tema"],
        "tema": {"botoes": "esquerda", "botoes_pela_opcao": "botoes_a_esquerda",
                 "arquivo": "tema.css", "cor_pela_opcao": "cores_claras"},
        "opcoes": [{"id": nome, "rotulo": rotulo, "tipo": tipo, "padrao": False}
                   for nome, rotulo, tipo in (("cores_claras", "Cores", "ligado"),
                                              ("botoes_a_esquerda", "Botões", "ligado"),
                                              ("meu_css", "Meu CSS", "css"))],
    }), encoding="utf-8")
    (antiga / "tema.css").write_text(FOLHA, encoding="utf-8")
    shutil.copy(RAIZ / "LICENSE", antiga / "LICENSE")
    casa.instalar(antiga)
    guardado = casa.da_extensao("tema-claro")
    guardado.mkdir(parents=True)
    (guardado / "opcoes.json").write_text(json.dumps(
        {"cores_claras": True, "botoes_a_esquerda": True, "meu_css": True}), encoding="utf-8")
    (guardado / "meu.css").write_text(".logo { border-radius: 50%; }\n", encoding="utf-8")
    codigo, dito = casa.ligar("tema-claro")
    assert codigo == 0, dito
    casa.instalar(casa.copia_do_tema("nova", FOLHA))
    escolhas = casa.escolhas(MANIFESTO["id"])
    assert {k: escolhas.get(k) for k in ("tema", "botoes", "meu_css")} == {
        "tema": "Claro", "botoes": "Esquerda", "meu_css": True}
    assert (casa.da_extensao(MANIFESTO["id"]) / "meu.css").read_text(encoding="utf-8") == (
        ".logo { border-radius: 50%; }\n")
    listadas = casa.rodar("listar").stdout
    assert MANIFESTO["id"] in listadas and "tema-claro" not in listadas


def test_o_readme_diz_onde_mora_o_importado(casa: Casa) -> None:
    leia = " ".join((RAIZ / "README.md").read_text(encoding="utf-8").split())
    casa.instalar(casa.copia_do_tema("inteira", FOLHA))
    assert (casa.config / "mods.json").is_file()
    assert f"~/.config/{casa.config.name}/mods/{MANIFESTO['id']}/" in leia
    assert "mora na pasta de dados da extensão" not in leia


def test_o_important_no_fim_de_um_valor_nao_recusa_a_folha(casa: Casa) -> None:
    marcada = FOLHA.replace(TOKENS["--fg"] + ";", TOKENS["--fg"] + " !important;", 1)
    assert marcada != FOLHA
    casa.instalar(casa.copia_do_tema("marcada", marcada))
    codigo, dito = casa.ligar(MANIFESTO["id"])
    assert codigo == 0, dito
    leia = " ".join((RAIZ / "README.md").read_text(encoding="utf-8").split())
    assert "`!important` no fim de um valor se ignora" in leia
