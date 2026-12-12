# Método e evidências — Vitaliza V1

Proposta para revisão conjunta, 10/12/2026. Referência: main oficial 24bb9f6. O case V1 foi confirmado por John; não há troca de referência pendente.

## 1. Explorar antes de agrupar

Preparação oficial preservada: exclusão de contas de teste, reconstrução do histórico, normalização de fusos e deduplicação. Os 9.383 treinos duplicados são tratados pela regra existente. Nenhum arquivo bruto foi alterado.

As tabelas de exploração descrevem candidatas e oito dimensões com ausências, zeros, percentis, caudas e correlações. Frequência e posts consideram exposição ao cadastro; ausência de treino não vira automaticamente erro. Há 759 sem treino em 90 dias, 177 sem treino observado em 2026 e 1.938 com tendência incompleta. A taxa de dias ativos é dividida por min(90, dias desde cadastro + 1).

Fontes: notebook 08; src/exploracao_assinantes_s5.py; anexos/exploracao/variaveis_antes_do_kmeans.csv, categorias_assinantes.csv, redundancias.csv e tratamentos.csv. Histogramas completos em Exploracao_visual.html.

## 2. Pessoas e limites dos segmentos

| Segmento histórico | Pessoas | Comportamento observado | Limite de interpretação |
|---|---|---|---|
| Adormecidos | 2.783 | Mediana de 2 dias ativos/90 e 36,75 dias de recência | Pouco uso não prova rejeição ao contato |
| Rotina em casa | 4.315 | 24 dias ativos/90 e 85,7% de vídeo | Vídeo não demonstra localização |
| Rua e ritmo | 4.793 | 26 dias ativos/90 e 19,2% de vídeo | Nome não prova motivação |
| Novatos | 2.862 | 38 dias de assinatura e 32,4% de frequência relativa | 492 já têm ao menos 90 dias |

K-Means de Leonardo mantido: oito dimensões, imputação registrada, log, corte p1/p99 e padronização. k=4 combina estabilidade (ARI médio 0,990) e tamanho dos grupos; não maximiza a silhueta. Silhueta 0,169 indica separação fraca. Ward na amostra de 6.000 tem ARI 0,630 contra K-Means: há concordância parcial, não validação de uma verdade única. Nomes e subdivisões precisam de deliberação real.

Fontes: src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, varredura_k.csv, centros_padronizados.csv e resumo.json. Gráficos: cotovelo.svg, silhueta.svg e centros.svg.

## 3. Saída como desdobramento

Em setembro, 714 dos 14.319 pagantes iniciais expiraram (4,99%); isso difere de renovação desligada e do churn médio de referência. Última cobrança aprovada anterior à expiração, líquida e mensalizada, soma R$20.797,77: valor associado, não receita futura perdida garantida.

A regressão usa sete cortes de março/2025 a março/2026 (84.633 observações pessoa-corte), validação maio/2026 e teste agosto/2026. Entradas: mensal, loja, log de tempo do vínculo, log de atividades do mês anterior e proximidade do aniversário anual (proxy). Mesma pessoa pode aparecer em mais de um corte; não tratar as linhas como clientes independentes.

O desfecho é expiração em 60 dias; o threshold herdado é o percentil 80 da validação (20,667%). No teste: 14.032 pessoas, 1.469 saídas, 3.112 alertas e 971 acertos; precisão 31,20%, recall 66,10% e AUC 0,8718. Isso mede previsão, não resposta ao contato. Calibração, custo dos erros e deterioração temporal exigem revisão antes de uso operacional.

Fonte executável: src/analise_s10.py; notebook 09; anexos/resultados_agregados.json.

## 4. Intervenção e economia condicionais

Campanha de agosto: denominador mantém todos os 14.120 alocados. Expirações em 30 dias a partir de 10/08/2026 10h. Controle 195/3.579 (5,45%); desafio 181/3.515 (5,15%). Ganho absoluto 0,299 p.p., intervalo de Wald 95% [-0,743; 1,342] p.p. Intervalos exploratórios sem ajuste por múltiplas comparações. Conferir a alocação original e possíveis diferenças de exposição. A ausência de efeito sobre o uso não foi demonstrada.

Coorte demonstrativa: Novatos com score acima do threshold, 736 elegíveis, 75 com ao menos 90 dias. Sorteio reproduzível 368/368, sem envio. Esse público, o threshold e a oferta continuam propostas. Não presumir que todo elegível está em onboarding.

Hipóteses do ROI: R$400 de preparação, R$0,01 de e-mail e R$0,02 de IA por tratado; contribuição média R$31,3047/mês; três meses adicionais. Custo R$411,04. Aplicar o efeito geral de agosto resulta em saldo central de -R$307,67 e ROI -74,85%; equilíbrio em 1,189 p.p. O intervalo transportado é sensibilidade, não previsão desta coorte. Tecnologia completa, transporte do efeito e horizonte não estão validados. Planilha ROI preservada da revisão local e sujeita a revisão humana.

Fontes: anexos/ROI_Vitaliza.xlsx; notebook 09. CAC V1 R$118 e teto CRM R$40 mil/mês não são custos medidos deste piloto.

## 5. Decisões e revisão humana

Anexos A/B distinguem operação técnica, evidência automatizada e aceite humano. Este PR não produz commits dos colegas nem registra conferência humana inexistente. A sugestão de revisar juntos no sábado ainda não comprova reunião ou decisões realizadas.

Permanecem: nomes/subdivisões, interpretação final, público, threshold, oferta, custos, causas de divergências de chargeback/cadastro/preço e impacto da campanha no uso. Se for preciso confirmar um requisito de avaliação com o professor, registrar pergunta e resposta reais. Ver docs/entregas/revisao_conjunta_s10.md e conferencia_sugestoes_kiril_s10.md.
