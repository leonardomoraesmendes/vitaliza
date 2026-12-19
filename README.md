# Vitaliza: quem sai, em quem agir e quanto isso rende

Business case do Módulo 2 do MBA em IA e Dados para Negócios do Inteli, feito pelo Grupo 01. Com os dados de um app de treino por assinatura, o projeto mostra quem são os assinantes, quem tende a cancelar, em quem vale a pena agir e quanto essa ação rende.

## Comece por aqui

| Se você quer | Abra |
|---|---|
| Entender os achados em dez minutos | [Relatório executivo](saidas/executivo/Executivo_Vitaliza.pdf) |
| Ver a proposta ao Conselho | [Deck](saidas/deck/Deck_Vitaliza.pdf), também em [HTML com as notas de quem apresenta](saidas/deck/Deck_Vitaliza.html) |
| Refazer todos os números | [Reproduzir a entrega](#reproduzir-a-entrega) |
| Saber por que um dado foi tratado de certo jeito | [`decisoes.md`](decisoes.md) |

## O problema

A Vitaliza é um app brasileiro de treino, fictício, com modelo freemium: registrar treino é grátis e o Premium custa R$ 39,90 por mês ou R$ 299,90 por ano. Em 30/09/2026, a data de corte dos dados, tinha 64.948 contas e 14.753 assinantes pagantes.

A base cresceu, mas a perda também. O churn mensal, que divide as assinaturas perdidas no mês pelos pagantes do início do mês, foi de 5,6% em média em 2025 e de 6,6% de janeiro a setembro de 2026, com pico de 8,1% em abril. Num mercado em que chega cada vez menos gente nova aos apps de treino, crescer depende de manter quem já paga, e a empresa não sabe por que a perda subiu nem o que fazer a respeito.

O case pede respostas a quatro perguntas: **quem vai sair, em quem vale a pena agir, com qual mensagem e quanto isso rende.**

## O que encontramos

**A perda piorou cerca de um ponto e teve um pico.** O churn médio passou de 5,62% para 6,62% ao mês. O pior mês, abril de 2026, veio logo depois do reajuste do plano mensal, de R$ 34,90 para R$ 39,90. No mensal, 14,5% dos assinantes saíram em abril, contra 8,7% um ano antes. A coincidência é forte, mas não prova a causa.

**Os assinantes se dividem em quatro segmentos, definidos pelo uso e não pelo cadastro.** São os Distantes, que treinam pouco ou nada (18,9%); os Engajados em vídeo (29,2%); os Engajados ao ar livre (32,5%); e os Recém-chegados (19,4%). Os Distantes concentram a saída: em setembro, 10,4% deles cancelaram, o dobro da média, e 57,5% estavam com a renovação desligada. Os dois grupos engajados respondem por 64% da contribuição mensal.

**Prever quem sai já funciona; saber o que faz a pessoa ficar, ainda não.** Uma regressão logística identificou 1.046 das 1.469 saídas dos 60 dias seguintes a 01/08/2026, com 2.640 alertas (AUC de 0,91). Mas, na campanha de agosto, o grupo que recebeu o desafio de treino não saiu menos que o grupo de controle de forma distinguível (5,15% contra 5,45% em 30 dias).

**A proposta começa pela prevenção barata e mede o efeito antes de ampliar.** A carteira foi dividida em cinco grupos de risco, cada um com uma ação, e toda ação com contato é testada contra um grupo de controle. A primeira rodada custa R$ 4.721 e se paga em sete meses se o ganho observado em agosto se repetir, o que ainda é hipótese.

Os números completos, com gráficos e ressalvas, estão no [executivo](saidas/executivo/Executivo_Vitaliza.pdf).

## As perguntas do case e onde estão as respostas

O enunciado desdobra as quatro perguntas em oito objetivos. A coluna "Situação" diz até onde o grupo chegou em cada um.

| # | Pergunta | Técnica | Situação | Onde |
|---|---|---|---|---|
| 1 | Quantos assinantes há e quanto se perde por mês, por plano e por canal? | Análise descritiva, qualidade de dados, reconstrução da situação por eventos | Respondida | Executivo, seção 1; [notebook 01](notebooks/01_pagantes_ativos.ipynb) |
| 2 | Por que o churn subiu em 2026? | Análise exploratória e diagnóstica | Parcial: associações com o uso e com o reajuste, sem causa comprovada | Executivo, seção 1; deck, slide 1 |
| 3 | Quem são os assinantes? | Clusterização (K-means, k = 4) | Respondida | Executivo, seções 2 e 3; [método](docs/entregas/clusterizacao_s5.md); [notebook 08](notebooks/08_clusterizacao.ipynb) |
| 4 | Quem vai sair nos 60 dias seguintes? | Classificação supervisionada com validação temporal | Respondida | Executivo, seção 4; [guia da S10](docs/entregas/entrega_s10.md); [notebook 09](notebooks/09_entrega_s10.ipynb) |
| 5 | Texto e imagem melhoram a previsão o bastante para pagar o custo? | Extração com IA generativa e contagem de pixels | Não feita: o texto do cadastro foi classificado por regras, só para descrever os segmentos, e os heatmaps não foram usados | [Personas](docs/entregas/personas_s5.md) |
| 6 | Quem contatar, com qual oferta, e quem deixar quieto? | Uplift a partir do experimento de 10/08/2026 | Parcial: efeito médio da campanha por grupo, sem modelo de uplift por pessoa | Executivo, seções 5 e 6; deck, slides 3 e 4 |
| 7 | Quanto a ação rende em reais? | Avaliação por lucro, com as premissas do enunciado | Respondida como cenário | Executivo, seção 5; deck, slide 5 |
| 8 | O que dizer a cada pessoa? | Geração de mensagens com IA generativa | Parcial: o app gera um rascunho para o desafio de treino; a qualidade do texto não foi avaliada | [Anexo B](docs/entregas/anexo_b_ia_s10.md); [app](app/) |

O enunciado completo está em [`docs/enunciado.md`](docs/enunciado.md); em caso de dúvida, vale o [PDF oficial](docs/Vitaliza%20-%20Enunciado%20do%20case.pdf).

## Dados

Os dados não estão no repositório: `dados/` é ignorado pelo Git, porque o repositório é público. Depois de clonar:

1. Baixe o data room do case: 12 arquivos e dois zips de heatmaps.
2. Coloque os 12 arquivos em `dados/brutos/`.
3. Extraia os zips em `dados/brutos/heatmaps_90d/`, que deve ficar com `2026-07-31/` (12.426 PNGs) e `2026-09-30/` (13.047 PNGs). A reprodução usa só os arquivos tabulares e funciona sem os heatmaps.
4. Proteja a pasta contra escrita acidental. No macOS e no Linux: `chmod -R a-w dados/brutos`. No Windows (PowerShell): `attrib +R dados\brutos\* /S`; ali a trava protege os arquivos, mas não impede criar arquivo novo na pasta.

O bruto nunca é editado. Toda limpeza gera um arquivo novo em `dados/processados/`, por código versionado, e cada decisão de tratamento fica registrada em [`decisoes.md`](decisoes.md).

| Arquivo | Forma | Uma linha por | Linhas |
|---|---|---|---|
| `usuarios.csv` | Tabela | conta | 64.948 |
| `assinaturas.csv` | Tabela | assinatura (retrato de 01/10/2026) | 32.643 |
| `amizades.csv` | Tabela | relação de seguir | 113.480 |
| `campanha_ago26.csv` | Tabela | assinante sorteado | 14.120 |
| `eventos_assinatura.csv` | Log | evento | 275.565 |
| `pagamentos.csv` | Log | cobrança | 165.548 |
| `uso_mensal.csv` | Log | usuário e mês | 591.662 |
| `atividades.parquet` | Log | treino | 1.254.475 |
| `onboarding.csv` | Texto | conta | 63.929 |
| `pesquisa_saida.csv` | Texto | resposta | 643 |
| `feed_posts.csv` | Texto | post | 119.309 |
| `tickets_suporte.csv` | Texto | chamado | 4.422 |
| `heatmaps_90d/` | Imagem | assinante e data | 12.426 + 13.047 |

O significado de cada coluna está no [dicionário de dados](docs/dicionario_dados.md).

## Reproduzir a entrega

### Ambiente

Python de 3.12 a 3.14; a versão de referência está em `.python-version`. Crie o ambiente virtual uma vez, na raiz do repositório, e ative-o em cada terminal novo:

| | macOS e Linux | Windows (PowerShell) |
|---|---|---|
| Criar | `python3 -m venv .venv` | `py -m venv .venv` |
| Ativar | `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |

Se o PowerShell recusar a ativação, rode uma vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. Com o ambiente ativado, os comandos são iguais em todos os sistemas.

### Sequência

Na raiz do repositório, com o ambiente ativado e os dados em `dados/brutos/`, rode nesta ordem, porque cada passo lê o que o anterior grava:

```bash
python -m pip install -r requirements.txt
python src/reproduzir_entrega_s10.py
python src/churn_valor_segmentos_s10.py
python src/pendencias_qualidade_s5.py
python src/retorno_grupos_s5.py
python src/executivo.py
python src/deck.py
```

Rode a instalação mesmo num ambiente que já existia: quando o `requirements.txt` ganha um pacote, os testes do primeiro passo falham sem ele. A sequência inteira leva cerca de dois minutos, quase todos no primeiro passo.

| Passo | O que faz | Onde grava |
|---|---|---|
| `reproduzir_entrega_s10.py` | Refaz as frentes da S5, roda os testes e gera a análise e os documentos da S10 | `dados/processados/`, `dados/saidas/`, `saidas/s5/`, `saidas/s10/` |
| `churn_valor_segmentos_s10.py` | Churn, contribuição e renovação por segmento | `dados/saidas/s5_churn_valor/` |
| `pendencias_qualidade_s5.py` | As três dúvidas de qualidade que ficaram em aberto | `dados/processados/s5_pendencias/` |
| `retorno_grupos_s5.py` | Grupos de risco, custo e retorno das ações | `saidas/s5/retorno_grupos/` |
| `executivo.py` | Relatório executivo, em Markdown e PDF, com os gráficos | `saidas/executivo/` |
| `deck.py` | Deck, em Markdown, HTML e PDF, com os gráficos | `saidas/deck/` |

### Como saber que deu certo

O executivo e o deck são gerados a partir dos dados, sem número digitado no texto. Se a reprodução bateu, este comando não mostra nenhuma diferença:

```bash
git diff --stat saidas/executivo/Executivo_Vitaliza.md saidas/deck/Deck_Vitaliza.md
```

Outros arquivos versionados de `saidas/` podem aparecer como modificados por metadado de PDF ou por diferença na sétima casa decimal. Isso não muda nenhum resultado, e `git restore saidas/` os devolve ao estado do repositório.

### O app

Depois da reprodução, `python app/app_vitaliza.py` abre uma interface local: consulta um assinante, mostra o risco, o grupo de risco e a oferta prevista para ele, e gera um rascunho de mensagem com IA generativa. Para testar sem os dados, com perfis inventados, use `python app/app_vitaliza.py --demo-sintetica`.

A geração de mensagens precisa de uma API de chat. O app usa `VITALIZA_LLM_URL` e `VITALIZA_LLM_MODELO`, se estiverem definidas; senão, `GEMINI_API_KEY` ou `OPENAI_API_KEY`. O texto gerado é só um rascunho: a decisão de contato e o envio ficam com uma pessoa. Detalhes no [guia da S10](docs/entregas/entrega_s10.md).

## Estrutura

```
vitaliza-grupo-01/
├── AGENTS.md           regras do projeto para pessoas e agentes de IA
├── CLAUDE.md           aponta para AGENTS.md
├── decisoes.md         registro de decisões de tratamento e premissas
├── docs/               enunciado e dicionário de dados (PDF oficial + .md para agentes)
├── dados/              fora do repositório (ver abaixo)
│   ├── brutos/         só leitura: 12 arquivos + heatmaps_90d/
│   └── processados/    tabelas intermediárias geradas por código
├── notebooks/          exploração e análises
├── src/                código reutilizável
└── saidas/             gráficos, tabelas e apresentações
```

**Regra central: o bruto nunca é editado.** `dados/brutos/` é somente leitura no sistema de arquivos. Toda limpeza gera um arquivo novo em `dados/processados/`, por código versionado, e toda decisão vai para `decisoes.md`.

## Entregas

| Notebook | Pergunta | Resultado |
|---|---|---|
| [`01_pagantes_ativos`](notebooks/01_pagantes_ativos.ipynb) | Pagantes ativos no corte | 14.753 (bate com o enunciado) |
| [`02_qualidade_onboarding`](notebooks/02_qualidade_onboarding.ipynb) | Completude do `onboarding.csv` | ~30% sem objetivo na prática (8,6% nulo + 21,5% sem conteúdo) |
| [`03_qualidade_atividades`](notebooks/03_qualidade_atividades.ipynb) | Validade de distância e duração em `atividades.parquet` | 999 distâncias impossíveis pelo ritmo; 3.649 durações zero |
| [`04_consistencia_atividades`](notebooks/04_consistencia_atividades.ipynb) | `tipo` em português e inglês | 11 valores → 7 tipos; inglês só no app, desde 15/04/2026 |
| [`05_temporalidade_uso_mensal`](notebooks/05_temporalidade_uso_mensal.ipynb) | Mês sem treino em 2025 × 2026 | Ausente em 2025, zero em 2026: média cai de 265 para 118 min só pela mudança de registro |
| [`06_unicidade_atividades`](notebooks/06_unicidade_atividades.ipynb) | Treinos que chegam pelo app e pelo relógio | 9.383 pares (5.199 garmin + 4.184 apple_health), só visíveis com o fuso do garmin corrigido |

## Contribuição de John — Semana 5

Após gerar as saídas localmente, a preparação e o diagnóstico estarão em `dados/saidas/s5_john/sintese_para_relatorio.md`, com método completo em `dados/saidas/s5_john/diagnostico.md`. Esses arquivos não são versionados.
O ponto de entrada para estudo é [`notebooks/07_preparacao_diagnostico_john.ipynb`](notebooks/07_preparacao_diagnostico_john.ipynb).

Para reproduzir, na raiz: `python src/preparar_diagnostico_s5.py`.
Verificação das regras: `python -m unittest discover -s tests -v`.

- `dados/processados/s5_john/base_clusterizacao.csv`: 14.753 pagantes, chave `user_id` e variáveis candidatas; tratar ausências e selecionar/padronizar variáveis antes do agrupamento.
- `dados/processados/s5_john/base_assinantes_corte.csv`: contexto complementar, valores descritivos e alertas de conciliação.
- `dados/processados/s5_john/painel_churn_mensal.parquet`: exposições históricas, uso anterior e desfecho dentro da cobertura; não concatenar como se cada linha fosse uma pessoa distinta.
- `dados/saidas/s5_john/`: tabelas agregadas, quatro gráficos e dicionário das variáveis. Assim como os arquivos individuais, essas saídas são ignoradas no Git.

Os resultados não incluem clusters, previsão futura, uplift ou ROI. O PDF de leitura, quando exportado, acompanha a síntese e não substitui as tabelas e o método.

## Valor e priorização, responsabilidade transferida para John

Em 03/11/2026, John informou a saída de Marcela do curso e assumiu sua entrega. Os encaminhamentos da S5 associavam essa frente a valor e priorização. O escopo adotado cobre contribuição por plano/canal, custos e limites do CRM, cenários de equilíbrio e critérios para integrar os clusters. Não foi localizada uma rubrica original mais detalhada dessa frente.

**Status em 03/11/2026:** preparação da frente financeira concluída por John, com 16 testes aprovados e três conferências diretas de pagamentos. [Escopo, responsabilidades e instruções para o grupo](docs/entregas/valor_priorizacao_s5.md).

Reprodução, após a preparação da base: `python src/valor_priorizacao_s5.py`. Leitura: `dados/saidas/s5_valor_priorizacao/John_Valor_Priorizacao_S5.md`; integração ao texto coletivo: `sintese_para_relatorio.md` na mesma pasta. O PDF sai com `python src/exportar_valor_s5.py`, também chamado pela reprodução completa.

Bases individuais, relatórios, auditoria e tabelas permanecem em `dados/`, ignorado no Git, conforme a revisão do grupo no PR #4. O GitHub concentra código, decisões, instruções e o registro da transferência de responsabilidade. Os cenários distinguem contribuição equivalente da carteira de valor incremental de uma intervenção. A integração descritiva dos segmentos e personas está disponível no complemento abaixo; efeito das ações, elegibilidade e priorização individual permanecem necessários para consolidar a decisão de retenção.

## Personas de Kiril — revisão para o grupo

[Personas revisadas](docs/entregas/personas_s5.md), com autoria de Kiril preservada,
e [conferência técnica](docs/entregas/conferencia_personas_kiril_s5.md), preparada a pedido de John.
As 1.836 comparações das mesmas 108 pessoas foram reproduzidas dentro das tolerâncias;
as hipóteses de ação e a classificação temática continuam sujeitas à revisão do grupo.
A reprodução fixa o commit de clusterização de Leonardo do PR #5, ainda em revisão.
Código e instruções públicos; PDFs originais, identificadores e evidências individuais permanecem em `dados/`, fora do Git.
[Revisão de qualidade e entropia editorial](docs/entregas/revisao_qualidade_personas_kiril_s5.md).

**Complemento de 07/11:** [compatibilidade e entregas dependentes](docs/entregas/integracao_personas_s5.md).
Após executar a revisão e a frente financeira, `python src/complementar_entregas_personas_s5.py`
liga os 14.753 pagantes às personas em uma base separada, concilia a contribuição econômica e
acrescenta o contexto às sínteses financeira e diagnóstica. Os resultados detalhados ficam em
`dados/saidas/s5_integracao_personas/`; sete novos testes verificam a integração, totalizando 28.
Briefings de mensagem são rascunhos condicionais, sem decisão de contato ou envio.

## Clusterização de Leonardo — Semana 5

Os 14.753 pagantes no corte se dividem em quatro segmentos de comportamento: Distantes (18,9%), Engajados em casa (29,2%), Engajados ao ar livre (32,5%) e Recém-chegados (19,4%). Os nomes são provisórios; as personas são da frente de Kiril. Um dado que não entrou no agrupamento valida o resultado: 57,5% dos Distantes já desligaram a renovação, contra 3% a 8% nos demais segmentos. [Método, tabela comparativa e limitações](docs/entregas/clusterizacao_s5.md); roteiro de estudo em [`notebooks/08_clusterizacao.ipynb`](notebooks/08_clusterizacao.ipynb).

Para reproduzir, depois da preparação de John: `python src/clusterizacao_s5.py --k 4`. A atribuição `user_id` → segmento fica em `dados/processados/s5_leo/segmentos.csv`, fora do Git.

## Checagens de Claudinne — Semana 5

A entrega de Claudinne recebeu revisão técnica: regras e fórmulas das bases derivadas conferidas, com 14.753 pagantes preservados e alertas separados de erros comprovados. [Método, resultados e ajustes da revisão](docs/entregas/qualidade_metodologia_s5.md). Após a preparação de John: `python src/checagens_qualidade_s5.py`. Flags individuais e resumo ficam em `dados/processados/s5_claudinne/`, fora do Git. A versão revisada permanece sujeita à revisão autoral e do grupo.

## Pacote coletivo da Semana 5

[Entrega coletiva e reprodução](docs/entregas/entrega_coletiva_s5.md): apresentação executiva de três slides, relatório de cinco páginas e quatro cartões de persona em `saidas/s5/`. Revisão técnica integrada por delegação de John, com autoria das frentes preservada. A reprodução completa usa `python src/reproduzir_entrega_s5.py`. [Validação e limites](docs/entregas/revisao_final_s5.md). Preparado para o GitHub; não submetido à plataforma do curso.
