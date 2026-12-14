# OpenEMT

Simulador trifásico de transitórios eletromagnéticos de manobra, em Python. Lê um circuito do ATP (`.atp`), aplica as manobras descritas num caso (`.json`) e resolve o transitório no tempo com os modelos de acompanhamento de Dommel (regra trapezoidal).

Projeto final de Transitórios Eletromagnéticos de Potência (TEP 2026.2), PPGEET/UFF, prof. Sergio Gomes Junior. Autor: Renan da Silva Freitas.

**Sumário**

1. [Instalação](#1-instalação)
2. [Como rodar](#2-como-rodar)
3. [Fluxograma](#3-fluxograma)
4. [Etapas do modo interativo](#4-etapas-do-modo-interativo)
5. [Arquivos de entrada](#5-arquivos-de-entrada)
6. [Arquivos de saída](#6-arquivos-de-saída)
7. [Modelos de acompanhamento](#7-modelos-de-acompanhamento)
8. [Processos de cálculo](#8-processos-de-cálculo)
9. [Scripts](#9-scripts)
10. [Como estender](#10-como-estender)
11. [Verificações feitas](#11-verificações-feitas)
12. [Referências](#12-referências)

---

## 1. Instalação

É preciso Python 3.10 ou mais novo.

```
pip install -r requirements.txt
```

O `requirements.txt` instala numpy, scipy, pandas, matplotlib, seaborn e pyfiglet.

Na primeira execução, o programa cria as pastas que usa, ao lado do `OpenEMT.py`:

| Pasta | Conteúdo | Quem grava |
|---|---|---|
| `ATP/` | arquivos `.atp` de entrada | você |
| `case/` | casos `.json` | você |
| `cards/` | cards extraídos do `.atp`, `cards/<atp>_<caso>/<tipo>.json`, e o `rebuilt.atp` da validação | programa |
| `PLT/` | o `.plt` de cada caso e as referências `.plt` para comparação | programa / você |
| `CSV/` | fluxo de potência, resumos, estatísticas de comparação e referências `.csv` | programa / você |
| `PNG/` | figuras dos gráficos e das comparações | programa |
| `debug/` | registros do modo debug | programa |

---

## 2. Como rodar

O programa tem três modos de uso.

### 2.1 Interativo, com menus

```
python OpenEMT.py
```

O menu principal tem as opções **Simular**, **Lote**, **Ajuda**, **Sobre**, **Bibliografia** e **Sair**. Em **Simular**, o programa percorre as seis etapas da [seção 4](#4-etapas-do-modo-interativo). Em todo menu valem estas teclas:

| Tecla | Ação |
|---|---|
| número | escolhe a opção |
| `v` | volta ao menu anterior; os arquivos já gravados são mantidos |
| `?` | mostra a ajuda da etapa |
| `s` | sai do programa, com confirmação |

Toda ação pede confirmação antes de executar. Quando uma etapa roda de novo, reescreve os próprios resultados daquele caso.

### 2.2 Lote pelo menu: vários casos de um `.atp`

Serve para gerar os `.plt` de uma série de casos e depois compará-los.

1. Em **Lote: vários casos de um .atp (só os .plt)**, escolha o `.atp`.
2. Escolha os casos. A lista traz os `.json` de `case/` que indicam esse `.atp` na chave `"atp"` ou que não indicam nenhum, todos marcados. O número de um caso marca ou desmarca.
3. Escolha o início: regime permanente ou partida a frio.
4. Os casos rodam em sequência, e cada um grava só `PLT/<atp>_<caso>.plt`.

Esse modo não gera gráficos, debug nem `.csv`. Um caso com erro fica anotado e o lote continua; Ctrl+C interrompe. No fim aparece uma tabela (caso, `.plt`, variáveis, passos, eventos e tempo), e o programa volta direto ao menu principal.

### 2.3 Linha de comando, sem menus

```
python OpenEMT.py --batch ATP/IEEE14.atp case/caso1.json --start steady
python OpenEMT.py --batch case/caso1.json                 # o .atp vem da chave "atp" do caso
python OpenEMT.py --batch ATP/exemplo.atp case/religamento.json --debug --plot v:L6 i:PR6 --show
```

| Opção | Efeito |
|---|---|
| `--batch ATP CASO` | roda um caso sem menus; com só o `CASO.json`, o `.atp` vem do próprio caso |
| `--start steady` / `cold` | Alt. 1, regime permanente (padrão), ou Alt. 2, partida a frio |
| `--debug` | grava `debug/<caso>/` ([seção 6.4](#64-debug)) |
| `--plot P1 P2 …` | gráficos só dessas grandezas (prefixos como `v:L6` ou `i:PR6`) |
| `--show` | abre as figuras na tela; o programa espera você fechá-las para terminar |

Nesse modo, o programa grava o `.plt`, os `.csv`, os gráficos e, se o caso tiver a chave `"comparacao"`, a comparação. Os gráficos seguem esta prioridade:

1. `--plot`;
2. a lista `"plots"` do caso;
3. `"plot_vars"` do caso;
4. os gráficos sugeridos.

---

## 3. Fluxograma

```mermaid
flowchart TD
    A([python OpenEMT.py]) --> B[create_folders<br/>ATP, case, cards, PLT, CSV, PNG, debug]
    B --> M{Menu principal}
    M -->|Simular| E1
    M -->|Lote| L1
    M -->|Ajuda / Sobre / Bibliografia| M
    M -->|Sair| Z([fim])

    subgraph S[Simular: etapas com menu, voltar e confirmação]
      E1[1. Arquivos<br/>escolhe .atp e caso .json<br/>atp2card → cards/*.json<br/>validate_atp: reconstrói e relê] --> E2
      E2[2. Modelos<br/>load_models: um objeto por elemento<br/>reconnect, disjuntores, faltas,<br/>para-raios, transformadores do caso] --> E3
      E3{3. Início} -->|Alt. 1| E3a[solve_steady: fasores em f0<br/>linhas em π com correção hiperbólica<br/>CSV/*_fluxo_*.csv]
      E3 -->|Alt. 2| E3b[partida a frio<br/>históricos zerados]
      E3a --> E4
      E3b --> E4
      E4[4. Parâmetros<br/>Δt e t_max] --> E5
      E5[5. Execução<br/>run_transient, normal ou debug<br/>PLT/caso.plt, CSV/*_resumo_*.csv] --> E6
      E6[6. Gráficos<br/>do caso, sugeridos, escolhidos,<br/>comparação com o ATP<br/>PNG/*.png, CSV/*_comparacao.csv]
    end
    E6 -->|Concluir| M

    subgraph LT[Lote]
      L1[escolhe .atp, casos e início] --> L2[para cada caso:<br/>cards → modelos → regime → transitório]
      L2 --> L3[PLT/atp_caso.plt]
      L3 --> L4[tabela-resumo]
    end
    L4 --> M
```

O laço no tempo da etapa 5 (`transient.run_transient`):

```mermaid
flowchart TD
    I0[ajusta os tempos de manobra ao múltiplo de Δt<br/>calc_companion e históricos iniciais] --> I1[monta G e fatora G_UU por LU<br/>VectorNet reúne os elementos por classe]
    I1 --> P{n = 1 … N}
    P --> C1[chaves com comando pendente:<br/>fecha em t ≥ T-cl<br/>abre com t &gt; T-op e zero de corrente]
    C1 -->|algum polo mudou| R1[recalcula G_eq da chave,<br/>remonta e refatora G,<br/>log da G no debug]
    C1 -->|nada mudou| H
    R1 --> H[históricos das linhas em t − τ<br/>tensões das fontes v_K]
    H --> S1[I = M·H + fontes de corrente<br/>resolve G_UU·v_U = I_U − G_UK·v_K]
    S1 --> PR{para-raios mudou<br/>de trecho?}
    PR -->|sim, até maxit_pr| R2[novo trecho: g e i_h,<br/>remonta G] --> S1
    PR -->|não| U[calc_values vetorizado:<br/>correntes, novos históricos,<br/>energia dos para-raios, buffer das linhas]
    U --> G[grava a linha de resultados<br/>a cada save_every passos]
    G --> P
    P -->|fim| F[avisa aberturas não executadas<br/>resumo de tensões e para-raios]
```

---

## 4. Etapas do modo interativo

| Etapa | O que faz | O que grava |
|---|---|---|
| **1. Arquivos** | Você escolhe o `.atp` (em `ATP/`) e o caso (em `case/`). O `.atp` é lido em colunas fixas e cada tipo de card vai para um json. Depois o `.atp` é reconstruído a partir dos json e relido: qualquer divergência ou card não reconhecido aparece no relatório. | `cards/<atp>_<caso>/` |
| **2. Modelos** | Cria um objeto por elemento e aplica o caso: `reconnect`, disjuntores, faltas, para-raios e transformadores. Mostra a lista de elementos, a base de tensão e de onde ela veio, e os parâmetros das linhas (Zc e τ de cada modo). | — |
| **3. Início** | **Alt. 1:** regime permanente fasorial em f0, com as linhas no modelo π com correção hiperbólica. Os fasores inicializam todos os históricos e o buffer das linhas em [−τ, 0], e o transitório começa sem degrau. **Alt. 2:** partida a frio, com históricos em zero e fontes entrando em t = 0. | `CSV/<caso>_fluxo_{barras,fontes,linhas,chaves}.csv` (Alt. 1) |
| **4. Parâmetros** | Mostra e permite editar Δt e t_max. Avisa se Δt for maior que o menor tempo de trânsito das linhas. | — |
| **5. Execução** | Roda o laço no tempo, no modo normal ou debug. Mostra as dimensões de G, os tempos de manobra ajustados, a barra de progresso e as maiores tensões e solicitações dos para-raios. | `PLT/<caso>.plt`, `CSV/<caso>_resumo_*.csv`, `debug/<caso>/` |
| **6. Gráficos** | **Gráficos do caso:** a lista `"plots"`. **Sugeridos:** barras com maior tensão, cada para-raios, energia total, cada disjuntor, cada falta e um diagnóstico. **Escolher as grandezas:** seleção manual por grupos, com rms opcional. **Comparar com o ATP:** [seção 6.3](#63-comparação-com-o-atp). As figuras abrem numa janela sem travar o menu. | `PNG/<caso>_NN.png`, `PNG/<caso>_comp_NN.png`, `CSV/<caso>_comparacao.csv` |

---

## 5. Arquivos de entrada

### 5.1 `.atp`: o circuito

O arquivo do ATP (gerado pelo ATPDraw, por exemplo) fornece a topologia, os parâmetros, as fontes, as chaves e Δt/t_max. Cards suportados:

| Card | Detalhes |
|---|---|
| Cabeçalho | os dois cartões misc (Δt, t_max, XOPT, COPT), `$VINTAGE,0/1`, `$UNITS`, `POWER FREQUENCY` |
| RLC série | formatos narrow e `$VINTAGE,1` (campos de 16 colunas), ramos por referência, elementos em derivação |
| RL acoplado 51, 52, 53… | matriz cheia ou componentes de sequência |
| Linha Bergeron −1, −2, −3 | ILINE 0, 1 e 2; narrow (campos de 6 colunas) e `$VINTAGE,1` (R', A, B e comprimento em 12 colunas) |
| `TRANSFORMER` saturável | circuito estrela e cópias por referência; vira `SatTransformer` com `RMAG` no enrolamento 1. Se houver curva de magnetização, entra a inclinação do 1º trecho, com aviso de que a saturação não é modelada. |
| Para-raios | tipo 92 com `4444` (pares I, V), tipo 92 com `5555` (exponencial, convertida em trechos) e tipo 99 |
| Chaves | controladas por tempo e `MEASURING`; duas chaves entre os mesmos nós viram `NO1-NO2` e `NO1-NO2#2` |
| Fontes | tipo 14 (cossenoidal, tensão ou corrente) e tipo 11 |
| Seções | `/BRANCH`, `/SWITCH`, `/SOURCE`, `/OUTPUT`; `/MODELS` é pulado com aviso; `BLANK` com ou sem rótulo |

Uma linha que nenhum tipo reconheça vai para `unsupported.json`, gera aviso e faz a validação acusar "card não lido". Nada é descartado em silêncio.

### 5.2 Caso `.json`: as manobras e as saídas

O caso diz o que fazer com o circuito: quais chaves são disjuntores e quando operam, onde entram faltas e para-raios, quais grandezas gravar e plotar. **Tudo é opcional**; o que faltar vem do `.atp`. Os scripts não têm nada específico de um caso ou de um `.atp`.

Exemplo (o `case/caso1.json` completo está na pasta):

```json
{
  "descricao": "falta AG em L0607 de 20 a 190 ms; DJ abre em 120/140 ms e religa",
  "atp": "IEEE14.atp",
  "V_base_kV": 408.24829,
  "maxit_pr": 100,
  "save_every": 1,

  "reconnect": [{"buses": ["V06", "V07"], "replace": {"V06": "L0607", "V07": "L0706"}}],

  "breakers": [{"name": "DJ_V06-V07", "bus_from": "V06", "bus_to": "L0607", "phases": "ABC",
                "closed0": true, "R_on": 1e-6, "R_off": 1e6,
                "commands": [["open", 0.12], ["close", [0.61954577, 0.62003862, 0.61827132]]]}],

  "faults": [{"name": "FT_B6", "bus": "L0607", "type": "AG", "R_f": 10.0,
              "t_fault": 0.02, "t_clear": 0.19}],

  "arresters": [{"name": "PR6", "nodes": ["L0607A", "L0607B", "L0607C"], "V_unit": "V",
                 "V":   [650000, 661861.9, 859083.8, 903427.9, 936520.5, 969613.1, 992777.9],
                 "I_A": [1e-10, 0.0028, 100, 500, 1000, 2000, 2800]}],

  "plt_vars": ["v_V06*", "v_L0607*", "i_DJ_*", "E_PR6*", "TOTAL_energia"],
  "rms_vars": ["v_V06A", "i_FT_B6_Fase_*"],
  "plots": [{"title": "Barra V06", "channels": [{"title": "V06", "ylabel": "V", "vars": ["v_V06*"]}],
             "t_ini": 0.0, "t_fim": 0.8}]
}
```

**Chaves gerais**

| Chave | Significado | Padrão |
|---|---|---|
| `atp` | nome do `.atp` do caso (usado no lote e em `--batch CASO.json`) | — |
| `dt`, `t_max`, `f0` | sobrescrevem o `.atp` | do `.atp` |
| `V_base_kV` | base de pico fase-terra, em kV ([seção 8.1](#81-base-de-tensão)) | deduzida |
| `V_nom_ff_kV`, `V_nom_ft_kV` | alternativa à base: tensão nominal eficaz fase-fase ou fase-terra | — |
| `save_every` | grava 1 a cada N passos | 1 |
| `maxit_pr` | máximo de iterações do para-raios por instante | 20 |
| `I_margin_A` | margem de corrente Imar para abertura de todas as chaves | 0 |
| `debug_every` | no debug, grava históricos a cada N passos | 10 |
| `arresters_enabled` | `false` desliga todos os para-raios | `true` |

**Topologia e manobras.** O caso é aplicado nesta ordem: `reconnect`, `breakers`, `faults`, `transformers`.

- **`reconnect`.** Muda as pontas de um elemento que já existe no `.atp`. `{"buses": ["V06", "V07"], "replace": {"V06": "L0607", "V07": "L0706"}}` pega o elemento ligado exatamente a V06 e V07 (todas as fases) e passa as pontas para L0607 e L0706, abrindo espaço para disjuntores nas extremidades. Com mais de um elemento entre as mesmas barras, `"index"` escolhe qual.
- **`breakers`.** Há duas formas de criar um disjuntor:
  - **juntar chaves do `.atp`:** `"switches": ["BUS1A-LT1A", …]`, com cada chave identificada por `"NO1-NO2"`. Com `"replace_commands": true`, os tempos do `.atp` são ignorados.
  - **criar entre barras:** `"bus_from"`, `"bus_to"` e `"phases"`.

  Em ambas, `"closed0"` define o estado em t = 0, e `"R_on"`/`"R_off"` as resistências (padrão 10⁻⁴ e 10¹⁰ Ω). `"commands"` é uma lista de `["open" | "close", tempo]`: um número vale para todos os polos, e uma lista dá um tempo por polo, na ordem das fases. `"commands_per_pole"` é a alternativa com uma lista de comandos por polo. `"I_margin"` define o Imar do disjuntor.
- **`faults`.** `"bus"` é o prefixo do nó; a fase é acrescentada (`L6` vira `L6A`). Tipos aceitos:
  - `AG`, `BG`, `CG`: fase-terra;
  - `AB`, `BC`, `CA`: fase-fase;
  - `ABG` etc.: fase-fase-terra;
  - `ABC`: trifásica isolada, com o neutro da falta aterrado por 1 MΩ;
  - `ABCG`: trifásica-terra.

  `"R_f"` é a resistência por fase (padrão 0,01 Ω) e `"R_g"` a resistência de terra (opcional). A falta fecha em `"t_fault"` e, se houver `"t_clear"`, abre no zero de corrente depois desse tempo; sem `"t_clear"`, é permanente.
- **`arresters`.** Curva V×I por trechos, simétrica, ligada entre cada nó de `"nodes"` e a terra. `"V"` está em kV, a menos que `"V_unit": "V"`, e `"I_A"` em A. A curva substitui a do `.atp` nos mesmos nós.
- **`transformers`.** Transformador trifásico linear de dois enrolamentos, montado como RL acoplado 6×6. Campos: `"hv"`, `"lv"` (nós), `"connection"` (`YNyn0`, `YNd1`, `Dyn11`…), `"V1_kV"`, `"V2_kV"`, `"S_MVA"`, `"X_pu"`, `"R_pu"` e `"Im_pct"`.

**Saídas**

| Chave | Efeito |
|---|---|
| `plt_vars` | grandezas que abrem o `.plt`, na ordem dada; as demais vêm depois. O `.plt` sempre tem todas. |
| `rms_vars` | grandezas que ganham `<nome>_rms` (janela móvel de um ciclo) no `.plt` |
| `plots` | gráficos do caso: `{"title", "vars", "rms"}` (um subgráfico por tipo) ou `{"title", "channels": [{"title", "ylabel", "vars"}], "t_ini", "t_fim"}` (um subgráfico por canal). `ylabel` em `V`, `A`, `J` (padrão), `kV`, `kA`, `kJ` ou `pu`. |
| `plot_vars` | lista simples de grandezas para o modo em lote |
| `comparacao` | comparação automática no modo em lote ([seção 6.3](#63-comparação-com-o-atp)) |

As grandezas são escritas como prefixo (`v_V06`), glob (`v_V06*`, `i_DJ_*_Fase_A`) ou `{"within": [lista], "glob": "padrão"}`. Valem tanto o nome do `.plt` (`v_V06A`, `i_DJ1_Fase_A`, `OpenEMT:TOTAL_energia`) quanto o interno (`v:V06A`, `i:DJ1:A`, `s:fechado`). Um padrão sem coluna correspondente gera aviso.

**Formato legado.** Casos no formato `simulacao / curvas / disjuntores / para_raios / faltas / saidas` são convertidos sozinhos por `convert_case.py` ao serem lidos. Para gravar a versão convertida: `python convert_case.py entrada.json saida.json`.

### 5.3 Referência para comparação

| Tipo | Onde colocar | Formato |
|---|---|---|
| `.plt` | `PLT/` | formato da [seção 6.1](#61-plt), com qualquer prefixo nos nomes (por exemplo, convertido do `.pl4` do ATP) |
| `.csv` | `CSV/` | cabeçalho e tempo na primeira coluna |

O `.pl4` não é lido diretamente: converta-o antes para `.plt` ou `.csv`. As tensões podem estar em V e J (padrão; saída do ATP e do OpenEMT atual) ou em kV e kJ (`.plt` de versões antigas do OpenEMT).

---

## 6. Arquivos de saída

Tudo o que é gravado está no SI, como no ATP: **tensões em V, correntes em A, energias em J**. Os gráficos usam as mesmas unidades, salvo quando o `ylabel` de um canal pede outra.

### 6.1 `.plt`

Cada caso tem um único `PLT/<atp>_<caso>.plt`, com todas as grandezas calculadas. Os rms entram quando pedidos em `rms_vars` ou num gráfico; neste caso, o `.plt` é regravado. O arquivo é texto, com fim de linha CRLF:

```
  150                                 ← número de colunas, contando o tempo (%5d)
Tempo - segundos
OpenEMT:v_V06A                        ← uma linha por variável, sempre com o prefixo OpenEMT:
…
     0.000000  412297.1161 -209968.8847 -202328.2316  408248.3000 -204124.1500
 -204124.1500  …                      ← seis campos de 13 caracteres por linha;
                                        cada instante começa numa linha nova
```

Cada coluna usa `%13.6f`. Se os valores da coluna não couberem com um espaço separador, ela perde casas decimais: as tensões de centenas de kV, em V, saem em `%13.4f`, com resolução de 0,1 mV. Acima de 10¹⁰, a coluna sai em `%13.5E`. A função `plot.read_plt(caminho)` lê o formato de volta.

| Variável | Grandeza | Unidade |
|---|---|---|
| `v_<nó>` | tensão nodal | V |
| `i_<chave>_Fase_<f>` | corrente de chave, disjuntor ou falta | A |
| `i_<para-raios>` | corrente do para-raios | A |
| `E_<para-raios>`, `TOTAL_energia` | energia absorvida (e soma) | J |
| `<variável>_rms` | valor eficaz em janela móvel de um ciclo | V ou A |
| `flag_G` | 1 no passo em que G foi remontada | — |
| `fechado_<chave>_Fase_<f>` | 1 fechado, 0 aberto | — |
| `ativa_<falta>` | 1 com a falta aplicada | — |
| `trecho_<para-raios>` | trecho da curva V×I (0 = primeiro) | — |

A ordem padrão é: tensões, rms das tensões, correntes, rms das correntes, energias, `flag_G`, estados das chaves, faltas e trechos. As chaves `MEASURING` não geram colunas de estado. Com `save_every = 1`, o `.plt` fica grande: no IEEE14, com 0,8 s e 149 variáveis, tem cerca de 160 MB.

### 6.2 `.csv` e `.png`

| Arquivo | Conteúdo |
|---|---|
| `CSV/<caso>_fluxo_barras.csv` | `V_pico_V`, ângulo e pu de cada nó no regime permanente |
| `CSV/<caso>_fluxo_fontes.csv` | `P_W`, `Q_var` e `I_A_pico` de cada fonte |
| `CSV/<caso>_fluxo_linhas.csv` | potência nas duas pontas e perdas de cada linha (W, var) |
| `CSV/<caso>_fluxo_chaves.csv` | estado e corrente de pico de cada chave |
| `CSV/<caso>_resumo_tensoes.csv` | `V_max_V` e `V_max_pu` de cada nó, em ordem decrescente |
| `CSV/<caso>_resumo_para_raios.csv` | `I_max_A`, `energia_J` e iterações de cada fase de para-raios |
| `CSV/<caso>_comparacao.csv` | estatísticas da comparação ([seção 6.3](#63-comparação-com-o-atp)) |
| `PNG/<caso>_NN.png` | gráficos da etapa 6 ou do modo em lote |
| `PNG/<caso>_comp_NN.png` | gráficos da comparação, com até 4 pares por figura |

### 6.3 Comparação com o ATP

Na etapa 6, a opção **Comparar com resultado do ATP** segue estes passos:

1. Escolha a referência (`.plt` em `PLT/` ou `.csv` em `CSV/`) e a unidade das tensões.
2. Escolha os pares de variáveis. Os pares automáticos casam pelo nome (`v_<nó>`, `i_<chave>_Fase_<f>`…); também é possível montar um par à mão.
3. Escolha o tipo de gráfico (sobrepor, diferença ou os dois) e a janela de tempo.

A referência é interpolada na grade de tempo do OpenEMT. O `.csv` traz, para cada par, o máximo de cada lado, a maior diferença, a diferença rms e a maior diferença em % do pico da referência.

No modo em lote, a comparação vem do caso:

```json
"comparacao": {"arquivo": "Caso_1.plt", "v_unit": "V", "e_unit": "J",
               "variaveis": ["v_V06*", "i_DJ*"],
               "graficos": ["sobrepor", "diferenca"], "t_ini": 0.0, "t_fim": 0.3}
```

Só o nome do arquivo conta: um `.plt` é procurado em `PLT/` e um `.csv` em `CSV/`. No lugar de `"variaveis"`, `"pares": [["v_V06A", "ATP:v_V06A"], …]` define os pares um a um.

### 6.4 Debug

Com o modo debug (etapa 5 ou `--debug`), o programa grava estes arquivos em `debug/<caso>/`:

| Arquivo | Conteúdo |
|---|---|
| `G_inicial.csv` | matriz G em t = 0, rotulada pelos nós |
| `elementos_inicial.csv` | G_eq, I_hist e estado de cada elemento e fase em t = 0 |
| `log_G.csv` | **log de estados da G:** uma linha por posição alterada em cada mudança de G, com `t`, `passo`, `posicao (i, j)`, `no_i`, `no_j`, elementos, `G_anterior`, `G_novo`, `delta_G` e a descrição do evento. G é simétrica, então só entram as posições com i ≤ j. |
| `eventos_G.csv` | uma linha por evento e posição alterada, com o I_hist do elemento |
| `G_t<tempo>.csv` | retrato de G depois de cada evento (até 200) |
| `historicos.csv` | v, i, G_eq, I_hist e estado de cada elemento a cada `debug_every` passos |
| `debug.log` | dimensões de G, ajustes de tempo, eventos e avisos |
| `resumo.txt` | eventos por tipo, maior ΔG, estatísticas e tabelas finais |

---

## 7. Modelos de acompanhamento

A regra trapezoidal transforma cada ramo num equivalente de Norton: uma condutância `G_eq` em paralelo com uma fonte de corrente histórica `I_h`, que depende só de valores já calculados.

```
i_km(t) = G_eq · v_km(t) + I_h(t)          v_km = v_k − v_m
```

Na rede nodal, `G_eq` entra na matriz G e `I_h` entra como injeção (−I_h em k, +I_h em m). Os ramos são p×p (p fases), com acoplamento mútuo.

| Elemento | Classe | Condutância G_eq | Atualização do histórico |
|---|---|---|---|
| Resistor | `Resistor` | `R⁻¹` | — |
| RL série acoplado | `Inductor` | `(R + 2L/Δt)⁻¹` | `I_h(t+Δt) = G·[v(t) + (2L/Δt − R)·i(t)]` |
| Capacitor | `Capacitor` | `2C/Δt` | `I_h(t+Δt) = −G·v(t) − i(t)` |
| Transformador linear (caso) | `Transformer` | RL acoplado 6×6 | como o RL, com L₁, L₂ e M a partir de X e Im |
| Transformador do `.atp` | `SatTransformer` | `g·a·aᵀ`, com `g = (R_eq + 2L_eq/Δt)⁻¹` e `a = [1, −N₁/N₂]` | `I_h1(t+Δt) = g·[u + (2L_eq/Δt − R_eq)·i₁]`, com `u = aᵀ·v` |
| Chave, disjuntor, falta | `Switch`, `CircuitBreaker`, `Fault` | `1/R_on` (fechado) ou `1/R_off` (aberto) | — (muda G quando o estado muda) |
| Para-raios ZnO | `SurgeArrester` | inclinação `g_k` do trecho ativo | `i = g_k·v + sinal(v)·i_h,k` (fonte do trecho) |
| Linha de parâmetros distribuídos | `BergeronLine` | `T·diag(1/Z)·Tᵀ` em cada ponta, `Z = Z_c + R/4` | correntes de t − τ, por modo ([abaixo](#linha-bergeron)) |
| Fonte tipo 14 | `VoltageSource` | nó de tensão conhecida | `V_m·cos(ωt + φ)` entre T_start e T_stop |

### Linha Bergeron

A linha transposta é desacoplada em modos pela matriz real e ortogonal de Clarke `T` (`v_fase = T·v_modo`). Cada modo é uma linha sem perdas com Z_c = √(L'/C') e τ = ℓ·√(L'C'), com a resistência total R = R'ℓ concentrada em R/4 – R/2 – R/4. As fontes históricas de cada modo são:

```
Z = Z_c + R/4          h = (Z_c − R/4) / (Z_c + R/4)
I_k(t) = −(1+h)/2 · [v_m/Z + h·i_mk](t−τ) − (1−h)/2 · [v_k/Z + h·i_km](t−τ)
I_m(t) = −(1+h)/2 · [v_k/Z + h·i_km](t−τ) − (1−h)/2 · [v_m/Z + h·i_mk](t−τ)
```

Os valores em t − τ saem de um buffer circular com interpolação linear entre os dois passos vizinhos, porque τ não é múltiplo de Δt. É preciso τ ≥ Δt em todos os modos.

### Fonte com indutância acoplada

Um RL definido por sequência vira uma matriz de fase simétrica:

```
L_s = (L₀ + 2L₁)/3     L_m = (L₀ − L₁)/3     (o mesmo para R)
```

### Para-raios

A curva V×I é linear por trechos e simétrica, com o último trecho prolongado. No trecho k, `i = g_k·v + sinal(v)·i_h,k`. A condutância incremental `g_k` vai para G, e `sinal(v)·i_h,k` entra como fonte de corrente. A energia é integrada pela regra trapezoidal: `E += Δt/2·(p(t) + p(t−Δt))`.

---

## 8. Processos de cálculo

### 8.1 Base de tensão

A base é usada para pu e gráficos; é em kV de pico fase-terra. A ordem de escolha é:

1. `"V_base_kV"` do caso;
2. `"V_nom_ff_kV"` × √2/√3 ou `"V_nom_ft_kV"` × √2;
3. dedução pelo `.atp`: o maior enrolamento dos cards `TRANSFORMER`, aproximado à tensão padronizada mais próxima, quando a diferença é menor que 1%.

O cartão MISC não tem tensão e não serve para isso. No IEEE14, o enrolamento de 288,68 kV fase-terra equivale a 500,008 kV fase-fase; aproximado para 500 kV, dá 500·√(2/3) = 408,24829 kV.

### 8.2 Regime permanente (Alt. 1)

`fluxo_pot.solve_steady` monta a matriz de admitâncias Y em f0 com o estado inicial das chaves. As fontes de tensão são barras de tensão conhecida (K), e as linhas entram como π equivalente com correção hiperbólica:

```
Z_π = Z_c·sinh(γℓ)        Y_π/2 = tanh(γℓ/2) / Z_c        γ = √(z·y)
```

Esse π é exato em f0 para a linha de parâmetros distribuídos. A solução `Y_UU·V_U = I_U − Y_UK·E_K` dá os fasores, que inicializam:

- os históricos de cada elemento, com i e v em t = 0;
- o buffer das linhas em todo o intervalo [−τ, 0], com `v(t) = Re{V·e^{jωt}}`;
- a corrente "meio passo antes" das chaves, para detectar corretamente o primeiro zero.

Assim o transitório parte do regime, sem degrau.

### 8.3 Montagem e solução nodal

A cada passo, o sistema `G·v = I` é particionado entre nós incógnitos (U) e nós de fonte (K):

```
G_UU · v_U = I_U − G_UK · v_K
```

A terra é o índice −1: os vetores têm uma posição extra no fim, descartada na solução. `G_UU` é fatorada por LU (scipy) e só é refatorada quando G muda, isto é, quando uma chave ou falta muda de estado ou um para-raios muda de trecho. Na primeira montagem, a tela mostra o número de nós (internos, U e K), as dimensões de G, G_UU, G_UK, I e V, e a densidade de G_UU.

### 8.4 Laço no tempo

Para cada passo n, com t = n·Δt:

1. **Chaves.** Só as que têm comando pendente são testadas. Se algum polo muda, a chave recalcula G_eq, e G é remontada e refatorada (`flag_G = 1`).
2. **Históricos.** As fontes históricas das linhas são lidas do buffer em t − τ; as tensões das fontes, v_K(t), são calculadas.
3. **Solução.** O programa calcula `I = M·H` mais as fontes de corrente e resolve o sistema.
4. **Para-raios.** Se a solução levar algum para-raios a outro trecho (ou trocar o sinal num trecho acima do primeiro), o trecho é atualizado, G é remontada e o mesmo instante é resolvido de novo. O limite é de `maxit_pr` vezes; sem convergência, o programa avisa e segue.
5. **Atualização.** O programa calcula correntes, novos históricos, energia e corrente máxima dos para-raios, e grava o buffer das linhas.
6. **Gravação.** Uma linha de resultados é gravada a cada `save_every` passos.

Os passos 3 e 5 são vetorizados (`vector_net.py`): os elementos de mesma classe ficam em vetores globais, as tensões de todos os ramos saem de `vb = D·v` (D é a matriz de incidência) e as injeções de `I = M·H`. Isso dá o mesmo resultado que o cálculo elemento a elemento e é cerca de 5 vezes mais rápido no IEEE14.

### 8.5 Manobras: tempos e critério

**Ajuste ao passo.** Antes do laço, cada tempo de comando é levado ao múltiplo de Δt mais próximo (empate arredonda para cima), polo a polo. Tempos negativos (estado inicial) e depois de t_max ficam como estão. Os ajustes aparecem na tela e no `debug.log`, com a diferença em µs.

**Critério.** Chaves, disjuntores e faltas são chaves temporizadas, como no ATP:

| | Condição |
|---|---|
| Fechamento | por tempo: t ≥ T-cl |
| Abertura | t > T-op **e** (troca de sinal da corrente entre os dois últimos passos **ou** \|i\| < Imar) |

Imar é a primeira opção informada desta lista:

1. `"I_margin"` do disjuntor ou da falta;
2. `Ie` do card de chave;
3. `"I_margin_A"` do caso;
4. 0 A.

Uma abertura que não acontece até t_max é avisada ao fim. Cada polo tem os próprios tempos; não há dispersão sobre um tempo comum (`pole_delay_ms` é ignorado com aviso).

**Efeito das faltas em G.** Ao entrar, cada polo da falta soma `1/R_f` na diagonal do nó (falta à terra) ou entre os nós das fases (falta fase-fase). Ao sair, volta a `1/R_off`. Com `R_g`, a falta passa por um nó interno ligado à terra por `R_g`; na falta `ABC` sem terra, esse nó é aterrado por 1 MΩ.

### 8.6 Valores eficazes

`<var>_rms` é a raiz da média de x² numa janela móvel de um ciclo (1/(f0·Δt) amostras). No início, usa as amostras disponíveis.

---

## 9. Scripts

| Script | Função no programa | Principais funções e classes |
|---|---|---|
| `OpenEMT.py` | Programa principal: cria as pastas, mostra os menus, conduz as seis etapas, o lote pelo menu e o modo `--batch`. Decide onde cada arquivo é gravado. | `main`, `main_menu`, `run_pipeline`, `stage_files` … `stage_plot`, `stage_compare`, `stage_multi`, `run_batch`, `save_full_plt` |
| `interface.py` | Abertura, menus numerados (voltar, ajuda, sair), confirmação, leitura de números, barra de progresso e tabelas. | `menu_select`, `confirm_action`, `ask_float`, `print_process_bar`, `print_table`, `ExitProgram` |
| `help.py` | Textos de ajuda de cada etapa (tecla `?`). | `show_help` |
| `atpcard.py` | Leitura do `.atp` em colunas fixas, gravação dos cards em json, reconstrução e validação do `.atp`, leitura do caso. | `atp2card`, `json2card`, `validate_atp`, `load_case`, `register_card` |
| `convert_case.py` | Conversão de casos no formato legado. | `convert_case`, `is_legacy` |
| `model_emt.py` | Classes dos elementos (modelos de acompanhamento e admitâncias de regime), circuito, construção dos modelos a partir dos cards e do caso, base de tensão. | `Element` e subclasses, `Circuit`, `load_models`, `v_base_kV` |
| `mount_G.py` | Montagem da matriz G (transitório) ou Y (regime), partição U/K e fatoração LU. | `mount_G`, `partition`, `factor` |
| `fluxo_pot.py` | Regime permanente fasorial e relatório de barras, fontes, linhas e chaves. | `solve_steady`, `power_flow_report` |
| `transient.py` | Laço no tempo: eventos, solução, iteração dos para-raios, gravação dos resultados e resumo. | `run_transient`, `check_events`, `snap_switch_times`, `summarize` |
| `vector_net.py` | Versão vetorizada das injeções e atualizações de todos os elementos. | `VectorNet` |
| `debbug.py` | Registros do modo debug (G inicial, log da G, eventos, históricos, resumo). | `DebugLogger`, `NullLogger` |
| `plot.py` | Nomes e formato do `.plt`, rms, seleção de grandezas, gráficos, comparação com referência. | `save_plt`, `read_plt`, `add_rms`, `match_vars`, `suggest_plots`, `case_plots`, `plot_results`, `plot_channels`, `read_reference`, `auto_pairs`, `compare_stats`, `plot_compare` |
| `bibliografy.py` | Referências bibliográficas do menu. | `print_bibliography` |

---

## 10. Como estender

**Um tipo novo de card do `.atp`:**

1. Em `atpcard.py`, escreva `match`, `parse` e `write` e chame `register_card("nome", "BRANCH", match, parse, write)`. Os cards vão para `cards/<caso>/nome.json`, e a reconstrução e a validação passam a cobri-los.
2. Em `model_emt.py`, escreva o construtor com `@card_builder("nome")`. Se existir um `nome.json` sem construtor, `load_models` avisa.

**Uma classe nova de elemento:** basta herdar de `Element` e implementar `calc_companion`, `calc_values`, `admittance` e, se tiver histórico próprio, `stamp_I`. Uma classe que `vector_net.py` não conhece é calculada pelos próprios métodos, sem precisar mudar o laço.

---

## 11. Verificações feitas

- **Validação do `.atp`.** O `IEEE14.atp`, o `IEEE14mod.atp` e o exemplo foram reconstruídos a partir dos json e relidos, e todos os cards bateram.
- **Correção hiperbólica.** A relação V(L6)/V(LT1) do regime deu 1,0538703, igual a 1/cosh(γℓ) até a sétima casa.
- **Regime sem manobras (Alt. 1).** O laço manteve as tensões com erro máximo de 0,02% em relação aos fasores (0,015% no IEEE14).
- **Energização.** A sobretensão na ponta aberta caiu de 2,34 pu sem para-raios para 2,13 pu com para-raios. A corrente do para-raios no pico (212,8 A a 871,6 kV) confere com a curva.
- **Falta AG e religamento.** O disjuntor abriu polo a polo no zero de corrente, e a falta só se extinguiu no zero depois de `t_clear`. A sobretensão de religamento caiu de 3,75 pu para 2,34 pu com para-raios.
- **Transformador YNd1 500/138 kV.** A relação deu 0,2759 e a defasagem −30,0°.
- **IEEE14.atp + caso contra IEEE14mod.atp.** As formas de onda coincidem, com diferença máxima de 0,003 pu. Ela vem dos valores arredondados no `IEEE14mod` e das chaves de medição.
- **Vetorização.** No caso1 do IEEE14 (80 000 passos), o laço caiu de 53 s para 10 s. Nas 142 variáveis, a maior diferença foi de 1,2·10⁻⁵ % do pico, só arredondamento.
- **Python.** Os resultados foram idênticos no 3.10 e no 3.13.

---

## 12. Referências

A mesma lista aparece na opção **Bibliografia** do menu principal (`bibliografy.py`).

1. DOMMEL, H. W. *EMTP Theory Book*. 2. ed. Vancouver: Microtran Power System Analysis Corporation, 1992.
2. DOMMEL, H. W. Digital computer solution of electromagnetic transients in single- and multiphase networks. *IEEE Transactions on Power Apparatus and Systems*, v. PAS-88, n. 4, p. 388-399, 1969.
3. ZANETTA JR., L. C. *Transitórios Eletromagnéticos em Sistemas de Potência*. São Paulo: Edusp, 2003. (Coleção Acadêmica, 52). Base para os modelos de acompanhamento pela regra trapezoidal, as linhas por ondas trafegantes e transformação modal, e as manobras e sobretensões.
4. GOMES JR., S. *Modelagem e Métodos Numéricos para Análise Linear de Estabilidade Eletromecânica, Ressonância Subsíncrona, Transitórios Eletromagnéticos e Desempenho Harmônico de Sistemas de Potência*. 2002. x, 520 p. Tese (Doutorado em Engenharia Elétrica) – COPPE, Universidade Federal do Rio de Janeiro, Rio de Janeiro, 2002.
5. AZEVEDO, R. G. de. *Metodologia Fasorial para Simulação de Transitórios Eletromagnéticos de Manobra*. 2024. 340 f. Tese (Doutorado em Engenharia Elétrica e de Telecomunicações) – Escola de Engenharia, Universidade Federal Fluminense, Niterói, 2024. Orientador: Sergio Gomes Junior.
6. CANADIAN/AMERICAN EMTP USER GROUP. *ATP Rule Book*. Alternative Transients Program.
7. WATSON, N.; ARRILLAGA, J. *Power Systems Electromagnetic Transients Simulation*. London: IET, 2003.
8. MARTINEZ-VELASCO, J. A. (Ed.). *Power System Transients: Parameter Determination*. Boca Raton: CRC Press, 2010.
