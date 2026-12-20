# Vitaliza: de quem assina ao que fazer

Vitaliza · Grupo 01 · Dados até 30/09/2026

## 1 · O churn médio subiu de 5,62% para 6,62% ao mês; caiu desde o pico de abril e fechou setembro em 4,99%

- **5,62%**: churn médio mensal em 2025
- **6,62%**: churn médio mensal de jan a set/2026
- **R$ 20,8 mil**: líquidos por mês ligados às 714 saídas de setembro
- **2,98**: LTV/CAC, estimativa do deck: R$ 23 por mês ÷ churn = R$ 352, sobre CAC de R$ 118

![01_saidas_mes](graficos/01_saidas_mes.svg)

- Abril de 2026: 1.154 saídas de 14.237. Coincide com o reajuste do mensal em 01/03: no mensal, 14,5% contra 8,7% um ano antes.
- O preço não explica tudo: o anual, sem reajuste registrado, foi de 1,5% a 2,8% no mesmo mês. Hipótese a testar, não causa provada.
- Sem treino no mês anterior, 11,2% saem; com oito ou mais, 4,0% (2026). É associação, mas é o sinal que chega antes do cancelamento.
- Por que agora: setembro foi o mês mais baixo de 2026, mas um mês não é tendência (em 2025, foi de 4,97% em junho a 6,55% em agosto); e o Strava passou a analisar cada treino (2024) e anunciou a compra do Runna (2025).
- A pergunta: reagir quando a pessoa cancela ou agir antes, pelo que ela está fazendo no app?

*Fonte: Eventos de assinatura, pagamentos e uso mensal até 30/09/2026. Preço, CAC e Strava: enunciado (case v1).*

Notas de quem apresenta:

- Churn do mês = saídas ÷ pagantes no início do mês.
- Setembro de 2025 teve 5,86%: o último mês também está abaixo do mesmo mês do ano anterior.
- LTV: contribuição média (líquido de taxas menos R$ 4,20 de custo de servir) ÷ churn médio de 2026, sem desconto no tempo.
- O valor ligado às saídas soma a última cobrança líquida mensalizada; não é perda futura garantida.

## 2 · Os Distantes têm o maior risco; os Recém-chegados juntam risco previsto acima da média e o maior valor por pessoa

![02_segmento_risco](graficos/02_segmento_risco.svg)

| Segmento | Pagantes | Como usa (medianas) | Saíram em setembro | Risco em 60 dias (modelo) | Contribuição por pessoa (parte do total) | Valor × risco |
|---|---|---|---|---|---|---|
| Distantes | 2.783 (18,9%) | 2 dias ativos em 90 · 17% em vídeo · 338 dias de casa | 10,4% (302 de 2.895) | 17,9% | R$ 19 (15,0%) | valor baixo, risco alto |
| Engajados em vídeo | 4.315 (29,2%) | 24 dias ativos em 90 · 86% em vídeo · 334 dias de casa | 3,7% (158 de 4.229) | 10,2% | R$ 24 (30,3%) | valor alto, risco baixo |
| Engajados ao ar livre | 4.793 (32,5%) | 26 dias ativos em 90 · 19% em vídeo · 361 dias de casa | 3,0% (140 de 4.601) | 8,3% | R$ 24 (33,3%) | valor alto, risco baixo |
| Recém-chegados | 2.862 (19,4%) | 14 dias ativos em 90 · 27% em vídeo · 38 dias de casa | 4,4% (114 de 2.594) | 12,2% | R$ 26 (21,4%) | valor alto, risco alto |

- Dos 2.071 em risco que ainda renovam, 1.260 são Recém-chegados, que em setembro saíram 4,4% (carteira: 4,99%): o risco maior é o previsto para 60 dias. O risco dos Distantes vem de quem já desligou a renovação.
- Não acordar: 722 anuais que renovam e não treinaram em setembro (644 Distantes). Ficam sem contato porque saem pouco: 0,6% em 60 dias no teste de 01/08, contra 4,7% dos demais.
- Desde o Artefato 1: os segmentos passaram a ser descritos por como a pessoa treina, com um só nome, e quem recebe ação é definido pelo grupo de risco, como pediu a devolutiva (pessoas primeiro, churn como desdobramento).
- Ressalva: tamanhos na carteira de 30/09 (14.753); os segmentos são tendências, não tipos fechados (silhueta 0,17).

