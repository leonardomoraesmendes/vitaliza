# Registro técnico — proposta S10

Executado pelo assistente em 10/12/2026 sobre a main oficial 24bb9f6. Este registro não equivale a peer review ou aceite do grupo.

| Verificação | Resultado observado | Limite |
|---|---|---|
| Reprodução integrada | Frentes S5, exploração, análise S10 e exportadores concluídos | Requer originais autorizados e histórico Git |
| Testes | 54 aprovados: 50 existentes e 4 contratos do app | Não certificam interpretação ou efeito causal |
| Notebook 09 | Todas as células de código executadas | Publicado sem saídas, conforme AGENTS.md |
| App por HTTP local | Interface e perfil responderam; controle e fora do piloto bloquearam; ID inválido retornou 404 | Não foi feito envio de mensagens |
| Inferência real | Qwen2.5-0.5B-Instruct Q4, llama.cpp CPU, 358 tokens de entrada e 20 de saída | Exemplo não comprova personalização útil nem qualidade de todos os textos |
| Documentos | Deck 6 páginas; executivo 2; método 2; anexos A/B 1 página cada, renderizados e inspecionados | Revisão do assistente; leitura humana pendente |
| Preservação | Preparação, clusterização e artefatos históricos S5 com bytes iguais à base | Textos correntes tiveram correções identificáveis no diff |
| Privacidade | Novos agregados sem IDs individuais; notebooks sem saídas; dados e mapa de perfis fora do Git | A política de publicar saídas embutidas exige decisão específica |

Texto real gerado no teste: “Então, você gostaria de experimentar um desafio guiado de treino?”. O briefing recebeu persona, score, atividades e tempo de assinatura. O resultado passou pelas restrições automáticas de formato; a utilidade editorial permanece sujeita a revisão humana.

Ambiente: macOS, Python 3.14.9, scikit-learn 1.9.1, NumPy 2.5.4, pandas 3.1.0, PyArrow 26.0.0, ReportLab 4.4.9 e pypdf 7.0.0. As dependências usadas foram instaladas no ambiente temporário de validação, sem alteração do Python do sistema. O fluxo foi escrito em Python/HTML; não foi executado em Windows ou Linux.

A revisão editorial conferiu repetição, dispersão e ambiguidade: o executivo concentra os achados, o método concentra as fórmulas e limites, os anexos separam decisões e revisão humana. A documentação histórica foi preservada; a fusão física de documentos semelhantes continua parcial e deve ser discutida com os autores.

Permanecem os limites da matriz de Kiril e da revisão conjunta: causas das divergências, impacto da campanha sobre o uso, comparações adicionais de modelos, calibração e ganho de texto/imagem não foram demonstrados. Não declarar a entrega aprovada nem a rubrica integralmente atendida por causa destes testes.

## Conferência de 12/12/2026 após a revisão de Claudinne

A reprodução da S5 e a análise da S10 foram reexecutadas em uma cópia isolada do PR. Os 54 testes passaram. Os agregados anteriores foram reconciliados com a nova execução. A [comparação com a regra de vencimento](entrega_s10.md#comparação-com-a-regra-de-vencimento) entrou como evidência adicional.

Os documentos da S5, o exportador histórico e o manifesto retornaram à versão da base do PR. Os três artefatos históricos bateram com seus hashes. Em pasta temporária, os dois PDFs regenerados reproduziram o texto de todas as páginas arquivadas. O registro de submissão da S5 deve ser lido com a data da etapa histórica.
