# Proposta de revisão conjunta da entrega final - case V1

Revisão técnica de 10/12/2026, solicitada por John e preparada com Codex a partir da `main` oficial, revisão `24bb9f604a985a2547f398190322b0282d9cff10`. Este documento registra propostas, evidências e pendências. Não é uma ata nem um aceite coletivo.

## Referência já definida

O case V1 é a referência, conforme confirmação de John nesta conversa. A base tem 14.753 pagantes em 30/09/2026; CAC de R$ 118 e orçamento de CRM de R$ 40 mil/mês vêm do enunciado oficial versionado. Não há pendência de escolher o case V2. A numeração da revisão local anterior não representa a versão do enunciado.

## Preservação das contribuições

- Preparação e frente financeira de John permanecem como fontes oficiais.
- O algoritmo, as oito dimensões, a seleção de k e os resultados da clusterização de Leonardo são preservados; o complemento exploratório antecede o ajuste.
- As personas e chaves de Kiril são preservadas. Descrições de comportamento entram na apresentação; novos nomes continuam propostas.
- As checagens de Claudinne e os documentos originais da S5 permanecem disponíveis.
- Os PDFs e o PowerPoint entregues na S5 não são sobrescritos. A revisão final é publicada separadamente em `saidas/s10/`.

## Método de revisão proposto para sábado

John compartilhou mensagens de Kiril de 10/12/2026 sugerindo discutir os ajustes em conjunto no sábado, para evitar uma narrativa fragmentada por divisão de slides. Isso é uma sugestão registrada, não uma reunião confirmada nem autorização para atribuir decisões a todos.

A proposta é revisar a história inteira na mesma sequência: assinantes → exploração → segmentos → modelo → público → intervenção → conta financeira → riscos. Cada ajuste deve ser confrontado com a fonte e discutido quanto ao efeito nos demais componentes. Uma alteração de público, por exemplo, exige atualizar coorte, sorteio, mensagem e ROI juntos.

Não há distribuição de donos por slide neste documento. Cada pessoa que de fato fizer uma conferência registra a evidência; o grupo decide conjuntamente o que entra no artefato. A revisão técnica prepara essa conversa e não a substitui.

## Matriz de ajustes e evidências

| Tema | Ajuste preparado | Evidência para discutir | Situação humana |
|---|---|---|---|
| Explorar antes de agrupar | Distribuições originais, quantis, ausências, zeros, extremos, categorias e correlações no notebook 08 e novo auxiliar | `dados/saidas/s5_exploracao/`; sem alterar o algoritmo de Leo | Pendente de interpretação conjunta |
| Descrever pelas pessoas | Uso e tempo de relacionamento antes de risco e valor no deck | Perfis de 2.783 / 4.315 / 4.793 / 2.862 pessoas; silhueta baixa preservada | Nomes descritivos são propostas |
| Evitar inferências indevidas | Vídeo não comprova treino em casa; baixa atividade não comprova efeito negativo de contato | Ressalvas já existentes nas personas e cartões da S5 | Conferir a linguagem final |
| Público e onboarding | Destacar os 75 elegíveis com pelo menos 90 dias, entre os 736 herdados | `resultados.json` da S10; regra original preservada | Decidir público antes de alterar a coorte |
| Mensagem do app | Persona, score, atividades e dias de assinatura entram no briefing | Código do app e teste de contexto; score não aparece no texto | Revisão editorial e da oferta pendente |
| Finanças | Custo e retorno da coorte separados de custo total de implantação | R$ 411,04 é cenário incremental herdado; horizonte, custo de IA e efeito transportado são hipóteses | Confirmar premissas e escolha do piloto |
| Autoria e decisões | Separar registros técnicos de deliberações do grupo | Anexos A/B; PRs e comentários reais | Não preencher aceite retroativo |

## Decisões ainda necessárias

1. Nomes finais e interpretação dos segmentos; as chaves históricas continuam no código.
2. Público da intervenção: persona inteira ou um critério explícito de onboarding. Mudar o critério exige recalcular os resultados.
3. Caminho, threshold, custo dos erros e oferta; o corte herdado de 20,67% é o percentil 80 na validação, não uma nova decisão coletiva.
4. Horizonte de três meses adicionais, R$ 400 de preparação/revisão e R$ 0,02 de IA por tratado. O efeito geral de agosto não comprova efeito nos elegíveis.
5. Evidência das discussões reais de precisão/recall e threshold das aulas. Não foram inventadas falas ou decisões anteriores.
6. Cobertura dos requisitos técnicos do case V1: a proposta atual usa regressão logística; comparações com árvores/ensembles, valor adicional de texto/imagem e calibração do score não estão demonstradas neste complemento.

## Registro de validação humana e PR

Kiril informou, na mensagem compartilhada por John, que César avaliará os PRs e as validações humanas. Tratamos isso como contexto fornecido, sem substituir a rubrica oficial nem afirmar uma confirmação direta do professor.

Para cada conferência real, registrar:

| Data real e pessoa | Afirmação ou ajuste | Fonte, célula ou fórmula conferida | Resultado e correção | Discussão/PR |
|---|---|---|---|---|
| 12/12/2026, Claudinne | Código, totais, churn, ROI e publicação de evidências | Testes, agregados, executivo, planilha e diff | Registrou números que conferiu e pediu ajustes antes do merge | [Comentário no PR #12](https://github.com/leonardomoraesmendes/vitaliza/pull/12#issuecomment-7657161979) |

Testes, reexecuções e revisão do assistente são evidências técnicas. Não devem ser rotulados como validação humana. Um clique de aprovação no GitHub também não documenta, por si só, qual número ou interpretação foi conferido.

## Situação do histórico

Os PRs #5, #6, #7 e #9 estão integrados à `main` oficial. Menções antigas a revisão ainda pendente devem ser lidas com a data do documento. O PR #11 trata referências e hashes dos PDFs históricos e permanece separado deste trabalho; não altera as métricas analíticas.