*Fonte: Eventos de assinatura e uso. Churn de setembro com o segmento calculado só até 31/08. Grupos: decisão de 16/12/2026.*

Notas de quem apresenta:

- Valor × risco: acima ou abaixo da média de R$ 23 de contribuição e de 11,4% de risco previsto.
- Calibração no teste de 01/08: o modelo previu 11,9% de saída em 60 dias e saíram 10,5%.
- Churn médio de setembro: 4,99%.
- O modelo usa o tempo de assinatura, e os Recém-chegados são definidos por ele: parte da concentração vem daí.
- Os segmentos se repetem ao reamostrar (concordância de 0,99).
- Onde reproduzir: src/clusterizacao_s5.py, src/churn_valor_segmentos_s10.py e src/retorno_grupos_s5.py.

## 3 · No papel, o teto de A é maior; só a prevenção alcança quem paga na loja e teve efeito testado em sorteio, ainda incerto

![03_saidas_canal](graficos/03_saidas_canal.svg)

| Critério | A · Oferta ao cancelar no site | B · Prevenção por sinais de uso |
|---|---|---|
| Alcance | só quem cancela no site: no máximo 1.107 das 3.362 saídas de junho a setembro (33%) | todos os canais, antes do cancelamento; no teste de 01/08, achou 289 das 1.469 saídas em 60 dias (20%) |
| Impacto: 3 meses de contribuição de quem sairia | teto de R$ 25.065 por mês (277 saídas × R$ 90,57, de quem saiu pelo site) | R$ 15.633 por mês (323 saídas esperadas em 60 dias × R$ 96,85, de quem está em risco, ÷ 2) |
| Efeito | nenhum teste feito | desafio em quem está em risco: +2,1 p.p. de permanência em 30 dias (IC 95%: −1,7 a 6,0); na base toda, saída de 5,15% contra 5,45% no controle |
| Prazo | não estimado | primeiro contato na semana 6 (marco proposto) |
| Risco | não vê o cancelamento feito na loja | o contato pode incomodar ou adiantar a saída; 84% dos alertados ficariam mesmo sem ele |
| Frente ao Strava | reage ao pedido de saída; não personaliza o treino | usa o histórico de treino para personalizar |

- O melhor argumento de A é alcançar mais (33% das saídas, contra 20%), com teto maior e sem incomodar os outros. Mas isso supõe reter todos, A não vê a loja (67% das saídas) e não há teste do efeito. Quem já desligou a renovação (52% das saídas do teste) fica com a reação do slide 5.

*Fonte: Eventos de assinatura e pagamentos de junho a setembro de 2026; modelo testado em 01/08/2026; campanha sorteada de 10/08/2026.*

Notas de quem apresenta:

- O teto de A supõe que a oferta retém todas as saídas pelo site, inclusive as de falha de pagamento; é o máximo, não a estimativa.
- Cada lado usa a contribuição do próprio público: A, a de quem saiu pelo site de junho a setembro (média mensal das quatro safras, pela última cobrança aprovada); B, a de quem está em risco no corte.
- Em B, as saídas esperadas são os alertados vezes a precisão do teste; o ciclo de 60 dias foi dividido por 2.
- Saídas contam quem assinava no início de cada mês, como o churn do slide 1; quem entrou e saiu no mesmo mês fica fora.
- Os alcances vêm de janelas diferentes (A, junho a setembro; B, 60 dias a partir de 01/08): compare as proporções.
- 289 são as saídas achadas no teste; 323, as esperadas entre os alertados do corte.

## 4 · Propomos começar pela prevenção (B), nos 2.071 em risco, e reagir a quem desliga a renovação

- **15,5%**: de risco em 60 dias: o limiar do alerta
- **41%**: das saídas de quem ainda renova são encontradas
- **16%**: dos alertados, entre quem ainda renova, saem em 60 dias
- **0,613**: AUC entre os mensais que renovam (0,79 com os anuais juntos)

![04_alerta_confirmado](graficos/04_alerta_confirmado.svg)

