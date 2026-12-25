# Mudanças

## 2.0.3 (25/12/2026)

- O Claro deixa de fixar a cor do rótulo dos campos (`--rot-campo`), e quem a decide é o Hefesto de quem usa: até a 0.9.5.9, o verde do tema, como antes; no Hefesto que põe esses rótulos no texto suave, eles saem no texto suave também no Claro, em vez de seguir verdes.
- O repositório traz o kit do Hefesto, o `hefesto_mod.py` 5, copiado sem mudar um byte, com uma prova que reprova a cópia velha ou mudada. Só os testes o usam: a extensão segue sem programa nenhum, e a janela não muda.
- As provas com o Hefesto passam pelos comandos dele (`mod validar`, `mod instalar` e `mod ligar`), numa casa de mentira, e não mais por importar o código dele; outra prova reprova quem voltar a importar. Ganharam prova de verdade a folha estragada, que não liga, e a troca da `tema-claro`, que leva as escolhas e o `meu.css`.
- A conferência no GitHub passa ao fluxo do projeto do Hefesto, no Python 3.10 e no 3.12, com o Hefesto da versão mínima e o conferidor que reprova a corrida.

## 2.0.2 (24/12/2026)

- O Claro troca o vazio do espectro do rádio (`--c-vazio`), que no Escuro é o cinza quase preto e no Claro fica um cinza quase branco, mais claro que o controle branco (21/12/2026); antes, as faixas livres do rádio saíam quase pretas no Claro, e com o primeiro par claro sumiam na faixa do controle branco.
- O manifesto declara o Hefesto mínimo, 0.9.5.5, o primeiro que conhece o campo `hefesto` (24/12/2026). O Hefesto 0.9.5.4 ou mais antigo recusa o manifesto pelo campo que não conhece e fica com a 2.0.1; quando o mínimo subir, a recusa passa a dizer «pede o Hefesto X ou mais novo».
- A versão mínima ganha prova: com `HEFESTO_DO_MINIMO` apontando a pasta `src` do Hefesto dessa versão (com o `pyproject.toml` dela ao lado), o `testes/test_o_hefesto_minimo.py` confere que esse Hefesto aceita o manifesto; sem a variável, o teste pula dizendo o motivo.
- As duas provas que passam a folha pela régua do Hefesto pulam, dizendo o motivo, quando o Hefesto ao lado é um clone sem as páginas geradas (a régua lê delas as cores da casa); antes, quebravam num arquivo que só existe depois de gerar. Com o Hefesto instalado, rodam como antes. O resumo dos testes passa a dizer o motivo de todo pulo.
- O README diz a versão certa em que a cópia do que se importa passou para a pasta da extensão na configuração do Hefesto: a 0.9.5.5, não a 0.9.6.

## 2.0.1 (03/12/2026)

- A extensão passa a GPL-3.0-or-later (26/11/2026): o `LICENSE` é o texto da GPL-3, e o `licenca` do manifesto e a seção «Licença» do README dizem o mesmo, com uma prova que confere os três. Antes era MIT; a autoria fica.
- O exemplo do Meu CSS no README guarda o `:hover` de cada botão da barra, e o README diz que desligar o Meu CSS devolve a barra da interface na hora (01/11/2026).
- O repositório roda os próprios testes e o conferidor do Hefesto a cada push e toda segunda-feira (25/11/2026).
- O README diz onde mora a cópia do que se importa (desde o Hefesto 0.9.5.5, a pasta da extensão na configuração do Hefesto, não a de dados) e que o `!important` no fim de um valor do tema importado se ignora, em vez de recusar a folha.

## 2.0.0 (30/10/2026)

- A extensão vira o **Gerenciador de Tema** (`gerenciador-de-tema`) e mora em https://github.com/Hefesto-Team/hefesto-mod-tema. Substitui a `tema-claro`: instalar a nova tira a antiga e mantém as escolhas já feitas e o `meu.css`.
- O tema se escolhe: Escuro (de fábrica), Claro ou Importado, um `.css` seu conferido pela régua de contraste.
- A cor de destaque se escolhe; a que fica ilegível sobre os fundos não liga, e a janela diz por quê.
- Os botões da janela vão para o lado do sistema, para a esquerda ou para a direita.
- A logo se importa: PNG, JPEG ou WebP, até 256 KB e 1024 px de lado.
- O seu CSS alcança a barra da janela: a regra que começa por `headerbar` pinta a barra, o título e os botões (`button.fechar`, `button.minimizar`, `button.maximizar`). O README traz os seletores e um exemplo pronto.
- Sem aviso ao ligar: o install do Hefesto a traz ligada no Escuro, sem mudar nada na tela.
- Pede o Hefesto que conhece as opções `importar` e `cor` e o bloco `tema` por escolha (a mesma API 2): um Hefesto anterior recusa o manifesto e fica com a 1.2.0.

## 1.2.0 (22/10/2026)

- Nova opção «Usar o meu CSS» (desligada de fábrica), e o botão «Editar o meu CSS» ao lado: o `meu.css` é uma folha SUA, livre (cor e layout), que o Hefesto põe por cima do tema e aplica ao salvar, sem reabrir a janela. Fica na pasta de dados da extensão, nasce com um exemplo comentado e sobrevive às atualizações da extensão.
- Não vale `url()`, `@import`, funções de imagem, `expression()`, barra invertida nem «<»; passando de 16 KB, ou errando uma chave, o arquivo inteiro fica sem valer e a janela da extensão diz a linha.
- Pede o Hefesto que conhece a opção do tipo `css` (a mesma API 2): um Hefesto anterior recusa o manifesto, então quem não atualizou o Hefesto fica na 1.1.0.

## 1.1.0 (22/10/2026)

- A extensão também escolhe o lado dos botões da janela: fechar, maximizar e minimizar vão para a esquerda (`"botoes": "esquerda"` no bloco `tema`).
- Duas opções, «Cores claras» e «Botões à esquerda», ambas ligadas de fábrica: cor e lado se escolhem separados e valem na hora, com a janela aberta.
- Pede o Hefesto que lê o lado dos botões no bloco `tema` (a mesma API 2): um Hefesto anterior recusa o bloco com mais de uma chave e não liga o tema, então quem não atualizou o Hefesto fica na 1.0.0.

## 1.0.0 (20/10/2026)

- A extensão nasce: o fundo claro, os textos escuros, os sete destaques e as cores das categorias da aba Conexões, medidos pela régua de contraste do Hefesto.
- A logo ganha o disco escuro de sempre (`--logo-fundo`) e o aro claro (`--logo-aro`): as cores da logo não mudam.
- O fundo em volta da janela fica claro (`--fundo-da-pagina`), um tom abaixo do fundo da interface.
- Ligar e desligar valem na hora, com a janela aberta (Hefesto com o tema ao vivo).
