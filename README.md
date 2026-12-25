# hefesto-mod-tema

O **Gerenciador de Tema** do Hefesto: Escuro ou Claro, um tema seu, a cor de destaque, o lado dos botões da janela,
a sua logo e o seu CSS. O Hefesto o traz de fábrica, ligado no Escuro.

> Não roda programa nenhum e não lê nada da sua casa: é um manifesto e uma folha de cores.

## O que ele faz

O [Hefesto](https://github.com/Hefesto-Team/hefesto-dualsense4unix) nasce escuro. Na janela da extensão, aba
Experimental, as opções se arrumam em quatro abas:

| aba | opção | o que faz |
| --- | --- | --- |
| Cores | Tema | Escuro (o da casa), Claro (`tema.css`) ou Importado |
| Cores | Arquivo | aparece com Importado: um `.css` só com o bloco `:root{…}` |
| Destaque | Cor | com a bolinha da aba acesa, a cor das chaves e dos realces |
| Janela | Botões | Do sistema, Esquerda ou Direita: o lado de fechar, maximizar e minimizar |
| Janela | Logo | uma imagem sua no lugar da logo |
| CSS | Meu CSS | uma folha sua por cima da interface |

Tudo vale na hora, com a janela aberta. Desligar a extensão devolve o Escuro, a logo e os botões do sistema.

## O que o Hefesto confere

O que você importa é dado, nunca código, e passa pela régua antes de valer:

- **Tema importado e Claro:** cada texto passa de 4,5:1 e cada destaque de 3:1 sobre os três fundos. Não vale
  `url()`, `@import`, `var()` nem barra invertida; o `!important` no fim de um valor se ignora.
- **Cor de destaque:** a que não passa de 3:1 sobre os fundos do tema não liga, e a janela diz por quê na linha.
- **Logo:** PNG, JPEG ou WebP, conferida pelos bytes, até 256 KB e de 16 a 1024 px de lado. SVG nunca.
- **Meu CSS:** cor e layout; não vale `url()`, `@import`, funções de imagem, `expression()`, barra invertida nem
  «<», e o teto é 16 KB. Na barra da janela, só cor, fundo, borda, cantos, sombra, espaço e letra, até 48px (3em),
  sem medida negativa e sem letra transparente: nenhum CSS esconde os botões. A linha que o GTK não entende fica
  de fora sozinha, e a janela abre igual.

A cópia do que você importa mora na pasta da extensão dentro da configuração do Hefesto
(`~/.config/hefesto-dualsense4unix/mods/gerenciador-de-tema/`, pelo `XDG_CONFIG_HOME`), ao lado das escolhas, e a
atualização não a toca. É assim desde o Hefesto 0.9.5.5; até a 0.9.5.4, ela morava na pasta
de dados da extensão.

## Os botões da janela pelo seu CSS

O seu CSS vale na página e na barra de cima. Toda regra que começa por `headerbar` vai para a barra; o resto, para a
página. `var(--token)` vira a cor do tema em uso.

| o que | seletor |
| --- | --- |
| a barra | `headerbar` |
| fechar | `headerbar button.fechar` |
| minimizar | `headerbar button.minimizar` |
| maximizar | `headerbar button.maximizar` |
| o título | `headerbar .title` |
| o subtítulo | `headerbar .subtitle` |
| a logo (na página) | `.logo` |

Botões redondos nas cores do tema, pronto para colar no Meu CSS:

```css
headerbar { background: #1e1f29; border-bottom: 2px solid var(--purple); }
headerbar .title { color: #f1fa8c; font-weight: bold; }
headerbar .subtitle { color: #8be9fd; }
headerbar button.fechar { background: #ff5555; color: #1e1f29; border-radius: 50%; }
headerbar button.minimizar { background: var(--purple); color: #1e1f29; border-radius: 50%; }
headerbar button.maximizar { background: var(--green); color: #1e1f29; border-radius: 50%; }
headerbar button.fechar:hover { background: #ff8a8a; }
headerbar button.minimizar:hover { background: #cfb3ff; }
headerbar button.maximizar:hover { background: #a6ffbd; }
.logo { border-radius: 50%; }
```

Desligar o Meu CSS devolve a barra da interface na hora.

## Instalar

O install do Hefesto já a traz e liga. À mão:

```bash
hefesto-dualsense4unix mod instalar https://github.com/Hefesto-Team/hefesto-mod-tema
hefesto-dualsense4unix mod ligar gerenciador-de-tema
```

A extensão instalada pelo git se atualiza sozinha. Substitui a antiga `tema-claro`: instalar a nova tira a
antiga e mantém as escolhas já feitas (Claro e botões à esquerda) e o `meu.css`.

## Testes

```bash
python3 -m pytest testes
```

Só a biblioteca padrão do Python e o `pytest`. O `hefesto_mod.py` da raiz é o kit do Hefesto, copiado sem mudar um
byte, e só os testes o usam: a extensão segue sem programa nenhum. Com o Hefesto importável no mesmo Python, ou com o
comando dele em `HEFESTO_COMANDO`, as provas chamam o próprio Hefesto numa casa de mentira: o `mod validar` confere o
manifesto, e o `mod instalar` e o `mod ligar` passam a folha pela régua do tema e levam as escolhas da `tema-claro`.
Sem ele, essas provas pulam dizendo o motivo; se o Hefesto for um clone sem as páginas geradas, pulam as quatro que ligam o
tema, e `python -m hefesto_dualsense4unix.interface.gerar` gera as páginas.

A versão mínima do manifesto (o campo `hefesto`) tem prova própria, o `testes/test_o_hefesto_minimo.py`: com
`HEFESTO_DO_MINIMO` apontando a pasta `src` do Hefesto dessa versão (com o `pyproject.toml` dela ao lado), ele
confere que esse Hefesto aceita o manifesto; sem a variável, pula dizendo o motivo.

## Licença

GPL-3.0-or-later, de Vitória Maria e André Farias (`LICENSE`).