| Segmento | Em risco | Quando e em que tom | Hipótese de saída a testar | Teste e medida |
|---|---|---|---|---|
| Recém-chegados | 1.260 | fim do dia; primeira meta, escolhida pela pessoa | não chegam a criar o hábito | sugerir pessoas para seguir; treinos e conexões nas primeiras semanas |
| Engajados em vídeo | 377 | fim do dia; rotina e momento para si | a rotina semanal se desfaz | série semanal de força, HIIT e ioga; sessões por semana |
| Engajados ao ar livre | 352 | fim do dia; meta de distância ou ritmo | a meta perde o sentido sem variação | força curta para corredores; 1ª sessão e repetição |
| Distantes | 82 | de manhã; recomeço curto, sem citar a ausência | perderam o hábito | recomeço ao ar livre; quantos voltam a treinar em 30 dias |

- Três razões: alcança quem paga na loja; o contato custa centavos, então alertar quem ficaria custa pouco; e o efeito é medido contra um grupo de controle antes de ampliar.
- Limiar: percentil 80 da validação, 15,5% (decisão de 16/12). No teste, com 12% o modelo acharia 89% das saídas de quem renova, e não 41%, mas alertaria 4.989 pessoas em vez de 1.854, com 13% de acerto contra 16%. O ganho do desafio só foi medido acima do limiar atual.
- Limite do modelo: entre os mensais que renovam, 15,6% dos alertados saíram em 60 dias, contra 11,1% do grupo (AUC 0,613); os anuais perto da renovação não recebem alerta, e 90 de 797 saíram (11,3%). Quem desliga a renovação recebe uma reação (slide 5), 91% do custo da rodada.
- Marcos propostos: semana 4, consentimento e sorteio prontos; semana 6, início do contato; semana 10, primeira leitura para manter, ajustar ou parar. Se o consentimento atrasar, os outros marcos atrasam junto.

*Fonte: Modelo logístico com a renovação; limiar da validação de 01/05/2026, teste em 01/08/2026. Grupos em 30/09/2026.*

Notas de quem apresenta:

- A AUC de 0,79 entre quem renova junta os dois planos e mede, em boa parte, o modelo separar mensais de anuais. Entre os 5.509 mensais que renovam, a ordenação é fraca: o alerta serve para escolher quem entra no teste, não para prometer quem sairia.
- Em toda a base, o modelo acha 1.046 das 1.469 saídas; a maior parte das que ficam de fora deste slide são de quem já desligou a renovação e avisa sozinho.
- As hipóteses por segmento são propostas a testar, não causas medidas.
- Onde reproduzir: src/retorno_grupos_s5.py e saidas/s5/retorno_grupos/modelo_teste.csv.

## 5 · A rodada custa R$ 4.721 e se paga em 7,0 meses se o efeito de 30 dias se repetir

![05_saldo_cenarios](graficos/05_saldo_cenarios.svg)

| Sinal e gatilho | Canal e oferta | Tratados / controle | Ganho 30 / 52 dias (p.p.) | Valor por quem fica | Custo | Sem efeito | 30 dias | 52 dias |
|---|---|---|---|---|---|---|---|---|
| Em risco, na lista mensal do modelo | e-mail e push: desafio de 6 semanas | 1.564 / 207 | +2,14 / +4,76 | R$ 96,85 | R$ 447 | −R$ 447 | +R$ 2.795 | +R$ 6.756 |
| Desligou, anual a até 60 dias do fim | atendimento humano: 1 mês grátis se religar | 150 / 150 | sem medida | R$ 210,57 − mês grátis | R$ 3.288 | −R$ 3.288 | −R$ 3.288 | −R$ 3.288 |
| Desligou, anual com mais de 60 dias | WhatsApp: plano de treino (proposta) | 1.395 / 155 | +0,88 (IC −2,66 a 4,41) | R$ 207,92 | R$ 986 | −R$ 986 | +R$ 1.552 | +R$ 1.552 |
| Total sem o cupom |  | 3.109 |  |  | R$ 4.721 | −R$ 4.721 | +R$ 1.060 | +R$ 5.020 |
| Amostra do em risco (mensal) | 30% por 3 meses, com 10% de resgate | 300 (dentro do em risco) | +3,65 / +7,77 | R$ 96,85 | R$ 1.086 | −R$ 1.086 | −R$ 25 | +R$ 1.172 |
| Desligou, mensal (no dia) | e-mail: pausa de até 60 dias | metade / metade | sem medida |  | menos de R$ 5 | não estimado |  |  |
| Não acordar; demais | nenhum contato; push semanal | 722; 9.705 |  |  | R$ 0 | só acompanhar |  |  |

