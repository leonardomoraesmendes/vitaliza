# Entrega S10 — proposta sobre o case V1

A S10 usa o [enunciado V1](../enunciado.md) e o retrato de 14.753 pagantes ativos em 30/09/2026. A análise compara formas de prever a saída e simula o resultado econômico de diferentes ofertas. O público e a intervenção foram decididos pelo grupo em 16/12/2026 ([registro](../../decisoes.md)) e estão detalhados no [plano de intervenção](plano_intervencao.md).

## Leitura

- [Executivo](../../saidas/executivo/Executivo_Vitaliza.pdf): achados sobre os assinantes, o limite do modelo e a proposta.
- [Deck ao Conselho](../../saidas/deck/Deck_Vitaliza.pdf) e [HTML com as notas de quem apresenta](../../saidas/deck/Deck_Vitaliza.html).
- [Plano de intervenção](plano_intervencao.md) e [planilha de ROI](../../saidas/deck/ROI_Vitaliza.xlsx), com o LTV em risco.
- [Método e comparação de ofertas](../../saidas/s10/anexos/Metodo_e_evidencias.pdf) e [agregados](../../saidas/s10/anexos/resultados_agregados.json).
- [Histogramas](../../saidas/s10/anexos/exploracao/Exploracao_visual.html), [cotovelo](../../saidas/s10/anexos/exploracao/cotovelo.svg), [silhueta](../../saidas/s10/anexos/exploracao/silhueta.svg) e [centros](../../saidas/s10/anexos/exploracao/centros.svg).
- [Evidências de validação](validacao_tecnica_s10.md) e [decisões do grupo](../../decisoes.md).
- [Referências das sugestões de Kiril](conferencia_sugestoes_kiril_s10.md), [Anexo A](anexo_a_decisoes_s10.md) e [Anexo B](anexo_b_ia_s10.md).

**Planilha de ROI da versão anterior.** O arquivo `saidas/s10/anexos/ROI_Vitaliza.xlsx` preserva a simulação histórica do piloto com Recém-chegados.

## Reproduzir e conferir

Seguir o README para instalar requirements.txt e obter os originais autorizados. Executar `python src/reproduzir_entrega_s10.py`; isso refaz as frentes da S5, os testes, a análise S10 e os documentos. Os notebooks 08 e 09 apresentam o raciocínio e são publicados sem saídas, conforme AGENTS.md. Tabelas e gráficos agregados são publicados separadamente. Dados individuais e o mapeamento dos códigos do aplicativo ficam em dados/, fora do Git.

