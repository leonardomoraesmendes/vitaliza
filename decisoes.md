# Registro de decisões

Todo problema de qualidade ou regra de cálculo entra na tabela: uma linha por decisão. A coluna **Dimensão** usa as cinco dimensões do `AGENTS.md` (Completude, Validade, Consistência, Unicidade, Temporalidade) ou **Regra** para regras de negócio. Quando a decisão precisar de explicação, detalhe na seção abaixo da tabela.

| Data | Arquivo | Dimensão | Problema | Decisão | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-12-19 | documentos e notebook 08 | Regra | `user_id` citados em documentos de um repositório público (#70) | Citar o assinante por código (C01 a C14); a tabela que liga código a `user_id` fica em `dados/processados/codigos_conferencia.csv`, fora do Git. No notebook 08, a amostra passa a ser escolhida por regra | Um código por assinante citado; no notebook, o primeiro assinante de cada segmento pela ordem do `user_id`, entre quem tem treino do garmin (exercita a correção de fuso) | 14 assinantes citados; 4 no notebook 08 | Leonardo |
| 2026-12-19 | `saidas/deck/ROI_Vitaliza.xlsx` (aba "LTV em risco") | Regra | A planilha multiplicava médias por grupo e usava só o churn médio; o grupo em risco é todo mensal, que sai mais que a média (#70) | Somar pessoa a pessoa: contribuição ÷ churn mensal do plano em 2026 × chance de saída em 60 dias. A leitura com o churn médio aparece ao lado. Esta regra substitui a fórmula da issue (contribuição ÷ churn médio, sem a chance de saída) e é o número do deck, do executivo e do plano: R$ 431 mil nos três grupos com contato, R$ 111 mil no em risco (proposta do Kiril, aprovada pelo Leonardo em 19/12) | Churn de janeiro a setembro, saídas ÷ expostos: anual 3,32%, mensal 10,86%. O resultado é a perda esperada, não receita garantida | 14.753 pagantes em 30/09 | Kiril + Claude |
| 2026-12-16 | `eventos_assinatura.csv` × `assinaturas.csv` | Temporalidade | O modelo não usava a renovação automática, e a coluna do retrato de 01/10 revelaria o futuro (#50) | Reconstruir a situação pelos eventos anteriores a cada data de previsão | Desde o início do período vigente: último evento `renovacao_automatica_desligada` ou `cancelamento_web` = desligada | 2.255 pagantes desligados em 30/09 (o retrato mostra 2.250; 5 divergências já registradas). Em 232 o último evento é `cancelamento_web`, todos com o desligamento registrado antes | Kiril + Claude |
| 2026-12-16 | `eventos_assinatura.csv` | Completude | Assinaturas anteriores a 07/2024 sem nenhum evento de renovação não têm estado inicial (#50) | Contar como "renova" no modelo e nos grupos de risco. Completa a linha de 27/10 (eventos × retrato), em que o estado inicial fica marcado como não informado | Nenhum evento de renovação no período vigente | 1.112 pagantes, todos com a renovação ligada no retrato | Kiril + Claude |
| 2026-12-16 | `uso_mensal.csv` | Completude | Assinante sem linha no mês anterior à data de previsão (#50) | Tratar como sem treino (zero) | Ausência de `user_id` × `mes` | 113 dos 722 do grupo "Não acordar" em 09/2026 | Kiril + Claude |
| 2026-12-15 | Painel mensal × treinos, posts e seguidores | Temporalidade | O segmento do corte depende de setembro e omite pagantes que saíram | Recalcular os oito atributos e ajustar o K-means na coorte de 01/09 (#27) | Usar comportamento anterior a 01/09 em Brasília. Converter horário Garmin antes do corte e procurar duplicatas só no período disponível. Contar expirações depois do agrupamento | 14.319 pagantes; 130.852 treinos fora do corte, 6.337 cópias e 2.408 durações inválidas excluídas em etapas sucessivas | John + Codex |
| 2026-12-15 | Recência, intensidade e modalidade históricas | Completude | Sem treino na janela, intensidade e proporção de vídeo ficam indefinidas; sem treino observado desde janeiro, a recência exata é desconhecida | Usar as medianas da coorte inicial para intensidade e vídeo ausentes e o limite de 243 dias para recência sem treino observado (#27) | Cobertura de 01/01 a 31/08; valores recalculados antes da transformação e escala | 791 sem treino em 90 dias; 235 sem treino observado em 2026 até 31/08 | John + Codex |
| 2026-10-22 | `pagamentos.csv` | Validade | `valor` em dois formatos: `34.90` e `"R$ 34,90"` | Converter para número | Remover `R$ `, trocar vírgula por ponto | 19.750 | Leo + Claude |
| 2026-10-22 | `pagamentos.csv` | Temporalidade | `data_hora` mistura UTC (lojas) e horário de Brasília (site) | Converter tudo para Brasília antes de agrupar por mês | Sufixo `Z` = UTC → −3h; sem sufixo = já em Brasília | 112.126 em UTC; 53.422 em Brasília | Leo + Claude |
| 2026-10-22 | `pagamentos.csv` | Unicidade | Cobranças aprovadas duplicadas | Manter uma | Mesmo `user_id` + `data_hora` exata + `valor`, ambas `aprovado` | 1.941 na base (93 em set/26) | Leo + Claude |
| 2026-10-22 | `pagamentos.csv` | Regra | Faturamento somava todos os status | Faturamento usa só `aprovado`; líquido desconta taxas de canal | Ver [Faturamento mensal](#faturamento-mensal) | — | Leo + Claude |
| 2026-10-22 | `pagamentos.csv` | Consistência | Estorno `p_0160370` de R$ 299,90 sobre cobrança de R$ 239,90 | Marcar; não corrigir | Estorno maior que a cobrança original | 1 | Leo + Claude |
| 2026-12-13 | `assinaturas.csv` × `pagamentos.csv` | Consistência | 292 chargebacks em assinaturas × 296 em pagamentos | **Proposta (#19):** a contagem de chargebacks é 296 (pagamentos e eventos concordam); as 4 assinaturas sem `motivo_fim = chargeback` continuam pagantes. Hipótese, não comprovada: chargeback no mesmo dia de uma cobrança aprovada fora do ciclo (10 a 22 dias depois do início), sem encerrar a assinatura; os dados não dizem qual cobrança foi contestada | Chargeback em `pagamentos.csv` cujo `user_id` não tem assinatura com `motivo_fim = chargeback` | 4 (R$ 419,60 em chargebacks). Alternativa de encerrar os 4: pagantes 14.753 → 14.749, faturamento histórico inalterado | Claudinne + Claude |
| 2026-10-22 | `usuarios.csv` | Validade | E-mails com maiúsculas ou espaços | Normalizar com `strip().lower()` antes de comparar | E-mail ≠ e-mail normalizado | 959 | Leo + Claude |
| 2026-10-22 | `usuarios.csv` × `assinaturas.csv` | Validade | Contas de teste; `plano_atual = cortesia` e `canal_cobranca = interno` não existem no dicionário | Excluir de toda contagem de assinantes | E-mail `@vitaliza.com.br` | 60 | Leo + Claude |
| 2026-12-13 | `assinaturas.csv` × `usuarios.csv` | Consistência | Assinatura com `inicio` anterior a `data_cadastro` | **Proposta (#19):** causa comprovada: são contas de teste. As 60 assinaturas de cortesia (`s_t000` a `s_t059`, canal `interno`) têm o mesmo início, 10/01/2025; 42 contas foram cadastradas depois disso. Já saem pelo filtro de e-mail; nenhum tratamento adicional | `inicio < data(data_cadastro)` | 42, todas de teste. Efeito: 0 pagantes e R$ 0 (sem pagamentos nem eventos) | Claudinne + Claude |
| 2026-10-22 | `onboarding.csv` | Completude | `objetivo_texto` e `como_conheceu` vazios | Manter nulo: o dicionário marca como opcionais | Nulo | 5.467 (8,6%) e 4.586 (7,2%) | Leo + Claude |
| 2026-10-22 | `onboarding.csv` | Completude | Respostas preenchidas sem conteúdo (`nada`, `😂`, `.`, `x`, `sla`, `kkkk`, `asdf`, `ok`, `-`, `nao sei`) | Marcar como **sem conteúdo**, separado de nulo; não apagar | Texto normalizado na lista | 13.768 em `objetivo_texto`; 11.515 em `como_conheceu` | Leo + Claude |
| 2026-10-22 | `onboarding.csv` | Completude | `nivel` e `dias_por_semana` vazios, sem o dicionário dizer que são opcionais | Marcar como "não informado"; não imputar | Nulo | 4.513 (7,1%) e 6.368 (10,0%) | Leo + Claude |
| 2026-10-22 | `onboarding.csv` | Validade | `dias_por_semana` em texto livre: `3`, `3x`, `3 vezes` | **Pendente:** extrair o número | Valor não numérico | 24.034 | — |
| 2026-10-22 | `atividades.parquet` | Validade | Distância incompatível com o próprio treino (até 10.012 km num pedal de 160 min) | Marcar como distância inválida; quando precisar, usar a distância implícita `duracao_min / ritmo_min_km` | \|distância ÷ (duração ÷ ritmo) − 1\| > 10%. Substitui o corte fixo de 200 km | 999 (948 acima de 200 km + 51 abaixo) | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Validade | Duração zero | Marcar como duração inválida; não usar em médias de duração | `duracao_min == 0` (nenhuma negativa) | 3.649 (1.991 com distância preenchida) | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Consistência | `tipo` em dois idiomas: 11 valores para 7 tipos. Todo o inglês vem do `app`, a partir de 15/04/2026 | Padronizar em português antes de contar por tipo (mapa proposto, ainda não aplicado) | `run`→`corrida`, `walk`→`caminhada`, `strength`→`forca`, `ride`→`pedal` | 376.930 (30%): 162.108 + 88.509 + 85.548 + 40.765 | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Completude | Treinos sem distância | Não é erro: manter nulo | Vídeo (sem percurso) ou ar livre com `gps_ok = False` | 574.835 (567.511 vídeo + 7.324 GPS falho) | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Consistência | `gps_ok = True` em todos os treinos em vídeo; ar livre com GPS falho tem distância mas não ritmo | Não interpretar `gps_ok` como "tinha GPS" | Cruzamento `tipo` × `gps_ok` | 567.511 vídeo; 7.455 sem ritmo | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Unicidade | O mesmo treino chega duas vezes: pelo relógio e como cópia no `app` | Proposta (não aplicada): manter o registro do relógio, descartar a cópia do app | Mesma conta, tipo e duração; início a até 5 min, com o `inicio` do garmin corrigido de UTC (−3h) | 9.383 pares: 5.199 garmin + 4.184 apple_health | Leo + Claude |
| 2026-10-22 | `atividades.parquet` | Temporalidade | `inicio` sem sufixo de fuso; garmin grava em UTC, app e apple_health em Brasília | Fuso por `origem`: garmin −3h | Testado nos dados: pares com o garmin a exatamente +3h; apple_health a 0h | 207.954 treinos do garmin | Leo + Claude |
| 2026-10-22 | `uso_mensal.csv` | Temporalidade | Mês sem treino muda de forma na virada: linha ausente em 2025, linha com zero em 2026. Média do arquivo cai de 265 para 118 min sem mudança de comportamento | Comparar médias entre anos só com `minutos > 0`; ao montar variáveis por usuário e mês, linha ausente em 2025 vale zero | `minutos == 0`; ausência de `user_id` × `mes` em 2025 | 303.735 linhas zeradas (todas em 2026) | Leo + Claude |
| 2026-10-22 | `uso_mensal.csv` | Temporalidade | Linhas zeradas com `sessoes_app > 0` (abriu o app sem treinar) só existem a partir de 2026 | Usar como variável só em janelas de 2026; não reconstruível para 2025 | `minutos == 0` e `sessoes_app > 0` | 262.242 (86% das zeradas) | Leo + Claude |
| 2026-10-22 | `heatmaps_90d/` | — | Imagens entregues em zip | Extrair em `2026-07-31/` e `2026-09-30/`; remover zips e `__MACOSX` | Contagem igual ao dicionário | 12.426 + 13.047 imagens | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Consistência | Seis variáveis de volume (treinos, minutos, dias ativos; 30d e 90d) medem o mesmo fato | Só a frequência (dias ativos) entra no agrupamento; `seguindo` sai por repetir `seguidores` | Spearman 0,80–0,99 entre as de volume; 0,79 entre seguidores e seguindo. Evidência: `saidas/s10/anexos/exploracao/correlacoes_candidatas.csv` e `redundancias.csv` | 6 variáveis → 1; 2 → 1 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Validade | `tickets_90d` quase constante: padronizada, criaria um cluster por efeito de escala | Fora do agrupamento; só descreve os segmentos | 96,1% com zero; um chamado fica a 4,7 desvios-padrão; Spearman máximo de 0,08 com as oito variáveis; incluída como nona variável, o K-means (k = 4) gasta um grupo só com quem abriu chamado (579 pessoas, 100% com chamado) e o ARI com os segmentos atuais cai para 0,43. Evidência: `saidas/s10/anexos/exploracao/chamados_evidencia.csv` e seção "Chamados" de `Exploracao_visual.html` | 14.753 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Temporalidade | Contas com menos de 90 dias não tiveram a janela inteira; pareciam pouco ativas por construção | Frequência e posts como taxa: ÷ min(90, cadastro + 1). Denominador é o cadastro, pois o treino é grátis antes da assinatura | 206 com mais dias ativos que dias de assinatura; 0 acima de cadastro + 1. Na contagem bruta, as contas novas parecem menos ativas (mediana 13 × 22 dias); na taxa, mais (0,32 × 0,24). Evidência: gráficos de `taxa_dias_ativos_90d` e `posts_por_90d` em `Exploracao_visual.html`; `saidas/s10/anexos/exploracao/tratamentos_evidencia.csv` | 2.784 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Temporalidade | Tendência (30d × 30d anteriores) sai positiva por construção quando a janela anterior está incompleta | Tendência neutra (0) para contas com menos de 60 dias | `tempo_cadastro_dias + 1 < 60`. Positivas: 88% das incompletas × 43% das demais. Evidência: gráfico de `variacao_treinos_30d` em `Exploracao_visual.html`; `saidas/s10/anexos/exploracao/tratamentos_evidencia.csv` | 1.938 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Completude | Recência ausente para quem não treinou em 2026 | Preencher com 273 dias, limite inferior (sem treino desde 01/01) | Ausências = exatamente os 177 com `sem_treino_observado_2026 = 1`. Evidência: gráfico de `recencia_dias` em `Exploracao_visual.html` | 177 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Completude | Proporção de vídeo e minutos por treino indefinidos sem treino em 90 dias (divisão por zero) | Mediana (valor neutro): a ausência não puxa a pessoa para nenhuma modalidade | Ausências = exatamente os 759 com `treinos_90d = 0`. Evidência: gráficos de `min_por_treino_90d` e `proporcao_video_90d` em `Exploracao_visual.html` | 759 | Leo + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Regra | Escala decide quais grupos aparecem | `log1p` nas de cauda longa; corte nos percentis 1 e 99; padronização. K-means k = 4 | Assimetria antes → depois do `log1p`: minutos por treino 8,8 → 2,3; recência 4,4 → 1,1; posts 1,9 → 0,0; seguidores 1,1 → −0,1; tempo de assinatura 2,1 → −0,9. Corte alcança de 0 (proporção de vídeo) a 296 pessoas (minutos por treino) por variável. Evidência: um gráfico por variável em `Exploracao_visual.html`; `saidas/s10/anexos/exploracao/tratamentos_evidencia.csv`. Ver [Clusterização](#clusterização-s5) | 14.753 (nenhuma removida) | Leo + Claude |
| 2026-12-14 | `atividades.parquet` (`inicio`) | Regra | Retratos dos segmentos: em que período do dia cada pessoa treina | Manhã (5h–9h59), almoço (11h–13h59) e fim do dia (17h–21h59); vale o período mais frequente da pessoa em 90 dias, com empate à parte | Horário de início. Os treinos dos pagantes começam em três blocos (5h–9h, 11h–13h e 17h–21h) e os cortes ficam nos intervalos vazios | 368.746 treinos de 13.994 pessoas | Kiril + Claude |

---

## Revisão das personas de Kiril (07/11/2026, proposta por PR)

Autoria de personas e conferências originais: Kiril + Claude. Nova reprodução e revisão técnica:
John (apoio de Codex). Estas linhas registram o que foi verificado e o tratamento editorial
proposto; não declaram aprovação autoral ou do grupo. Nenhum bruto foi alterado.

| Data | Arquivo | Dimensão | Problema | Decisão proposta / observação confirmada | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-11-07 | sumários de conferência | Regra | Limites de erro populacional sem inferência compatível com a seleção | Remover 25%/3% e declarar concordância apenas nos casos examinados | Mesmas amostras dos PDFs; não tratar métricas por pessoa como observações independentes | 108 pessoas, 1.836 comparações | Kiril (originais); John + Codex (revisão) |
| 2026-11-07 | arquivo descritivo × matriz de Leonardo | Completude / Temporalidade | Diferença de representação pode parecer erro | Documentar: tendência original no arquivo e zero na matriz com exposição <60 dias; recência ausente no arquivo e 273 na matriz sem treino em 2026 | Função preparar no SHA eafaf08; representação confirmada, sem modificar a escolha de Leonardo | 1.938 tendências; 177 recências | Leonardo (método); John + Codex (conferência) |
| 2026-11-07 | cadastro descritivo das personas | Consistência | Sexo em seis grafias e sistema em cinco | Normalizar F/Fem/feminino e M/Masc/masculino; sistema em minúsculas; não imputar ausências | Percentuais sobre todos os membros do segmento; idade em dias /365,25 até 01/10 | 14.753 pagantes; idade de Rua e ritmo reproduzida como 47,1 | Kiril (rascunho); John + Codex (reprodução) |
| 2026-11-07 | cenário de aniversários | Temporalidade / Regra | Aniversário não confirma próximo vencimento | Manter somente como cenário; corrigir soma para R$ 9.539,30 mensais equivalentes | Aniversário do início entre 01/10 e 29/11, segmento 0 e renovação desligada no retrato | 439 pessoas, agregadas | Kiril (cenário); John + Codex (conferência) |
| 2026-11-07 | campanha × segmentos | Temporalidade / Consistência | Selecionar sobreviventes e usar segmento posterior ao tratamento pode enviesar leitura causal | Publicar apenas cliques agregados com denominadores; efeito de retenção exige população sorteada original e controle | Segmentos do corte de setembro; campanha de 10/08 | 12 células agregadas de mensagens, controle fora do denominador de clique | Kiril (leitura); John + Codex (revisão) |
| 2026-11-07 | textos e evidências da revisão | Regra | Dados individuais em repositório público; risco de atribuir validação automática a humano | Publicar documentação agregada e código; originais e comparações só em dados/; revisão humana permanece pendente | Sem identificadores, linhas individuais, texto livre ou PDF original no PR | Três PDFs de origem, 108 registros conferidos localmente | John + Codex |
| 2026-11-07 | `onboarding.csv` (`objetivo_texto`) | Completude / Consistência | Respostas em cerca de 35 frases-modelo, com variações de data, quilos e erros de digitação; ~30% nulas ou sem conteúdo por segmento | Classificar **um** tema principal por resposta (ordem: companhia/social, mente/bem-estar, saúde clínica, desempenho, estética/peso); denominador = respostas com conteúdo; "meta com data" como sinalizador à parte, que não soma com os temas; manter "não classificado" | Regras em `src/personas_regras_s5.py` (testadas em `tests/test_personas_s5.py`); não classificadas: 5,3% a 7,3% por segmento | 14.753 pagantes; 1.947 / 2.994 / 3.393 / 1.978 respostas com conteúdo | Kiril + Claude |
| 2026-11-07 | `usuarios.csv` (`data_nascimento`) | Validade | Datas ausentes e idades fora de 14 a 90 anos | Não imputar as ausentes; **não** excluir as 133 idades fora de 14–90 anos da mediana (Rua e ritmo: 47,1; com o filtro do rascunho: 47,0) | Idade = dias até 01/10/2026 ÷ 365,25; cálculo em `src/levantar_personas_s5.py` | 764 ausentes; 133 fora de 14–90 anos | Kiril + Claude (rascunho); John (reprodução) |

### Complemento das entregas dependentes (07/11/2026)

| Data | Arquivo | Dimensão | Problema | Decisão proposta / observação confirmada | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-11-07 | segmentos × base financeira | Consistência / Unicidade | Frente de valor ainda sem grupo/persona | Criar base integrada separada, sem sobrescrever a financeira; exigir chave única, cobertura exata, hashes compatíveis e conciliação individual da proxy e renovação | Mesmo corte e SHA de segmentação reproduzida; interromper se rótulo anterior conflitar | 14.753 pagantes; quatro personas; R$ 343.576,72 de contribuição equivalente/mês | Kiril (personas), Leonardo (segmentos), John + Codex (integração) |
| 2026-11-07 | leitura das personas | Regra / Validade | Nome de grupo pode virar afirmação individual | Explicitar que vídeo não confirma localização em casa e Novatos não define elegibilidade de onboarding | Medianas dos grupos, sem reatribuir pessoas; conferir data individual para ação | 492 Novatos com assinatura de pelo menos 90 dias, 17,2% do grupo | Kiril (nomes); John + Codex (revisão) |
| 2026-11-07 | sínteses e cenários | Temporalidade / Regra | Confundir grupo atual com churn histórico ou prioridade causal | Acrescentar contexto e valor por persona; manter efeito ausente, ação pendente e briefings condicionais | Segmento no corte não rotula quem já saiu; limiares H=1/3/6 são hipóteses | Quatro personas; 36 cenários econômicos sem oferta | John + Codex |

Detalhamento: [integração](docs/entregas/integracao_personas_s5.md), [personas](docs/entregas/personas_s5.md) e
[relatório técnico](docs/entregas/conferencia_personas_kiril_s5.md).

## Detalhes

### Qualidade e metodologia de Claudinne — S5 (04/11/2026)

Revisão de qualidade, tratamentos e limitações sobre as bases de `dados/processados/s5_john/`. Código: `src/checagens_qualidade_s5.py`. Texto da frente: [`docs/entregas/qualidade_metodologia_s5.md`](docs/entregas/qualidade_metodologia_s5.md). Marcações por assinante em `dados/processados/s5_claudinne/qualidade_flags.csv`, fora do Git.

| Data | Arquivo | Dimensão | Problema | Decisão | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-11-04 | `base_assinantes_corte.csv` | Consistência | `sistema` com grafias diferentes (`ios`, `iOS`, `IOS`, `android`, `Android`) | Padronizar na preparação ([#40](https://github.com/leonardomoraesmendes/vitaliza/issues/40)) | Remover espaços externos e converter para minúsculas, preservando os ausentes | 3.665 (24,8%) de 14.753 pagantes | Claudinne + Claude |
| 2026-12-13 | `pagamentos.csv` × `usuarios.csv` | Consistência | Anual por influenciador ainda em R$ 239,90 depois do primeiro ano | **Proposta (#19):** receita observada fica como está (é o que foi cobrado). Na projeção, a próxima renovação desses 189 usa R$ 299,90: os dados mostram o cupom na 1ª renovação em 230 de 264 casos; das 24 contas que começaram com cupom e chegaram à 3ª cobrança, 15 ainda tinham o cupom na 2ª e todas as 24 pagaram R$ 299,90 na 3ª. Causa da 2ª cobrança com cupom não comprovada | Pagante anual no corte, última cobrança anual aprovada = 239,90 e `tempo_assinatura_dias` > 365 | 189, todos de `influenciador`. Diferença por ano: R$ 11.340 bruto, R$ 10.096,92 líquido | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Completude | Sem treino em 90 dias: vídeo e intensidade indefinidos (característica do dado) | Proposta: segmento por regra, fora do algoritmo | `treinos_90d` = 0 | 759 | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Temporalidade | Recência limitada a 2026 (característica do dado) | Marcar como censurado; ler como "desde pelo menos 01/01/2026" | `sem_treino_observado_2026` = 1 | 177 | Claudinne + Claude |
| 2026-12-13 | `base_clusterizacao.csv` × `campanha_ago26.csv` | Temporalidade | Campanha de 10/08 dentro da janela de 90 dias | Medido (#20): efeito pequeno. Desafio +0,32 dia ativo/30 dias (IC 95% +0,14 a +0,49) e −2,5 p.p. no segmento 0 (−4,3 a −0,6); cupom e conteúdo ≈ +0,2 dia ativo. **Proposta:** manter os segmentos e citar o efeito ao usar a campanha; decisão do grupo pendente | Alocação original dos 14.120; uso 03/07–09/08 × 10/08–30/09 por 30 dias; diferença em diferença contra o controle | 14.120 sorteados (12.862 com segmento). Ver [`saidas/s5/campanha_segmentos/`](saidas/s5/campanha_segmentos/campanha_segmentos.md) | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Validade | Mais treinos que dias de assinatura (característica do dado) | Manter: treinos do teste de 7 dias | Cadastro 7 dias antes do início pago em 100% dos casos | 395 | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Validade | Sessões e volumes extremos (característica do dado) | Manter e limitar no percentil 99 | > 300 min por treino ou ≥ 40 treinos em 30 dias | 12 + 46 | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Regra | Variáveis redundantes pesam em dobro na distância | Proposta: uma variável por conceito | Spearman ≥ 0,80 | 8 de 17 variáveis | Claudinne + Claude |
| 2026-11-04 | `base_clusterizacao.csv` | Completude | Onboarding vazio, sem ser opcional | Fora do algoritmo; "não informado" nas personas | Perfil de uso igual ao de quem respondeu | 2.409 | Claudinne + Claude |

### Pendências de qualidade (#19, 13/12/2026)

Reproduzível com `src/pendencias_qualidade_s5.py`, que lê só `dados/brutos/` e grava em `dados/processados/s5_pendencias/`.

**292 × 296 chargebacks.** `pagamentos.csv` e `eventos_assinatura.csv` têm 296 chargebacks cada, um por conta. `assinaturas.csv` tem 292 assinaturas encerradas por chargeback. As outras 4 contas seguem `ativa`, não são de teste e estão entre os 14.753 pagantes. As quatro têm uma cobrança aprovada fora do ciclo (10 a 22 dias depois do início) no mesmo dia do chargeback: R$ 359,60 aprovados contra R$ 419,60 em chargebacks. A ligação entre essas transações é hipótese: em `C10` a aprovação por Pix (18h14) veio depois da contestação registrada no cartão (06h40). Depois do horário do chargeback, foram aprovados R$ 159,60: R$ 39,90 no mesmo dia e R$ 119,70 em dias seguintes. Duas contas tiveram o chargeback a menos de 16 dias do corte. Duas trazem outra inconsistência: em `C10` o chargeback está como `cartao` numa assinatura Pix, e em `C02` é de R$ 299,90 sobre cobrança de R$ 239,90, como o estorno `p_0160370`.

| Alternativa | Pagantes no corte | Chargebacks contados | Efeito em R$ |
|---|---|---|---|
| A. Manter as 4 ativas (proposta) | 14.753 | 296 | nenhum sobre o faturamento aprovado |
| B. Tratar as 4 como saída por chargeback | 14.749 | 296 | Faturamento histórico inalterado. Se uma métrica de receita recorrente excluir essas contas, a regra é: cobranças aprovadas depois do horário do chargeback até 30/09/2026 = R$ 159,60 (R$ 39,90 no mesmo dia; R$ 119,70 em dias seguintes) |

**42 assinaturas antes do cadastro.** As 42 são contas `@vitaliza.com.br` com plano `cortesia` e canal `interno`. As 60 contas de teste receberam a assinatura de cortesia num mesmo lote, em 10/01/2025; as 42 criadas depois dessa data ficaram com início anterior ao cadastro (8 a 612 dias). Não têm pagamentos nem eventos. Como o filtro de teste já as exclui, o efeito em pagantes e receita é zero.

**189 anuais por influenciador em R$ 239,90.** Entre as contas de influenciador que entraram com R$ 239,90 e já tiveram a 1ª renovação, 230 de 264 renovaram ainda a R$ 239,90 e 34 a R$ 299,90. Das 44 terceiras cobranças de influenciador, 20 são de contas que já começaram a R$ 299,90. Das 24 que começaram com cupom, 15 ainda tinham o cupom na 2ª cobrança e passaram ao preço cheio na 3ª; nenhuma 3ª cobrança tem cupom. É esse recorte que sustenta projetar a próxima renovação dos 189 a R$ 299,90. Nenhuma conta fora de `influenciador` tem cobrança de R$ 239,90. Os 189 pagantes no corte estão nessa situação depois da 1ª renovação (68 App Store, 59 Google Play, 42 cartão, 20 Pix). Projetar a próxima renovação a R$ 299,90 em vez de R$ 239,90 soma R$ 11.340 bruto e R$ 10.096,92 líquido por ano.

**Ponte de linhas por pendência.**

| Pendência | Passo | Linhas |
|---|---|---:|
| Chargebacks | `pagamentos.csv` bruto | 165.548 |
| | `status = chargeback` | 296 |
| | conta sem assinatura com `motivo_fim = chargeback` | 4 |
| | dessas, ativas e pagantes no corte | 4 |
| Antes do cadastro | `assinaturas.csv` bruto | 32.643 |
| | `inicio` anterior ao dia do cadastro | 42 |
| | dessas, contas `@vitaliza.com.br` | 42 |
| | dessas, entre os pagantes | 0 |
| Anual em R$ 239,90 | assinaturas ativas no retrato | 14.813 |
| | sem contas de teste (pagantes) | 14.753 |
| | plano anual | 8.478 |
| | última cobrança anual aprovada de R$ 239,90 | 994 |
| | mais de 365 dias de assinatura | 189 |

Conferência manual (linha bruta lida com `grep`): `C01`, `C02` e `C03` têm chargeback em `pagamentos.csv` e assinatura `ativa` sem `motivo_fim`; `C04` (`qa.0@`), `C05` (`teste5@`) e `C06` (`teste10@`) têm cortesia de 10/01/2025 e cadastro posterior; `C07`, `C08` e `C09` são de `influenciador` e têm duas cobranças anuais de R$ 239,90, um ano de distância entre elas.

### Clusterização (S5)

Código: `src/clusterizacao_s5.py`; roteiro: `notebooks/08_clusterizacao.ipynb`; método e resultado: [`docs/entregas/clusterizacao_s5.md`](docs/entregas/clusterizacao_s5.md). Oito variáveis, uma por dimensão (frequência, intensidade, recência, tendência, modalidade, social, rede, tempo de casa). Plano, canal, receita e renovação ficam fora do agrupamento. Antes do agrupamento, o notebook 08 lê cada variável com um gráfico e a evidência do tratamento; gráficos em `saidas/s10/anexos/exploracao/Exploracao_visual.html` e números em `saidas/s10/anexos/exploracao/tratamentos_evidencia.csv` e `chamados_evidencia.csv`, gerados por `src/exploracao_assinantes_s5.py`. Escolha de k = 4 pela estabilidade (ARI mínimo 0,98 em 20 reamostragens de 80%); silhueta de 0,17 indica segmentos como cortes de um contínuo, não grupos isolados. Quatro assinantes conferidos contra o bruto com lógica independente.

### Valor e priorização assumidos por John (03/11/2026)

John informou que Marcela trancou o curso e transferiu sua entrega para ele. Os encaminhamentos locais da S5 vinculavam Marcela a valor e priorização; esse é o escopo adotado, sem atribuir a ela uma rubrica adicional não encontrada. Código: `src/valor_priorizacao_s5.py`. Resultados em `dados/saidas/s5_valor_priorizacao/`, fora do Git.

| Data | Arquivo | Dimensão | Problema | Decisão | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-11-03 | pagamentos × base do corte | Regra | Valor de carteira pode ser confundido com receita ou LTV | Usar última cobrança aprovada equivalente mensal, menos taxas e R$ 4,20/mês; nomear contribuição aproximada | Mensal integral, anual / 12; manter tarifa promocional observada; não afirmar receita incremental do período já pago | 14.753 pagantes; todas as cobranças finais conciliadas à base anterior | John + Codex |
| 2026-11-03 | pagamentos | Temporalidade / Unicidade | Duplicatas e fusos podem alterar última cobrança | Recalcular a partir do bruto, sem testes, anterior ao limite, somente aprovados, uma cobrança por user_id + horário local + valor | Corte exclusivo 01/10/2026 em Brasília; contagens em filtros.csv e qualidade_financeira.csv | Contagens e três conferências em dados/; brutos preservados | John + Codex |
| 2026-11-03 | base de valor | Regra | Clusters e efeito individual ainda indisponíveis | Manter campos ausentes; não criar fila operacional ou classificação de persuadíveis | Integração posterior por user_id um para um, com cobertura integral | 14.753 linhas | John + Codex |
| 2026-11-03 | cenários de retenção | Regra | Risco de churn não mede retorno do contato | Exigir valor incremental positivo após contato, oferta e IA; horizontes 1/3/6 meses e uplift ilustrativo não são previsões | Meses pagos adicionais ao contrafactual; não monetizar período já contratado; não extrapolar push/e-mail para CS/WhatsApp | 288 cenários de plano/canal/tarifa/horizonte/ação/custo de IA | John + Codex |
| 2026-11-03 | orçamento CRM | Regra | Compromissos de oferta podem exceder orçamento ou ser contados novamente | Reserva integral de R$ 35,91 ou R$ 25 por oferta; separar compromisso de fluxo mensal; reservas IA são hipóteses | R$ 40 mil/mês, WhatsApp 1.500, CS 300, push 1/semana; alternativa mensal ou anual não é soma | Três cenários de reserva de IA; custo real de IA ainda não cotado | John + Codex |

### Preparação e diagnóstico de John — S5 (27/10/2026)

As decisões abaixo implementam a contribuição aprovada de preparação, integração e diagnóstico. Não substituem decisões de clusterização, personas ou priorização final das outras frentes. Execução: `src/preparar_diagnostico_s5.py`; resultados e critérios em `dados/saidas/s5_john/`.

| Data | Arquivo | Dimensão | Problema | Decisão | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-10-27 | assinaturas × eventos | Regra | Retrato não representa estado histórico | Semear apenas inícios anteriores a 01/07/2024; demais inícios e fins vêm dos eventos; validar alternância e estabilidade de plano/canal | Intervalo início inclusivo e fim exclusivo; desligamento de renovação não encerra assinatura | 260.328 exposições usuário-mês de jan/25 a set/26; 14.753 pagantes no corte | John + Codex |
| 2026-10-27 | uso_mensal | Temporalidade | Uso do mês da saída pode refletir a própria saída | Usar o mês anterior e exigir assinatura vigente desde o início desse mês nas comparações por faixa de uso | Cobertura desde jan/25; jan/25 não recebe uso de dez/24; ausência de treino em cobertura conhecida vira zero; sessões ausentes de 2025 ficam nulas | Contagens por grupo nos CSVs de churn por uso | John + Codex |
| 2026-10-27 | atividades | Temporalidade | Garmin registra em UTC sem sufixo | Aplicar correção −3h antes do corte e dos pares | Regra por origem documentada na exploração anterior | 207.954 registros | John + Codex |
| 2026-10-27 | atividades | Unicidade | Cópias do relógio no app distorcem volume | Reconhecer pares pelo tipo original e manter o relógio | Mesma conta, tipo original e duração, diferença até 5 min; cada registro em no máximo um par | 9.383 cópias removidas | John + Codex |
| 2026-10-27 | atividades | Consistência | Tipos em dois idiomas fragmentam agregações | Padronizar tipo depois de reconhecer os pares | Mapa já proposto na exploração anterior | 376.930 tipos padronizados | John + Codex |
| 2026-10-27 | atividades | Validade | Duração inválida e distância incompatível | Manter marcação; treinos com duração inválida não entram no volume válido; distância inválida fica nula e fora dos clusters | Duração ≤ 0; distância divergente do ritmo em mais de 10%; fallback >200 km quando ritmo/duração não avaliáveis | 3.649 durações antes da deduplicação; 999 distâncias incompatíveis + 3 altas não avaliáveis | John + Codex |
| 2026-10-27 | onboarding | Validade | Dias pretendidos em texto | Extrair apenas valores inequívocos de 1 a 7; todos = 7; preservar ausência | N, Nx ou N vezes; não imputar campo vazio | Dicionário gerado registra ausências da base final | John + Codex |
| 2026-10-27 | feed_posts × amizades × suporte | Temporalidade | Conteúdo/data de resolução posterior ao corte | Excluir posts e relações futuras; reconstruir pendência do ticket por abertura e resolução; não usar status atual como passado | Limite exclusivo 01/10/2026 em Brasília | 122 posts e 273 relações futuras; 41 resoluções após o corte | John + Codex |
| 2026-10-27 | usuarios | Temporalidade | Cadastro posterior ao corte | Sinalizar; tempo de cadastro negativo ficaria ausente | Data de cadastro ≥ limite exclusivo | 119 cadastros; nenhum entre os 14.753 ativos do corte | John + Codex |
| 2026-10-27 | usuarios × assinaturas | Consistência | Assinatura anterior ao cadastro | Sinalizar, sem alterar os totais de assinatura conciliados | Início anterior ao dia de cadastro | 42 assinaturas | John + Codex |
| 2026-10-27 | uso_mensal × atividades | Consistência | Contagem do BI difere do detalhe tratado | Manter fontes identificadas; tendência candidata aos clusters usa duas janelas iguais de 30 dias da atividade tratada | Não atribuir toda divergência a cópias; não fundir BI e detalhe como medidas equivalentes | 6.716 linhas de setembro divergem, incluindo 5.542 pagantes do corte | John + Codex |
| 2026-10-27 | eventos × retrato | Consistência | Renovação desligada reconstruída difere do retrato | Preservar fontes separadas; marcar divergência e estado inicial não informado; fora da clusterização candidata | Eventos ordenados pelo horário recebido; não reordenar para forçar concordância | 5 divergências conhecidas; 1.112 ativos sem estado inicial nos eventos relevantes | John + Codex |
| 2026-10-27 | pagamentos | Regra | Última cobrança não é receita mensal reconhecida | Criar apenas aproximação descritiva: última cobrança mensal ou anual / 12; taxas separadas | Apenas aprovados antes do corte, sem duplicatas; não desconta estornos/chargebacks nem calcula LTV/ROI | Todos os 14.753 pagantes têm ao menos uma cobrança aprovada | John + Codex |
| 2026-10-27 | base para clusterização | Regra | Vazamento e peso excessivo de variáveis correlacionadas | Entregar somente indicadores observados como candidatos; excluir desfecho futuro, intenção de cancelamento, identificadores como variável e valores financeiros | Leonardo seleciona variáveis e escalas; 17 candidatas, mais user_id como chave | 14.753 linhas | John + Codex |

### Faturamento mensal

O faturamento do mês segue quatro etapas, nesta ordem:

| Etapa | Regra | Set/2026 |
|---|---|---|
| 0. Soma ingênua | Todos os status | R$ 509.588 |
| 1. Só aprovados | Excluir `recusado`, `estornado`, `chargeback` | R$ 499.503 |
| 2. Fuso | Converter UTC → Brasília (UTC−3) antes de atribuir o mês | R$ 499.402 |
| 3. Duplicatas | Remover 2ª ocorrência de mesmo `user_id` + `data_hora` + `valor` aprovados (93 pares) | **R$ 492.572 (bruto)** |
| 4. Taxas de canal | App Store/Google Play 15%, cartão 3,5%, Pix 0,99% (enunciado, seção 03) | **R$ 436.442 (líquido)** |

O faturamento é apurado no fuso da empresa; duplicatas com horário idêntico são falha de cobrança, não receita; líquido reflete o que efetivamente entra no caixa.

**Pendência:** estornos e chargebacks lançados no mês (set/26: −R$ 3.058,20) são excluídos, mas não descontados. Definir se a visão é caixa ou competência.

### Base pagante ativa

Base pagante ativa = `status_atual == 'ativa'` em `assinaturas.csv`, excluindo contas de teste → **14.753** (14.813 − 60). Código: `notebooks/01_pagantes_ativos.ipynb`.

Bate exatamente com o enunciado (14.753; 57% anual / 43% mensal; App Store 36,6%, Google Play 33,6%, cartão 20,3%, Pix 9,5%). A primeira versão filtrava `plano_atual == 'cortesia'`; dá o mesmo resultado porque as 60 contas de teste são as 60 cortesias, mas o critério de negócio é a conta de teste.

Conferência manual: 3 contas sorteadas (seed 42) têm cobrança aprovada recente em `pagamentos.csv`; a conta de teste conferida não tem nenhuma.

**Limite:** `assinaturas.csv` é retrato de 01/10/2026. Para ativos em datas anteriores (ex.: início de cada mês, para churn), reconstruir a partir de `eventos_assinatura.csv`.

### Completude do onboarding

Código: `notebooks/02_qualidade_onboarding.ipynb`. Somando nulos e respostas sem conteúdo, `objetivo_texto` fica vazio na prática em cerca de 30% das contas, não 8,6%. Para a extração com IA (objetivo 5 do case), essas respostas não devem ir ao modelo: custam e não informam. A lista de respostas sem conteúdo foi montada a partir das respostas curtas mais repetidas e pode crescer.

### Validade das atividades

Código: `notebooks/03_qualidade_atividades.ipynb`. O roteiro usa o corte de 200 km; adotamos a regra do ritmo porque usa o próprio treino como referência. Nos treinos válidos, distância ÷ (duração ÷ ritmo) fica em 1,000 ± 0,3%; nos acima de 200 km, de 40 a 130 vezes — sem fator único, então não é erro de unidade a converter, é valor corrompido. O ritmo informado segue plausível (1,8 a 13 min/km), por isso a distância implícita é a substituta. Três treinos acima de 200 km não são avaliáveis pelo ritmo (duração zero ou sem ritmo) e continuam marcados pelo corte de 200 km.

### Tipos em dois idiomas

Código: `notebooks/04_consistencia_atividades.ipynb`. Primeiro registrado como Validade; reclassificado como **Consistência**: cada valor é válido sozinho, o problema é a mesma categoria escrita de dois jeitos.

A troca é abrupta: nenhum treino em inglês até 14/04/2026; a partir de 15/04, ~99% dos treinos pareados do `app` saem em inglês. Garmin e Apple Health nunca mudaram. Hipótese: versão nova do app. O resíduo em português no app depois de 15/04 (4.032 treinos, ~1%) são **cópias de treinos do relógio**, que mantêm o nome original — verificado no notebook 06. A hipótese inicial ("quem não atualizou o app") estava errada.

**Hipótese para o objetivo 2:** abril de 2026 foi o pior mês de churn (8,1%). Uma versão nova do app na mesma quinzena é suspeita, não causa; testar com `versao_app` e `tickets_suporte.csv` do período.

### Treinos em dobro

Código: `notebooks/06_unicidade_atividades.ipynb`. O fuso de cada origem foi testado antes de corrigido: nos candidatos a par, o garmin fica exatamente +3h e o apple_health 0h. Sem a correção, só os 4.184 pares do apple_health aparecem. Cada treino aparece em no máximo um par, e a distância é igual em todos.

A cópia do app herda tipo (em português) e `fc_media` do relógio; os demais treinos do app têm `fc_media` vazio em 88% dos casos. Por isso o registro a manter é o do relógio. Sem deduplicar, quem tem relógio conectado parece treinar mais.

### Uso mensal na virada do ano

Código: `notebooks/05_temporalidade_uso_mensal.ipynb`. O dicionário não avisa a mudança de regra de registro. As linhas com treino seguem contínuas (14.048 em out/25, 13.624 em dez/25, 15.433 em jan/26); o salto de 13.624 para 41.130 linhas vem só das linhas zeradas.

**Risco para o modelo (objetivo 4):** com separação no tempo, variáveis de inatividade calculadas sobre o arquivo como está fariam o modelo aprender a mudança de registro entre os anos, não o comportamento.

**Pendente:** definir o universo de cada mês (quem deveria ter linha) com `assinaturas.csv`/`eventos_assinatura.csv` para completar 2025 com zeros; conferir `minutos` contra `duracao_min` de `atividades.parquet` em 2026.

### Revisão das checagens de Claudinne — 07/11/2026

Autoria original de Claudinne; ajustes técnicos por Codex a pedido de John. Detalhes em `docs/entregas/qualidade_metodologia_s5.md`.

| Data | Arquivo | Dimensão | Problema | Decisão | Critério | Linhas afetadas | Quem |
|---|---|---|---|---|---|---|---|
| 2026-11-07 | checagens S5 | Regra / Temporalidade | Atividade pré-pagamento e ausência de treino interpretadas como exclusão/erro | Preservar todos; sinal pré-pagamento é descritivo no freemium | Sem remoção automática; alertas apenas para investigação | 14.753 preservados; 759 sem treino; 395 sinais pré-pagamento; 58 alertas de volume/duração | Claudinne (original), John + Codex (revisão) |
| 2026-11-07 | checagens S5 | Unicidade / Completude / Consistência | Conjuntos de IDs e comparações com nulos podiam esconder defeitos | Validar chave, cobertura, valores obrigatórios, domínios e colunas compartilhadas; falhar antes de salvar se regras violadas | Zero violações nas 14 regras e oito fórmulas nesta execução | 14.753 em cada base | John + Codex |

### Consolidação S5 por delegação de John — 07/11/2026

John autorizou revisar, aprovar tecnicamente e resolver as pendências da S5; posteriormente limitou a conclusão ao GitHub, sem submissão ao curso. A revisão está em `docs/entregas/revisao_final_s5.md`. Mantidos os quatro nomes como rótulos de trabalho, sem subdividir Adormecidos. Percentuais temáticos são resultados do classificador reproduzido, sem validação de motivação individual e fora das conclusões executivas. A decisão não representa assinatura autoral dos colegas.

Corrigido o cenário de aniversário no revisor para planos anuais; acrescido modo de amostras por seeds; preservada a sequência da varredura de k para a estabilidade reproduzível. Nenhuma mudança em dados/brutos, nenhuma lista de CRM e nenhuma mensagem de retenção enviada. A aprovação formal dos PRs de John segue a regra externa de outro revisor; não foi contornada.


## Complemento técnico proposto em 10/12/2026 - case V1

Preparado por Codex a pedido de John, a partir da main oficial. Não é ata de decisões coletivas. Preparação, regras, partições e materiais originais da S5 preservados.

| Data | Frente | Natureza | Registro | Efeito e estado |
|---|---|---|---|---|
| 10/12/2026 | Referência | Confirmação de John | Usar case V1, 14.753 pagantes e CAC R$ 118 | Não há pendência de escolher versão do enunciado |
| 10/12/2026 | Exploração | Complemento técnico | Ler distribuições originais, ausências, extremos, categorias e correlações antes do K-Means | Algoritmo e dimensões de Leonardo preservados; interpretação humana pendente |
| 10/12/2026 | App | Correção técnica | Incluir persona, score, atividades e tempo de assinatura no briefing | Oferta e texto aguardam revisão humana |
| 10/12/2026 | Público | Limite exposto | 75 de 736 elegíveis herdados têm pelo menos 90 dias de assinatura | Nenhum filtro novo aplicado sem decisão e recálculo |
| 10/12/2026 | Revisão | Sugestão compartilhada por John | Kiril sugeriu discussão conjunta no sábado para evitar fragmentação | Proposta de formato; não registra reunião ou aceite realizados |

Pendências e evidências: docs/entregas/revisao_conjunta_s10.md.

## Nomes dos segmentos (#15) — 13/12/2026

Decisão dos quatro integrantes na [issue 15](https://github.com/leonardomoraesmendes/vitaliza/issues/15), para os segmentos do K-Means (k = 4, corte de 30/09/2026). Substitui os rótulos de trabalho. As chaves do código não mudam.

| Chave no código | Nome final | Descrição | Substitui | Data | Quem decidiu |
|---|---|---|---|---|---|
| 0 | Distantes | Treinam pouco ou nada | Adormecidos; Baixa atividade | 13/12/2026 | Kiril, Claudinne, John e Leonardo |
| 1 | Engajados em vídeo | Treinam cerca de duas vezes por semana, principalmente por vídeo | Engajados em casa; Rotina em casa; Predomínio de vídeo | 13/12/2026 | Kiril, Claudinne, John e Leonardo |
| 2 | Engajados ao ar livre | Treinam cerca de duas vezes por semana, principalmente ao ar livre | Rua e ritmo; Predomínio ao ar livre | 13/12/2026 | Kiril, Claudinne, John e Leonardo |
| 3 | Recém-chegados | Assinantes recentes, metade há até 38 dias | Novatos; Menor tempo de assinatura | 13/12/2026 | Kiril, Claudinne, John e Leonardo |

O nome vai em títulos, tabelas, app e texto. A descrição aparece na primeira menção e no cartão do segmento, sem substituir o nome.

**Subdivisão:** os Distantes não são subdivididos. A separação entre quem não treinou em 90 dias (759) e quem treinou pouco não vem do agrupamento; a diferença de uso entra nas implicações do segmento (#24).

## Renovação no modelo e grupos de risco (#50) — 16/12/2026

Decisão na [issue 50](https://github.com/leonardomoraesmendes/vitaliza/issues/50). **Segmentos** continuam sendo os quatro de 13/12, que descrevem como a pessoa treina. **Grupos de risco** descrevem a situação da renovação e o risco de saída.

| Grupo de risco | Quem é, em 30/09/2026 | Pagantes |
|---|---|---:|
| Renovação desligada, vence em breve | Mensal, ou anual nos últimos 60 dias | 705 |
| Renovação desligada, vence depois | Anual fora dos últimos 60 dias | 1.550 |
| Não acordar | Anual que renova, fora dos últimos 60 dias, sem treino em 09/2026 | 722 |
| Renovação ligada, em risco | Demais que renovam, com risco acima do limiar | 2.071 |
| Demais | Os outros que renovam | 9.705 |
| **Total** | | **14.753** |

**Anual nos últimos 60 dias:** dias completos do início da assinatura até o fim de 30/09, módulo 365, de 305 em diante. É uma aproximação do aniversário, não a data contratual; pelo aniversário no calendário, os dois grupos de renovação desligada ficariam com 703 e 1.552.

A divisão entre "em risco" e "demais" depende do modelo; os números finais saem do código dos grupos.

| Assunto | Decisão | Alternativa descartada | Quem defendeu | Quem decidiu |
|---|---|---|---|---|
| Modelo | Regressão logística atual, com a renovação desligada; a AUC entre quem ainda renova aparece ao lado da geral | Manter sem a renovação (precisão 31,2%, recall 66,1%); boosting (AUC 0,923), mais difícil de explicar | Kiril | Kiril, Claudinne, John e Leonardo |
| Limiar | Percentil 80 da validação: 15,5% | 20,7%, do modelo sem renovação | Kiril | Kiril, Claudinne, John e Leonardo |
| Grupos de risco | Os cinco acima, com a renovação como primeira divisão | Dividir os mensais em com e sem alerta, que separava pouco (13,4% × 10,1% de saída) | Kiril | Kiril, Claudinne, John e Leonardo |
| Prevenção | Desafio de treino; cupom só numa amostra de 300. Os ganhos de agosto são hipóteses | Cupom para todos: com resgate total, passaria do teto de R$ 40 mil | Kiril | Kiril, Claudinne, John e Leonardo |
| Recuperação | Atendimento e 1 mês grátis (150), pausa e WhatsApp, todos em teste | Desafio ou cupom: em agosto, sem efeito distinguível de zero em quem tinha desligado | Kiril | Kiril, Claudinne, John e Leonardo |
| Retorno | 3 meses de contribuição; 12 meses na religação do anual; efeito zero, de 30 e de 52 dias; WhatsApp como cenário | Valor por toda a permanência | Kiril; Leonardo (WhatsApp) | Kiril, Claudinne, John e Leonardo |
| Teto | Conta o mês grátis de todos os atendidos: máximo de R$ 19.068, 48% dos R$ 40 mil | Contar só o mês grátis esperado | John | Kiril e John |

John confirmou os grupos, as ações e o retorno no [PR #52](https://github.com/leonardomoraesmendes/vitaliza/pull/52).

**Pendente:**

- Data dos grupos na leitura da campanha. **Proposta (#51):** "em risco" usa os grupos de 01/08, a data do teste do modelo; os grupos de renovação desligada, que não dependem do modelo, usam a situação no envio (10/08, 10h). Permanência de 30 dias = ativo em 09/09; de 52 dias = ativo no corte. Ganhos calculados em `src/retorno_grupos_s5.py`: desafio +2,1 e +4,8 pontos, cupom +3,7 e +7,8, religação +0,875.
- Religação sem contato no custo do atendimento. **Proposta (#51), sugerida por Kiril:** só anuais, porque o atendimento é só para anuais: 7 de 142 (4,9%) no controle de agosto, no lugar de 7 de 189. Atendimento R$ 3.288, empate em 11,8 pontos, total sem o cupom R$ 4.721; o teto não muda.
- Valores de quem fica (R$ 96,85) e de quem religa (R$ 208 e R$ 211). **Proposta (#51):** calculados em `src/retorno_grupos_s5.py`, como médias de contribuição por grupo.