- Proposta ao Conselho: aprovar uma rodada de teste de R$ 4.721, sem ampliar antes da leitura da semana 10. O saldo de 30 dias depende do WhatsApp, cujo ganho (religação, medido em e-mail e push) não se distingue de zero; sem ele, −R$ 1.478. Em jogo: R$ 431 mil de LTV em risco em 60 dias nos grupos com contato (R$ 111 mil no em risco), perda esperada e não receita garantida.
- ROI (saldo ÷ custo): −100% sem efeito, +22% com o de 30 dias, +106% com o de 52. Quem fica vale 3 meses de contribuição; a religação do anual, 12. O atendimento é 70% do custo, não tem ganho medido e só se paga com 11,8 p.p.: é custo de aprender.
- Orçamento: R$ 8.286 com todos os meses grátis (21% de R$ 40.000); pior caso com cupom, R$ 19.068 (48%). IA: R$ 68 na rodada, premissa de R$ 0,02 por pessoa até a cotação do provedor.
- KPIs: permanência em 30 e 60 dias contra o controle, ganho em p.p., religação, resgate, descadastro e payback. A semana 10 não amplia: ampliar só com as rodadas somadas, intervalo de 95% acima de zero e ganho acima do empate (proposta). Reavaliar todo mês.

*Fonte: Retorno por grupo, com os ganhos da campanha de agosto como hipótese. Canais, tetos e ofertas: enunciado, seção 03.*

Notas de quem apresenta:

- LTV em risco: contribuição ÷ churn mensal do plano em 2026 × chance de saída em 60 dias, pessoa a pessoa (decisão de 19/12). R$ 320 mil dos R$ 431 mil são dos que desligaram e vencem em breve. Conta aberta na aba "LTV em risco" da planilha de ROI.
- Payback com o efeito de 52 dias: 1,8 mês.
- Uma rodada sozinha quase não decide: se o ganho for real, o intervalo de 95% do desafio exclui zero em cerca de 16% das vezes em 30 dias e 42% em 52.
- Em caixa, a contribuição do WhatsApp só entra na renovação anual; sem ela, o desafio cobre R$ 3.242 dos R$ 4.721 em 3 meses.
- Onde reproduzir: src/retorno_grupos_s5.py, com as fórmulas em saidas/s5/retorno_grupos/retorno_por_acao.csv.

## 6 · O maior risco é ampliar antes de o efeito estar medido; cada risco tem um sinal e um plano B

![06_auc_renovacao](graficos/06_auc_renovacao.svg)

| Risco | Tamanho | Sinal de alerta | Plano B |
|---|---|---|---|
| Premissa mais frágil: o efeito de agosto não se repete | a rodada de R$ 4.721 sem retorno | tratados e controle com a mesma permanência em 30 dias | manter só o desafio e não ampliar |
| Limites do dado: a loja não informa o motivo; efeitos recortados depois do sorteio | segmentos e causas são hipóteses | o ganho some no controle novo | tratar tudo como teste; não inferir motivo |
| Acordar quem ficaria: o convite antecipar a saída | 1.564 convidados; 722 ficam de fora (R$ 12.570 por mês) | convidados ficando menos que o controle (IC 95%), ou 10 ou mais saídas no Não acordar em 60 dias (propostos) | parar o convite e manter o Não acordar sem contato |
| LGPD: base legal e consentimento por canal ainda pendentes | sem consentimento, as listas de contato encolhem | descadastro, reclamação, cadastro sem aceite | não ligar o envio antes das checagens (anexo) |
| Degradação do modelo, ou apoio em quem já desligou | AUC de 0,91 no total, 0,79 entre quem renova e 0,613 entre os mensais que renovam; nenhum alerta nos anuais perto da renovação | AUC de quem renova e não recebeu ação abaixo de 0,74 (limite proposto) | medir todo mês, com o controle ponderado, e retreinar |

