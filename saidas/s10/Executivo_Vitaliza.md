# Vitaliza — executivo para revisão

Case V1 | 10/12/2026 | Proposta sujeita a revisão do grupo

## Conhecer os assinantes vem primeiro

Os 14.753 pagantes no corte de 30/09/2026 apresentam quatro padrões de uso. A segmentação combina frequência, intensidade, recência, tendência, modalidade, atividade social e tempo de assinatura. Os grupos apoiam hipóteses de serviço; não demonstram motivos pessoais.

| Padrão observado | Pessoas | Evidência central |
|---|---|---|
| Baixa atividade | 2.783 (18,9%) | Mediana de 2 dias ativos em 90 e recência de 36,75 dias |
| Predomínio de vídeo | 4.315 (29,2%) | 24 dias ativos/90 e 85,7% de vídeo |
| Predomínio ao ar livre | 4.793 (32,5%) | 26 dias ativos/90 e 19,2% de vídeo |
| Menor tempo de assinatura | 2.862 (19,4%) | 38 dias de assinatura e frequência relativa de 32,4% |

Esses rótulos descritivos são propostos; as chaves históricas são preservadas. Vídeo não prova treino em casa; a persona Novatos inclui 492 pessoas com pelo menos 90 dias. As necessidades de cada grupo devem ser discutidas, sem presumir que pouco uso identifica quem será prejudicado pelo contato.

## O que a exploração acrescentou

A preparação já tratava problemas reais, incluindo 9.383 treinos duplicados. O complemento mostra distribuição, ausências, extremos e relações entre variáveis antes do agrupamento. Frequência é ajustada à janela de cadastro. Há 759 pessoas sem treino em 90 dias e 1.938 com janela insuficiente para comparar tendência.

Os grupos são estáveis nas reamostras (ARI médio 0,990), mas pouco separados (silhueta 0,169). A concordância parcial com Ward (ARI 0,630) reforça que se trata de uma leitura exploratória de comportamentos contínuos. O número de grupos não deve ser defendido apenas por uma métrica.

Fontes: notebook 08; src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, exploracao_resumo.json, varredura_k.csv e resumo.json.

<!-- pagebreak -->

# Retenção: decisão ainda condicional

## Prever saída não mede efeito de contato

Em setembro, 714 dos 14.319 pagantes iniciais expiraram: churn de 4,99% no mês. As últimas cobranças líquidas mensalizadas associadas somam R$20,8 mil, sem equivaler a perda futura garantida. Renovação desligada é outro indicador.

O modelo temporal identifica expiração em 60 dias. No teste de agosto, precisão de 31,2%, recall de 66,1% e AUC de 0,872. O threshold de 20,67% vem do percentil 80 da validação; custo dos erros e escolha operacional ainda precisam de debate.

## O piloto precisa justificar público e investimento

O recorte demonstrativo reúne 736 pessoas da persona Novatos, incluindo 75 com pelo menos 90 dias de assinatura. A divisão 368/368 é simulação e nenhum contato foi enviado. Se o objetivo for onboarding, o filtro precisa ser revisto e as contas refeitas.

Na campanha de agosto, desafio teve 5,15% de expirações contra 5,45% no controle em 30 dias: diferença de 0,299 p.p., intervalo exploratório de -0,743 a 1,342 p.p. A incerteza inclui dano. O efeito sobre uso e seu transporte para a nova coorte não foram demonstrados.

Com as hipóteses herdadas de R$411,04 de custo e três meses adicionais de contribuição, o saldo central é -R$307,67; o equilíbrio exige 1,189 p.p. de ganho. Esse custo não cobre toda a tecnologia. A escolha de testar para aprender, apesar do saldo central negativo, exigiria decisão explícita do grupo.

## O que levar à discussão conjunta

Validar os nomes e necessidades dos segmentos; decidir público, caminho, threshold, oferta e custos; conferir os números no código e na planilha; registrar a revisão humana e as decisões reais nos anexos A/B e nos comentários do PR. A proposta de sábado permite revisar a narrativa inteira, mas não é apresentada como reunião já realizada.

Fontes: notebook 09; src/analise_s10.py; anexos/resultados_agregados.json; anexos/ROI_Vitaliza.xlsx. Pendências detalhadas em docs/entregas/revisao_conjunta_s10.md e conferencia_sugestoes_kiril_s10.md.