Depois de reproduzir a S10, execute `python app/app_vitaliza.py`. Ao consultar um perfil, o app lê as variáveis de `dados/processados/s10/perfis_modelo.csv` e calcula o risco com os coeficientes e o limiar de `dados/saidas/s10/modelo_renovacao.json`. Esses arquivos permanecem locais. O app mostra o grupo calculado pelas regras do retorno (#51) e a posição em relação ao limiar. Os três exemplos mostram o desafio de treino, o bloqueio de “Não acordar” e o bloqueio da oferta de WhatsApp ainda em definição. A geração produz somente um rascunho. O sorteio dos tratados e o envio ficam fora do app.

Para testar com perfis inventados, use `python app/app_vitaliza.py --demo-sintetica`. O modo sintético permite gerar um rascunho de desafio via API compatível com o endpoint de chat, configurada por `VITALIZA_LLM_URL` e `VITALIZA_LLM_MODELO`. Com `GEMINI_API_KEY` no ambiente, o app usa a API Gemini do projeto associado à chave. Como alternativa, com apenas `OPENAI_API_KEY`, o app usa por padrão o endpoint de chat da OpenAI e o modelo `gpt-4o-mini`. Uma configuração explícita de URL e modelo tem precedência. O briefing leva segmento, score, atividades, dias do período atual, fase observada e grupo de risco. Código do perfil, nome e contato ficam no app.

## Modelo de saída em 60 dias

O teste de 01/08/2026 acompanha **14.032 pagantes** e **1.469 expirações**. A regressão com renovação capturou 75 expirações a mais e gerou 547 alarmes falsos a menos que a regressão anterior, nos limiares escolhidos na validação. Entre os mensais que ainda renovavam, a AUC ficou em 0,613. É nesse recorte que o modelo precisa distinguir quem pode precisar de prevenção mesmo sem ter desligado a renovação.

O treino usa as mesmas coortes bimestrais de março/2025 a março/2026. A validação de 01/05/2026 define o limiar pelo percentil 80 da pontuação de cada modelo. Empates no limiar podem elevar o número de alertas. As variáveis usam informação disponível antes da previsão. A renovação vem do último evento relevante do período vigente, com cancelamento web como desligamento e ausência de evento como renovação ligada. O volume de treino vem do último mês completo, com zero para quem não tem linha. A idade do assinante, sexo e região ficam fora. As árvores usam as mesmas variáveis da regressão com renovação. A regressão com renovação segue como modelo escolhido para o risco.

| Modelo | Limiar | Alertas no teste | AUC na validação | AUC no teste | Precisão | Recall | AUC entre quem renova | AUC entre mensais que renovam |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logística sem renovação | 20,7% | 3.112 | 0,847 | 0,872 | 31,2% | 66,1% | 0,767 | 0,561 |
| Logística com renovação | 15,5% | 2.640 | 0,893 | 0,910 | 39,6% | 71,2% | 0,792 | 0,613 |
| Árvore de decisão | 16,2% | 5.225 | 0,885 | 0,898 | 25,0% | 88,9% | 0,763 | 0,551 |
| Boosting | 16,0% | 2.778 | 0,898 | 0,918 | 39,4% | 74,5% | 0,811 | 0,620 |

### Matriz de confusão no teste

| Modelo | Saídas capturadas | Saídas sem alerta | Permanências com alerta | Permanências sem alerta |
|---|---:|---:|---:|---:|
| Logística sem renovação | 971 | 498 | 2.141 | 10.422 |
| Logística com renovação | 1.046 | 423 | 1.594 | 10.969 |

### Importância e erros

A importância mede a queda de AUC no teste ao retirar uma variável e reajustar a regressão no treino. Um valor negativo indica ganho ao retirar a variável neste teste. O valor mede contribuição preditiva no conjunto de variáveis.

| Variável retirada | Queda de AUC |
|---|---:|
| Assinatura mensal | 0,0603 |
| Renovação desligada no mensal | 0,0219 |
| Anual a até 60 dias do aniversário aproximado | 0,0159 |
| Tempo de assinatura | 0,0127 |
| Renovação desligada no anual perto do aniversário | 0,0111 |
| Treinos no mês anterior | 0,0038 |
| Cobrança pela loja | 0,0006 |
| Renovação desligada no anual longe do aniversário | -0,0001 |

| Plano no teste | Renovação | Pagantes | Expirações | Permanências com alerta | Expirações sem alerta |
|---|---|---:|---:|---:|---:|
| Mensal | Desligada | 237 | 232 | 5 | 0 |
| Anual perto | Desligada | 549 | 525 | 24 | 0 |
| Anual longe | Desligada | 1.561 | 1 | 0 | 1 |
| Mensal | Ligada | 5.509 | 612 | 1.565 | 323 |
| Anual perto | Ligada | 797 | 90 | 0 | 90 |
| Anual longe | Ligada | 5.379 | 9 | 0 | 9 |

A reprodução gera as métricas em `dados/saidas/s10/modelo_renovacao.json`. Para classificar a carteira do corte na #54, a base local `dados/processados/s10/risco_modelo.csv` traz o estado de renovação, o plano, a proximidade do aniversário anual, as atividades e o score. O limiar está em `logistica_renovacao.limiar` no JSON, e o app usa o mesmo modelo e o mesmo limiar (#57).

## Referência da versão anterior

No teste de 01/08/2026, foram avaliadas as mesmas 14.032 pessoas, com 1.469 expirações em 60 dias. A regra sinaliza todo plano mensal e todo plano anual a até 60 dias do aniversário aproximado.

| Método | Alertas | Expirações entre os alertas | Precisão | Recall | AUC ROC |
|---|---:|---:|---:|---:|---:|
| Regra de vencimento | 7.092 | 1.459 | 20,57% | 99,32% | 0,7724 |
| Regressão logística sem renovação, limiar de 20,67% | 3.112 | 971 | 31,20% | 66,10% | 0,8718 |

A regressão ordenou melhor o risco pela AUC. No limiar original, concentrou mais expirações por alerta e cobriu uma parcela menor das 1.469 expirações. Para igualar o volume, um sorteio uniforme de 3.112 entre os 7.092 alertas empatados da regra capturaria em média cerca de 640 expirações (3.112 × 1.459 ÷ 7.092), ante as 971 da regressão. Essa comparação mede previsão. A escolha de contato ainda exige avaliar o valor esperado da intervenção. A janela de desfecho se sobrepõe à campanha de 10/08, então as métricas descrevem a população sob as condições observadas no período. [Resultados agregados](../../saidas/s10/anexos/resultados_agregados.json)

A regra de vencimento abrangeu quase todas as expirações. O modelo ajuda a ordenar o risco quando há capacidade para contatar apenas parte da base. Para os anuais, o aniversário aproxima a data de renovação.

Os 736 alertas em Distantes e os 736 em Recém-chegados são uma coincidência de contagem. A recontagem dos 14.753 perfis distintos, pelo mesmo limiar, produziu 736 de 2.783 Distantes (26,4%) e 736 de 2.862 Recém-chegados (25,7%). A regra do piloto aplica o filtro de persona Recém-chegados depois do limiar.

## Limites materiais

A silhueta baixa impede tratar os segmentos como tipos naturais de pessoas. Dos 736 elegíveis herdados, 75 já têm pelo menos 90 dias. Previsão de saída, resposta ao contato e valor financeiro são medidas distintas. Efeito de agosto em outra coorte, custos e horizonte de três meses continuam hipóteses. Calibração e ganho de texto/imagem não estão demonstrados por este complemento.

O método compara desafio e cupom nos mesmos 368 convites simulados. Para o cupom, o desconto do V1 entra conforme o plano. Variamos a taxa de resgate em 0%, 10% e 100% mantendo o efeito pontual de agosto fixo. A taxa real de resgate não foi observada, e os intervalos dos braços tratados incluem zero. As contas supõem três meses adicionais de contribuição. [Método e cenários](../../saidas/s10/anexos/Metodo_e_evidencias.md)