- “Por que não dar cupom aos 2.071 em risco?” Se todos resgatassem, custaria R$ 74.432, acima do teto de R$ 40.000; e o cupom só supera o desafio com resgate abaixo de 4% (efeito de 30 dias) ou 8% (52 dias).
- Se a premissa mais frágil falhar: sem efeito só no WhatsApp, o saldo vai a −R$ 1.478; sem efeito nenhum, a −R$ 4.721, e a recomendação passa a ser medir antes de gastar mais.

*Fonte: Modelo no teste de 01/08/2026; ganhos da campanha de 10/08/2026, com intervalos largos.*

Notas de quem apresenta:

- Os riscos escolhidos são os que mudariam a recomendação se ocorressem.
- 10 saídas no Não acordar disparam por acaso em menos de 2% das vezes, com a taxa do teste (0,58%). No desafio, uma rodada só detecta dano de cerca de 4,3 p.p.
- A AUC não se mede só no controle: ele sai de quem já recebeu alerta ou desligou. Entram na conta quem ficou abaixo do limiar e o controle do em risco, com peso pelo tamanho do grupo que representa.
- Os ganhos de agosto são recortes feitos depois do sorteio: hipóteses a testar, não efeito comprovado.

## Anexo A · Diário de decisões

| Data | Decisão | Evidência que decidiu | Alternativa descartada | Quem defendeu | Quem decidiu |
|---|---|---|---|---|---|
| 13/12 | Nomes dos segmentos: os quatro atuais, sem subdividir os Distantes (mudou depois da devolutiva da semana 5) | devolutiva do Artefato 1: descrever pessoas pelo uso, antes do churn | rótulos de trabalho e subdivisão dos Distantes | — | Kiril, Claudinne, John e Leonardo |
| 16/12 | Modelo: Regressão logística atual, com a renovação desligada; a AUC entre quem ainda renova aparece ao lado da geral | teste de 01/08: AUC de 0,910 e precisão de 39,6% com a renovação, contra 0,872 e 31,2% sem ela | Manter sem a renovação (precisão 31,2%, recall 66,1%); boosting (AUC 0,923), mais difícil de explicar | Kiril | Kiril, Claudinne, John e Leonardo |
| 16/12 | Limiar: Percentil 80 da validação: 15,5% | validação de 01/05: alerta 20% dos pagantes e acha 65% das saídas | 20,7%, do modelo sem renovação | Kiril | Kiril, Claudinne, John e Leonardo |
| 16/12 | Grupos de risco: Os cinco acima, com a renovação como primeira divisão | teste de 01/08: 15,6% dos alertados saíram em 60 dias, contra 4,3% de quem renova sem alerta | Dividir os mensais em com e sem alerta, que separava pouco (13,4% × 10,1% de saída) | Kiril | Kiril, Claudinne, John e Leonardo |
| 16/12 | Prevenção: Desafio de treino; cupom só numa amostra de 300. Os ganhos de agosto são hipóteses | agosto, em quem estava em risco: desafio +2,1 p.p. (IC 95%: −1,7 a 6,0) de permanência em 30 dias; cupom +3,6 p.p. (IC 95%: −0,1 a 7,4), a um custo maior | Cupom para todos: com resgate total, passaria do teto de R$ 40 mil | Kiril | Kiril, Claudinne, John e Leonardo |
| 16/12 | Recuperação: Atendimento e 1 mês grátis (150), pausa e WhatsApp, todos em teste | agosto, em quem tinha desligado: religação +0,9 p.p. (IC 95%: −2,7 a 4,4) | Desafio ou cupom: em agosto, sem efeito distinguível de zero em quem tinha desligado | Kiril | Kiril, Claudinne, John e Leonardo |
| 16/12 | Retorno: 3 meses de contribuição; 12 meses na religação do anual; efeito zero, de 30 e de 52 dias; WhatsApp como cenário | a campanha de agosto foi medida até 52 dias; valor além de alguns meses seria extrapolação | Valor por toda a permanência | Kiril; Leonardo (WhatsApp) | Kiril, Claudinne, John e Leonardo |
| 16/12 | Teto: Conta o mês grátis de todos os atendidos: máximo de R$ 19.068, 48% dos R$ 40 mil | pior caso de R$ 19.068 no mês, 48% do orçamento de R$ 40.000 | Contar só o mês grátis esperado | John | Kiril e John |

