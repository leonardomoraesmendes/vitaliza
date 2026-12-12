# Entrega S10 — proposta sobre o case V1

A proposta parte da main oficial 24bb9f6, preservando a preparação de John, a clusterização de Leonardo, as personas de Kiril e a qualidade de Claudinne. As entregas históricas da S5 ficam intactas. O case V1 foi confirmado por John; as propostas de público e intervenção ainda precisam do grupo.

## Leitura

- [Executivo de duas páginas](../../saidas/s10/Executivo_Vitaliza.pdf): achados sobre os assinantes e implicações condicionais.
- [Deck de seis slides](../../saidas/s10/Board_Vitaliza.pdf) e [HTML com notas](../../saidas/s10/Board_Vitaliza.html).
- [Método e evidências](../../saidas/s10/anexos/Metodo_e_evidencias.pdf), [ROI](../../saidas/s10/anexos/ROI_Vitaliza.xlsx) e [agregados](../../saidas/s10/anexos/resultados_agregados.json).
- [Histogramas](../../saidas/s10/anexos/exploracao/Exploracao_visual.html), [cotovelo](../../saidas/s10/anexos/exploracao/cotovelo.svg), [silhueta](../../saidas/s10/anexos/exploracao/silhueta.svg) e [centros](../../saidas/s10/anexos/exploracao/centros.svg).
- [Conferência das sugestões de Kiril](conferencia_sugestoes_kiril_s10.md), [revisão conjunta](revisao_conjunta_s10.md), [Anexo A](anexo_a_decisoes_s10.md) e [Anexo B](anexo_b_ia_s10.md).

## Reproduzir e conferir

Seguir o README para instalar requirements.txt e obter os originais autorizados. Executar `python src/reproduzir_entrega_s10.py`; isso refaz as frentes da S5, os testes, a análise S10 e os documentos. Os notebooks 08 e 09 apresentam o raciocínio e são publicados sem saídas, conforme AGENTS.md. Tabelas e gráficos agregados são publicados separadamente. Dados individuais e o mapeamento dos códigos do aplicativo ficam em dados/, fora do Git.

O app usa `python app/app_vitaliza.py` e lê os perfis gerados. Geração depende de API local configurada em VITALIZA_LLM_URL e VITALIZA_LLM_MODELO. Não envia mensagens. Público fora de Convite é bloqueado; o briefing considera persona, score, uso e tempo de assinatura e o texto não deve expor score ou prometer resultados.

## Comparação com a regra de vencimento

No teste de 01/08/2026, foram avaliadas as mesmas 14.032 pessoas, com 1.469 expirações em 60 dias. A regra sinaliza todo plano mensal e todo plano anual a até 60 dias do aniversário aproximado.

| Método | Alertas | Expirações entre os alertas | Precisão | Recall | AUC ROC |
|---|---:|---:|---:|---:|---:|
| Regra de vencimento | 7.092 | 1.459 | 20,57% | 99,32% | 0,7724 |
| Regressão logística, limiar de 20,67% | 3.112 | 971 | 31,20% | 66,10% | 0,8718 |

A regressão ordenou melhor o risco pela AUC. No limiar atual, concentrou mais expirações por alerta e cobriu uma parcela menor das 1.469 expirações. Para igualar o volume, um sorteio uniforme de 3.112 entre os 7.092 alertas empatados da regra capturaria em média cerca de 640 expirações (3.112 × 1.459 ÷ 7.092), ante as 971 da regressão. Essa comparação mede previsão. A escolha de contato ainda exige avaliar o valor esperado da intervenção. A janela de desfecho se sobrepõe à campanha de 10/08, então as métricas descrevem a população sob as condições observadas no período. [Resultados agregados](../../saidas/s10/anexos/resultados_agregados.json)

## Limites materiais

A silhueta baixa impede tratar os segmentos como tipos naturais de pessoas. Dos 736 elegíveis herdados, 75 já têm pelo menos 90 dias. Previsão de saída, resposta ao contato e valor financeiro são medidas distintas. Efeito de agosto em outra coorte, custos e horizonte de três meses continuam hipóteses. Comparações adicionais de modelos, calibração e ganho de texto/imagem não estão demonstrados por este complemento.

O desafio é o cenário de uma ação sem desconto. O cupom teve a maior estimativa pontual sobre expiração em 30 dias e tem custo de oferta próprio. Os intervalos dos braços tratados incluem zero. O efeito observado em 30 dias baliza a sensibilidade do ROI, que supõe três meses adicionais de contribuição.

Cada pessoa deve registrar sua própria contribuição e sua conferência real no PR. A automação não preenche revisão humana, decisões coletivas ou confirmação do professor. Não foi feito merge nem envio de contatos.
