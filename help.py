"""
help.py
Textos de ajuda de cada etapa. Chamado pela opção '?' de qualquer menu.
"""

HELP = {
    "main": """
MENU PRINCIPAL
  Simular       percorre as etapas: arquivos, modelos, tipo de início,
                parâmetros, execução e gráficos.
  Lote          escolhe um .atp e vários casos .json (os que indicam
                esse .atp ou nenhum) e roda todos em sequência, gravando
                só PLT/<atp>_<caso>.plt de cada um, para comparar. Sem
                gráficos nem debug; ao terminar, mostra uma tabela e volta
                ao menu principal.
  Ajuda         este texto.
  Sobre         contexto do programa.
  Bibliografia  referências usadas no desenvolvimento.
Pastas usadas (criadas automaticamente na primeira execução):
  ATP/    arquivos .atp de entrada
  case/   casos .json (disjuntores, faltas, para-raios, transformadores)
  cards/  cards extraídos do .atp, um json por tipo
  PLT/    .plt único de cada caso e referências .plt para comparação
  CSV/    fluxo de potência, resumos, comparações e referências .csv
  PNG/    figuras dos gráficos e das comparações
  debug/  registros do modo debug
Em todo menu: 'v' volta ao menu anterior (os arquivos já gravados são
mantidos); '?' mostra a ajuda; 's' sai do programa (pede confirmação);
toda ação pede confirmação antes de executar.
Ao refazer uma etapa, ela reescreve os próprios resultados daquele caso
(cards, fluxo, resumo, debug e gráficos): fica sempre a última execução.
""",
    "batch": """
LOTE: VÁRIOS CASOS DE UM .ATP
1. Escolha o .atp (pasta ATP/).
2. Marque os casos: o número de um caso marca ou desmarca; também há
   'Marcar todos' e 'Desmarcar todos'. Só aparecem os casos que indicam
   esse .atp (chave "atp") ou que não indicam nenhum.
3. Escolha o início: regime permanente ou partida a frio.
Cada caso grava só PLT/<atp>_<caso>.plt, com todas as grandezas e os rms
de "rms_vars". Um caso com erro é anotado e o lote continua; Ctrl+C
interrompe o lote. No fim aparece uma tabela (caso, .plt, passos, tempo)
e o programa volta direto ao menu principal.
""",
    "files": """
ETAPA 1: ARQUIVOS
Escolha o .atp (pasta ATP/) e o caso .json (pasta case/). O .atp é lido em
colunas fixas e cada tipo de card vai para cards/<caso>/<tipo>.json. Depois
o .atp é reconstruído a partir dos json (rebuilt.atp) e relido: se algum
card divergir, o relatório mostra qual.
O caso .json completa o que o .atp não tem: quais chaves são disjuntores
(com o tempo de cada polo e religamento), as faltas, as curvas dos
para-raios e os transformadores. Veja o README para o formato.
""",
    "models": """
ETAPA 2: MODELOS
load_models lê os cards e cria um objeto por elemento:
  Resistor, Inductor (RL acoplado), Capacitor, BergeronLine, Switch,
  CircuitBreaker, Fault, SurgeArrester, Transformer e fontes.
Cada classe tem calc_companion (condutância do modelo de acompanhamento)
e calc_values (corrente no instante e histórico do próximo passo).
Confira a lista: nós, fases e classes de cada elemento.
""",
    "start": """
ETAPA 3: TIPO DE INÍCIO
Alt. 1  Regime permanente: fluxo de potência trifásico em f0 com as linhas
        no modelo π com correção hiperbólica (exato para a linha de
        parâmetros distribuídos). Os fasores inicializam os históricos e os
        buffers das linhas em [-τ, 0], e o transitório começa sem degrau.
Alt. 2  Partida a frio: históricos em zero e fontes entrando em t = 0.
""",
    "params": """
ETAPA 4: PARÂMETROS
Δt e t_max vêm do .atp, a menos que o caso .json os defina. Δt precisa ser
menor que o menor tempo de trânsito das linhas. Para manobras, 1 a 20 µs
costuma ser adequado.
""",
    "run": """
ETAPA 5: EXECUÇÃO
Normal  grava só os resultados.
Debug   grava também debug/<caso>/: G inicial, log de estados da G
        (log_G.csv: tempo, posição (i, j) e nós, valor anterior, valor
        novo e descrição dos eventos de chaves, disjuntores, faltas e
        para-raios que a mudaram), eventos, retratos de G, históricos a
        cada N passos (debug_every no caso .json) e um resumo.
Na primeira montagem de G aparecem as dimensões de G, G_UU, G_UK, I e V.
Ao fim, PLT/<caso>.plt recebe todas as grandezas calculadas (um .plt
único por caso). Fluxo e resumos vão para CSV/.
Antes do laço, os tempos de comando de chaves, disjuntores e faltas são
levados ao múltiplo de Δt mais próximo; os ajustes aparecem na tela.
Chaves, disjuntores e faltas são chaves temporizadas, como no ATP:
fecham por tempo (t >= T-cl) e abrem com t > T-op e (troca de sinal da
corrente ou |i| < Imar). Imar: I_margin do elemento, Ie do card,
"I_margin_A" do caso ou 0 A. Aberturas não executadas até t_max são
avisadas ao fim. O para-raios é resolvido por trechos lineares;
se o trecho mudar, o mesmo instante é resolvido de novo (até 20 vezes).
""",
    "plot": """
ETAPA 6: GRÁFICOS
  Gráficos do caso .json  os gráficos da lista "plots" do caso (aparece
                          só quando o caso tem essa lista)
  Gráficos sugeridos      montados a partir do resultado: barras com maior
                          tensão, cada para-raios, energia total, cada
                          disjuntor/chave manobrada, cada falta e um
                          diagnóstico (flag_G e trechos dos para-raios)
  Escolher as grandezas   seleção manual por grupos, com opção de rms
  Comparar com o ATP      escolha a referência (.plt convertido do .pl4,
                          na pasta PLT/, ou .csv, na pasta CSV/), os
                          pares de variáveis (automáticos pelo nome ou
                          escolhidos à mão), o tipo de gráfico (sobrepor
                          e/ou diferença) e a janela de tempo. A
                          referência pode estar em V/J (padrão: OpenEMT
                          atual e ATP) ou kV/kJ (.plt antigos). Saem
                          PNG/<caso>_comp_NN.png e CSV/<caso>_comparacao.csv
                          (máximos, maior diferença e diferença rms)
Os gráficos abrem numa janela e são gravados em PNG/<caso>_NN.png.
Não há .plt por gráfico: o .plt do caso é único, PLT/<caso>.plt, com todas
as grandezas; rms pedidos num gráfico são acrescentados a ele. No .plt,
todas as variáveis têm o prefixo 'OpenEMT:'. Tudo o que é gravado (.plt e
.csv) está em V, A e J, e os gráficos também. Num gráfico com canais
(lista "plots" do caso), o "ylabel" de cada canal ainda pode pedir
kV, kA, kJ ou pu.
""",
}


def show_help(stage="main"):
    print(HELP.get(stage, HELP["main"]))
    try:
        input("Enter para voltar ao menu...")
    except EOFError:
        pass
