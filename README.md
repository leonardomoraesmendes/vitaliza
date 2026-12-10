# Vitaliza - case V1

Projeto do Módulo 2 do MBA Inteli. A Vitaliza e os dados são fictícios. A referência é o case V1: 14.753 pagantes em 30/09/2026 e CAC de R$ 118. O projeto prepara os dados, conhece os assinantes e estuda uma intervenção de retenção com risco, efeito, custo e incerteza explícitos.

## Estado e leitura

- **S5 preservada:** [entrega coletiva](docs/entregas/entrega_coletiva_s5.md), [segmentação de Leonardo](docs/entregas/clusterizacao_s5.md), [personas de Kiril](docs/entregas/personas_s5.md) e [checagens de Claudinne](docs/entregas/qualidade_claudinne_s5.md).
- **Final proposta para revisão conjunta:** [executivo de 2 páginas](saidas/s10/Executivo_Vitaliza.pdf), [deck HTML](saidas/s10/Board_Vitaliza.html), [PDF](saidas/s10/Board_Vitaliza.pdf) e [evidências](saidas/s10/anexos/Metodo_e_evidencias.pdf).
- **Discussão e peer review:** [ajustes pendentes](docs/entregas/revisao_conjunta_s10.md), [conferência da planilha de Kiril](docs/entregas/conferencia_sugestoes_kiril_s10.md), [Anexo A](docs/entregas/anexo_a_decisoes_s10.md) e [Anexo B](docs/entregas/anexo_b_ia_s10.md).

A proposta não representa aprovação do grupo. O case V1 já foi confirmado por John. O estado de submissão no Adalove não é inferido do GitHub. Os PDFs e o PowerPoint originais da S5 permanecem intactos como registros históricos; textos antigos sobre submissão não comprovam o estado atual.

## O que os dados ensinam

Há quatro padrões de uso com 2.783, 4.315, 4.793 e 2.862 pessoas. Frequência, modalidade e tempo de relacionamento orientam a descrição; não comprovam motivação individual. A silhueta próxima de 0,169 indica baixa separação. Renovação desligada, score de saída e efeito de um contato são medidas diferentes.

O recorte demonstrativo seleciona 736 pessoas da persona Novatos, incluindo 75 com pelo menos 90 dias de assinatura. Público, threshold, oferta e premissas financeiras precisam de discussão conjunta.

## Organização

| Caminho | Função |
|---|---|
| docs/ | Enunciado, dicionário, método e registros de revisão |
| dados/brutos/ | Originais autorizados, somente leitura e fora do Git |
| dados/processados/ e dados/saidas/ | Intermediários e evidências individuais gerados por código, fora do Git |
| src/ | Preparação, exploração, agrupamento, modelo e reprodução |
| notebooks/ | Roteiros de estudo e conferência; sem saídas individuais no Git |
| saidas/s5/ | Artefatos históricos preservados |
| saidas/s10/ | Proposta final e evidências agregadas |
| app/ | Interface e API locais, sem disparo de mensagens |
| tests/ | Verificações técnicas, que não substituem revisão humana |

## Executar

Use Python 3.14. O fluxo principal usa bibliotecas Python e não depende de comandos exclusivos de macOS. requirements.txt é a fonte única de versões; os três arquivos antigos apenas encaminham para ele, preservando compatibilidade.

```sh
python -m venv .venv
```

Ative o ambiente pelo procedimento do seu sistema e instale:

```sh
python -m pip install -r requirements.txt
```

Baixe os originais do curso com acesso autorizado e coloque os CSVs e atividades.parquet em dados/brutos/, conforme o [dicionário](docs/dicionario_dados.md). Os dados não acompanham o clone público. Os heatmaps são usados nas frentes específicas de imagem; a reprodução atual S5/S10 não requer extraí-los.

```sh
python src/reproduzir_entrega_s10.py
```

O comando refaz as frentes oficiais da S5, a exploração anterior ao K-Means, a análise S10 e os artefatos agregados. Só S5: `python src/reproduzir_entrega_s5.py`. Testes: `python -m unittest discover -s tests -v`.

O clone deve conter o histórico Git: a conferência S5 consulta commits de referência. Os originais nunca são sobrescritos. Resultados individuais permanecem na pasta ignorada de dados.

## Aplicativo local

Após a reprodução:

```sh
python app/app_vitaliza.py
```

Abra o endereço local impresso. Consulta e bloqueios usam a base gerada. Para gerar uma mensagem, configure VITALIZA_LLM_URL com uma API local compatível com chat completions e VITALIZA_LLM_MODELO com o nome servido. O aplicativo não instala runtime de IA nem envia mensagens. O texto deve ser revisto por uma pessoa.

## Contribuir e revisar

Cada integrante realiza suas contribuições pela própria conta. Este PR registra a preparação de John com apoio de Codex; não simula commits dos colegas. A proposta de sábado é discutir a narrativa inteira e incorporar o que o grupo validar.

Antes de aprovar um PR, registrar em comentário o arquivo/célula/fórmula conferido, a conta ou interpretação revisada e a correção ou aceite com motivo. Pedidos de mudança e respostas devem permanecer visíveis. A main é protegida; o merge não substitui esse trabalho humano.

Preparação e finanças: John. Clusterização: Leonardo. Personas e conferidores: Kiril com Claude. Qualidade: Claudinne. Complementos técnicos: Codex, por solicitação de John. Decisões coletivas pendentes estão identificadas nos anexos.