*Fonte: Registro de decisões do grupo (decisoes.md), issues 15 e 50; evidências das saídas do modelo e da campanha.*

## Anexo · LGPD: seis checagens e duas lacunas

| Checagem | Critério verificável | Quem confere | Situação |
|---|---|---|---|
| 1. Finalidade e base legal | Registro escrito da finalidade (retenção de assinantes) e da base legal de cada canal: push, e-mail, WhatsApp e atendimento | Jurídico da Vitaliza | Pendente |
| 2. Consentimento por canal | Toda pessoa da lista de contato tem consentimento registrado no canal da ação; WhatsApp e ligação, com aceite explícito; consulta ao CRM antes de cada envio | CRM da Vitaliza | Pendente |
| 3. Forma de sair | Toda mensagem aprovada diz como parar de receber; o pedido vale para todos os canais e é respeitado antes do próximo envio | CRM e revisor do rascunho | Parcial |
| 4. Minimização | O contexto enviado ao modelo tem só segmento, score de expiração em 60 dias, atividades do último mês fechado, dias no período atual da assinatura, fase observada e grupo de risco, sem identificador e sem campo do cadastro; a oferta vai na instrução do rascunho, e o texto gerado não cita risco, score nem cancelamento | App (John) | Atendida |
| 5. Não discriminação | O modelo e as regras não usam idade, sexo, região nem saúde; a taxa de alerta por categoria é conferida a cada rodada, e uma diferença acima de 3 pontos entre categorias com mais de 1.000 pessoas é explicada (limite proposto, a confirmar) | Plano e #55 | Atendida no corte; repetir a cada rodada |
| 6. Dados com terceiros | Nenhum identificador nem lista de contato no repositório ou no prompt; contrato do provedor de IA com não retenção para treino e local de processamento informado | Repositório (higiene); jurídico da Vitaliza (contrato) | Parcial |
| 7. Lacuna: decisão automatizada | Quem perguntar por que recebeu, ou não, um contato tem como pedir revisão humana, e a Vitaliza explica o critério em linguagem simples (a LGPD prevê a revisão de decisões automatizadas, art. 20, a confirmar) | CRM e jurídico | Parcial |
| 8. Lacuna: dado de saúde no cadastro | Nenhum campo do texto livre do cadastro (objetivo_texto) entra em segmento, score, grupo ou mensagem; os retratos descrevem o que foi dito, e não decidem contato | Jurídico (classificação) | Atendida no desenho; classificação pendente |

*Fonte: Plano de intervenção. Não é parecer jurídico.*

## Anexo · Uso de IA no trabalho e no produto

| Onde | Ferramenta | O que fez | Como foi controlado |
|---|---|---|---|
| Análise, código e textos | agentes de programação (Claude Code e Codex) | ajudaram a escrever scripts, testes e rascunhos de texto a partir das issues; rodaram a reprodução e revisões locais de PR | os números saem de scripts versionados; as mudanças passam por pull request; decisão só com registro do grupo em decisoes.md |
| App: rascunho da mensagem | modelo de linguagem por API (gpt-4o-mini ou Gemini) ou modelo local | escreve a ação (desafio, pausa, atendimento ou push) a partir de segmento, score, grupo de risco, atividade e tempo de assinatura | não envia nada; não gera o convite por WhatsApp; o texto não pode citar score, risco nem cupom de desconto; a qualidade do texto ainda não foi avaliada |

*Fonte: Histórico do repositório; app/inferencia.py; docs/entregas/anexo_b_ia_s10.md.*

## Anexo · Quem responde por cada frente

| Frente | Dono | Revisor |
|---|---|---|
| Qualidade, exploração, clusterização e README | Leonardo | Kiril |
| Personas, deck e plano de intervenção | Kiril | Leonardo |
| Checagens de qualidade, campanha de agosto, executivo e retorno por grupo | Claudinne | John |
| Preparação, diagnóstico, valor, modelo e app | John | Claudinne |

*Fonte: Frentes do AGENTS.md, completadas com os donos das issues.*
