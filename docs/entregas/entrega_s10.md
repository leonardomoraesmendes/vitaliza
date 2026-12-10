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

## Limites materiais

A silhueta baixa impede tratar os segmentos como tipos naturais de pessoas. Dos 736 elegíveis herdados, 75 já têm pelo menos 90 dias. Previsão de saída, resposta ao contato e valor financeiro são medidas distintas. Efeito de agosto em outra coorte, custos e horizonte de três meses continuam hipóteses. Comparações adicionais de modelos, calibração e ganho de texto/imagem não estão demonstrados por este complemento.

Cada pessoa deve registrar sua própria contribuição e sua conferência real no PR. A automação não preenche revisão humana, decisões coletivas ou confirmação do professor. Não foi feito merge nem envio de contatos.
