"""Gera o relatório executivo do grupo a partir das saídas agregadas das frentes.

Uso, nesta ordem (cada script lê o que o anterior grava):
    python src/reproduzir_entrega_s10.py
    python src/churn_valor_segmentos_s10.py
    python src/pendencias_qualidade_s5.py
    python src/retorno_grupos_s5.py
    python src/executivo.py
Saída: saidas/executivo/Executivo_Vitaliza.md, o PDF e os gráficos em saidas/executivo/graficos/.
Todo número vem de um arquivo de origem; nenhum é digitado no texto.
"""
from pathlib import Path
import json

import re
from xml.sax.saxutils import escape

import pandas as pd
import reportlab
from reportlab import rl_config
from reportlab.graphics import renderSVG
from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from planilha_roi import LTV_EM_RISCO, em_mil  # o LTV em risco sai da mesma conta da planilha

ROOT = Path(__file__).resolve().parents[1]
SAIDA = ROOT / "saidas" / "executivo"
JOHN = ROOT / "dados" / "saidas" / "s5_john"
LEO = ROOT / "dados" / "saidas" / "s5_leo"
EXPLORACAO = ROOT / "dados" / "saidas" / "s5_exploracao"
VALOR = ROOT / "dados" / "saidas" / "s5_valor_priorizacao"
PENDENCIAS = ROOT / "dados" / "processados" / "s5_pendencias" / "resumo.json"
CAMPANHA = ROOT / "saidas" / "s5" / "campanha_segmentos"
S10 = ROOT / "saidas" / "s10" / "anexos" / "resultados_agregados.json"
EVIDENCIA = ROOT / "saidas" / "s10" / "anexos" / "exploracao"
RETRATO = ROOT / "dados" / "saidas" / "s5_kiril" / "retrato_segmentos.csv"
CHURN_VALOR = ROOT / "dados" / "saidas" / "s5_churn_valor"
RETORNO = ROOT / "saidas" / "s5" / "retorno_grupos"
MODELO_S10 = ROOT / "dados" / "saidas" / "s10" / "modelo_renovacao.json"
CAC = 118  # enunciado, seção 03
GRAFICOS = SAIDA / "graficos"
rl_config.invariant = 1  # PDF igual a cada execução, sem data de criação

VERDE = colors.HexColor("#14684f")
CINZA = colors.HexColor("#9aa9a0")
TEXTO = colors.HexColor("#15382f")
for nome, arquivo in [("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")]:
    pdfmetrics.registerFont(TTFont(nome, str(Path(reportlab.__file__).parent / "fonts" / arquivo)))
pdfmetrics.registerFontFamily("Vera", normal="Vera", bold="VeraBold", italic="Vera", boldItalic="VeraBold")

# Nomes decididos pelo grupo na issue 15 (tabela em decisoes.md). As chaves do código não mudam.
SEGMENTOS = {
    0: ("Distantes", "treinam pouco ou nada"),
    1: ("Engajados em vídeo", "treinam cerca de duas vezes por semana, principalmente por vídeo"),
    2: ("Engajados ao ar livre", "treinam cerca de duas vezes por semana, principalmente ao ar livre"),
    3: ("Recém-chegados", "assinantes recentes"),
}


def br(valor, casas=0):
    texto = f"{abs(valor):,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("−" if round(valor, casas) < 0 else "") + texto


def pct(valor, casas=1):
    return br(valor, casas) + "%"


def pp(valor, casas=1):
    sinal = "+" if valor > 0 else "−" if valor < 0 else ""
    return sinal + br(abs(valor), casas) + " p.p."


def reais(valor, casas=0):
    return "R$ " + br(valor, casas)


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def pendente(issue, texto):
    return f"> **Pendente (#{issue}):** {texto}"


def carregar():
    d = {}
    filtros = pd.read_csv(JOHN / "filtros.csv", encoding="utf-8")
    linha = lambda fonte, etapa: int(filtros.query("fonte == @fonte and etapa == @etapa").linhas.iloc[0])
    d["pagantes"] = linha("base_integrada", "pagantes ativos no corte pelos eventos; conciliados ao retrato")
    d["treinos_duplicados"] = linha("atividades", "bruto") - linha("atividades", "linhas_sem_copias_no_corte")
    d["cobrancas_duplicadas"] = linha("pagamentos", "aprovados sem testes e no corte") - linha("pagamentos", "deduplicar user_id + instante + valor")
    d["contas_teste"] = linha("usuarios", "bruto") - linha("usuarios", "excluir contas de teste")

    base = pd.read_csv(JOHN / "base_corte_resumo.csv", encoding="utf-8")
    d["por_plano"] = base.groupby("plano").assinantes.sum().to_dict()

    mensal = pd.read_csv(JOHN / "churn_mensal.csv", encoding="utf-8").set_index("mes")
    d["churn_mensal"] = mensal
    ano = pd.read_csv(JOHN / "churn_por_ano.csv", encoding="utf-8").set_index("ano")
    d["churn_2025"] = ano.loc[2025, "media_mensal_simples_pct"]
    d["churn_2026"] = ano.loc[2026, "media_mensal_simples_pct"]
    uso = pd.read_csv(JOHN / "churn_uso_anterior.csv", encoding="utf-8").query("ano == 2026").set_index("faixa_uso_anterior")
    d["churn_sem_treino"] = uso.loc["0 treinos", "churn_pct"]
    d["churn_8_treinos"] = uso.loc["8+ treinos", "churn_pct"]

    d["pendencias"] = ler_json(PENDENCIAS)
    d["exploracao"] = ler_json(EXPLORACAO / "exploracao_resumo.json")
    d["cluster"] = ler_json(LEO / "resumo.json")
    d["perfil"] = pd.read_csv(LEO / "perfil_segmentos.csv", encoding="utf-8").set_index("segmento")
    d["s10"] = ler_json(S10)
    trat = pd.read_csv(EVIDENCIA / "tratamentos_evidencia.csv", encoding="utf-8")
    d["tratamentos"] = {
        (linha.variavel, linha.tratamento): dict(par.split("=") for par in linha.numero_chave.split("; "))
        for linha in trat.itertuples()
    }
    cham = pd.read_csv(EVIDENCIA / "chamados_evidencia.csv", encoding="utf-8")
    d["chamados"] = {(linha.bloco, linha.chave): float(linha.valor) for linha in cham.itertuples()}

    retrato = pd.read_csv(RETRATO, encoding="utf-8")
    d["retrato"] = retrato.set_index("indicador").drop(columns="pergunta")
    d["churn_seg"] = pd.read_csv(CHURN_VALOR / "churn_setembro_por_segmento.csv", encoding="utf-8").set_index("segmento")
    d["valor_seg"] = pd.read_csv(CHURN_VALOR / "valor_renovacao_por_segmento.csv", encoding="utf-8").set_index("segmento")
    d["retorno"] = None
    if (RETORNO / "retorno_por_acao.csv").exists():
        d["retorno"] = {
            "grupos": pd.read_csv(RETORNO / "grupos.csv", encoding="utf-8").set_index("grupo"),
            "acoes": pd.read_csv(RETORNO / "retorno_por_acao.csv", encoding="utf-8").set_index("acao"),
            "teto": pd.read_csv(RETORNO / "teto.csv", encoding="utf-8"),
            "ganhos": pd.read_csv(RETORNO / "ganhos_agosto.csv", encoding="utf-8"),
            "modelo": pd.read_csv(RETORNO / "modelo_teste.csv", encoding="utf-8").iloc[0],
            "auc_renovam": ler_json(MODELO_S10)["logistica_renovacao"]["renovam"]["auc"],
            "limite": limite_do_modelo(ler_json(MODELO_S10)["logistica_renovacao"], ler_json(MODELO_S10)["erros_por_estrato"]),
            "ltv": ler_json(LTV_EM_RISCO),
        }
    d["campanha"] = None
    if (CAMPANHA / "efeito_uso_vs_controle.csv").exists():
        d["campanha"] = {
            "uso": pd.read_csv(CAMPANHA / "efeito_uso_vs_controle.csv", encoding="utf-8").set_index(["variavel", "grupo"]),
            "segmentos": pd.read_csv(CAMPANHA / "segmentos_dif_vs_controle.csv", encoding="utf-8").set_index(["situacao", "grupo"]),
        }
    return d


def limite_do_modelo(renovacao, estratos):
    """Quem renova, no teste de 01/08/2026, por plano: onde o alerta separa pouco e onde ele não chega."""
    mensais = renovacao["mensais_renovam"]
    perto = next(e for e in estratos if not e["desligada"] and e["plano"] == "anual_perto")
    assert perto["alertas"] == 0, "algum anual perto da renovação passou a receber alerta: reescreva o texto"
    return {"auc": mensais["auc"], "precisao": 100 * mensais["precisao"], "base": 100 * mensais["saidas"] / mensais["n"],
            "perto": perto}


def secao_base(d):
    m = d["churn_mensal"]
    pico = m.churn_pct.idxmax()
    pico_nome = {"2026-04": "abril de 2026"}.get(pico, pico)
    linhas = [
        "## 1. A base no corte",
        f"**A Vitaliza tinha {br(d['pagantes'])} assinantes pagantes em 30/09/2026, e a perda mensal piorou cerca de um ponto em 2026.** "
        f"São {br(d['por_plano']['anual'])} no plano anual e {br(d['por_plano']['mensal'])} no mensal; as contas de teste da própria empresa ficam fora. "
        f"O churn mensal médio passou de {pct(d['churn_2025'], 2)} em 2025 para {pct(d['churn_2026'], 2)} de janeiro a setembro de 2026. "
        f"O pico foi {pico_nome}: {br(m.loc[pico, 'perdas'])} saídas entre {br(m.loc[pico, 'expostos'])} pagantes ({pct(m.loc[pico, 'churn_pct'], 2)}). "
        f"Em setembro, saíram {br(m.loc['2026-09', 'perdas'])} de {br(m.loc['2026-09', 'expostos'])} ({pct(m.loc['2026-09', 'churn_pct'], 2)}).",
        "![Churn mensal, jan/2025 a set/2026](graficos/01_churn_mensal.svg)",
        f"Quem não treinou no mês anterior saiu mais: {pct(d['churn_sem_treino'])} contra {pct(d['churn_8_treinos'])} entre quem fez oito treinos ou mais (2026). "
        "É uma associação, não a causa da saída; mesmo assim, uso em queda é o sinal mais claro disponível para agir cedo.",
        "![Churn em 2026 pelo uso no mês anterior](graficos/02_churn_uso_anterior.svg)",
    ]
    v = d["valor_seg"]
    contrib = v.contribuicao_equivalente_mes.sum() / v.pagantes.sum()
    ltv = contrib / (d["churn_2026"] / 100)
    linhas.append(
        f"Com a contribuição média de {reais(contrib)} por mês e o churn de 2026, cada assinante vale cerca de {reais(ltv)} "
        f"(LTV sem desconto no tempo), {br(ltv / CAC, 2)} vezes o custo de aquisição de {reais(CAC)}."
    )
    return linhas


def secao_anexo(d):
    """Método e processo: fora do corpo do relatório, como pede o AGENTS.md."""
    e, p, c = d["exploracao"], d["pendencias"], d["cluster"]
    cb, ac, inf = p["chargebacks"], p["antes_do_cadastro"], p["anual_influenciador"]
    linhas = [
        "## Anexo: como os números foram obtidos",
        "**Os números resistem às três dúvidas de qualidade em aberto.** "
        f"Há {br(cb['chargebacks_pagamentos'])} chargebacks e {br(cb['assinaturas_fim_chargeback'])} assinaturas encerradas por chargeback: "
        f"{br(cb['divergentes_ativos_pagantes'])} pessoas seguem pagando depois da contestação. Encerrá-las levaria a base a {br(cb['pagantes_alternativa_B_encerrar'])}, sem mudar o faturamento histórico. "
        f"As {br(ac['assinaturas_antes_cadastro'])} assinaturas que começam antes do cadastro são todas de contas de teste, que já não contam. "
        f"E os {br(inf['selecionados'])} anuais vindos de influenciador renovam a preço cheio, o que soma {reais(inf['diferenca_bruta_ano_reais'])} brutos por ano "
        f"({reais(inf['diferenca_liquida_ano_reais'], 2)} líquidos) à receita esperada.",
        f"**Antes de agrupar, foi preciso limpar o uso registrado.** {br(d['treinos_duplicados'])} treinos apareciam duas vezes (relógio e cópia no app) "
        f"e {br(d['cobrancas_duplicadas'])} cobranças aprovadas estavam duplicadas. "
        f"Entre os {br(e['pessoas'])} pagantes, {br(e['sem_treino_90d'])} não treinaram nos 90 dias anteriores ao corte e "
        f"{br(e['exposicao_menor_90'])} tinham conta criada havia menos de 90 dias; por isso a frequência é medida em relação ao tempo de conta dentro da janela.",
    ]
    t, c = d["tratamentos"], d["chamados"]
    taxa = t[("taxa_dias_ativos_90d", "taxa pela exposição")]
    minutos = t[("min_por_treino_90d", "log1p")]
    tendencia = t[("variacao_treinos_30d", "tendência neutra (0) com menos de 60 dias")]
    grupo_chamado = next(
        int(c[("sensibilidade", f"com_chamados|grupo{g}|pessoas")]) for g in range(4)
        if c[("sensibilidade", f"com_chamados|grupo{g}|pct_com_chamado")] == 100.0
    )
    linhas.append(
        "**Cada ajuste nas variáveis corrige uma distorção que mudaria os grupos.** "
        f"Contadas em dias, as contas novas parecem menos ativas (mediana de {br(float(taxa['mediana_bruta_exposicao_menor_90']))} "
        f"contra {br(float(taxa['mediana_bruta_exposicao_90']))} dias ativos); medidas pelo tempo que tiveram, são mais ativas "
        f"({br(float(taxa['mediana_taxa_exposicao_menor_90']), 2)} contra {br(float(taxa['mediana_taxa_exposicao_90']), 2)} do período). "
        f"Pelo mesmo motivo, a tendência de quem tem menos de 60 dias fica neutra: {pct(float(tendencia['positivas_incompletas_pct']), 0)} "
        f"delas sairiam positivas, contra {pct(float(tendencia['positivas_demais_pct']), 0)} das demais. "
        f"As variáveis de cauda longa passam por logaritmo (a assimetria de minutos por treino cai de {br(float(minutos['skew_antes']), 1)} "
        f"para {br(float(minutos['skew_depois']), 1)}), e os extremos são limitados nos percentis 1 e 99, sem remover ninguém."
    )
    linhas.append(
        f"Os chamados de suporte ficam fora do agrupamento: {pct(c[('distribuicao', 'tickets=0|pct')])} dos pagantes não abriram nenhum em 90 dias. "
        f"Incluídos, eles criariam um grupo só de quem abriu chamado ({br(grupo_chamado)} pessoas) e desmontariam os segmentos "
        f"(concordância de {br(c[('sensibilidade', 'ari_entre_cenarios')], 2)} com os atuais). Chamado continua servindo para descrever os segmentos."
    )
    linhas.append(
        f"**Os segmentos são estáveis, com fronteiras suaves.** Os grupos se repetem quase iguais quando os dados são reamostrados "
        f"(concordância média de {br(d['cluster']['ari_medio'], 2)} em 1), mas a silhueta é de {br(d['cluster']['silhueta'], 2)}."
    )
    r = d["retorno"]
    if r is not None:
        linhas.append(
            f"**Renovação desligada: {br(d['valor_seg'].renovacao_desligada.sum())} ou "
            f"{br(r['grupos'].loc[['Renovação desligada, vence em breve', 'Renovação desligada, vence depois'], 'pessoas'].sum())}.** "
            "O primeiro número, por segmento, vem do retrato de assinaturas.csv em 01/10; o segundo, dos grupos de risco, vem dos eventos até 30/09, "
            "que não usam informação posterior ao corte."
        )
    linhas.append(
        "**Uso de IA.** Agentes de programação (Claude Code e Codex) ajudaram a escrever scripts, testes e rascunhos de texto "
        "a partir das issues; os números saem de scripts versionados, as mudanças passam por pull request, e decisão "
        "só vale com registro do grupo em decisoes.md. No app, um modelo de linguagem escreve o rascunho da ação "
        "(desafio, pausa, atendimento ou push), sem enviar nada e sem citar score, risco ou cupom de desconto; "
        "o convite por WhatsApp não é gerado pelo app, e a qualidade do texto ainda não foi avaliada."
    )
    return linhas


def secao_segmentos(d):
    perfil = d["perfil"]
    linhas = [
        "## 2. Quatro segmentos",
        "**A carteira se divide em quatro padrões de uso: dois engajados, que se distinguem pelo meio de treino, um de quem quase não treina e um de quem acabou de chegar.**",
    ]
    tabela = [
        "| Segmento | Pagantes | Dias ativos em 90 (mediana) | Treinos por vídeo (mediana) | Tempo de assinatura (mediana) | Sem treino em 90 dias |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for chave, (nome, descricao) in SEGMENTOS.items():
        s = perfil.loc[chave]
        tabela.append(
            f"| **{nome}**: {descricao} | {br(s.assinantes)} ({pct(s.pct_base)}) | {br(s.dias_ativos_90d_mediana)} | {pct(100 * s.proporcao_video_mediana, 0)} "
            f"| {br(s.tempo_assinatura_dias_mediana)} dias | {pct(s.sem_treino_90d_pct)} |"
        )
    linhas.append("\n".join(tabela))
    linhas.append("![Pagantes e dias ativos por segmento](graficos/03_segmentos.svg)")
    linhas.append(
        "Os segmentos descrevem tendências da carteira, não tipos fechados de pessoa; vídeo indica o meio de treino, não que a pessoa treina em casa."
    )
    linhas.extend(retratos(d))

    camp = d["campanha"]
    if camp is None:
        linhas.append(pendente(20, "efeito da campanha de 10/08/2026 sobre o uso e sobre os segmentos."))
    else:
        uso, seg = camp["uso"], camp["segmentos"]
        dias = uso.loc[("dias_ativos", "desafio")]
        s0 = seg.loc[("segmento 0", "desafio")]
        saida = seg.loc[("sem segmento", "cupom")]
        linhas.append(
            "**A campanha de agosto mexeu pouco nesse retrato.** "
            f"O grupo do desafio passou a treinar {br(dias.efeito_vs_controle, 2)} dia a mais a cada 30 dias que o controle "
            f"(IC 95%: {br(dias.ic95_inf, 2)} a {br(dias.ic95_sup, 2)}), e a parcela de {SEGMENTOS[0][0]} no grupo ficou em {pct(s0.pct_grupo)}, "
            f"contra {pct(s0.pct_controle)} no controle ({pp(s0.dif_pp)}, de {br(s0.ic95_inf, 1)} a {br(s0.ic95_sup, 1)}). O cupom teve {pp(saida.dif_pp)} de saídas até o corte "
            f"({br(saida.ic95_inf, 1)} a {br(saida.ic95_sup, 1)}). São efeitos pequenos perto das diferenças entre segmentos, então os segmentos continuam valendo."
        )
    return linhas


TIPOS = ["caminhada", "corrida", "forca", "funcional", "hiit", "pedal", "yoga"]
NOME_TIPO = {"forca": "força", "hiit": "HIIT", "yoga": "ioga"}
PERIODO = {"manhã": "de manhã", "almoço": "no almoço", "fim do dia": "no fim do dia"}
TEMAS = ["companhia / social", "desempenho", "estética / peso", "mente / bem-estar", "saúde clínica"]


def retratos(d):
    r = d["retrato"]
    linhas = ["**Quem são, pelo que fazem e pelo que disseram no cadastro:**"]
    itens = []
    for chave, (nome, _) in SEGMENTOS.items():
        v = lambda indicador: float(r.loc[indicador, nome])
        tipos = sorted(TIPOS, key=lambda t: -v(f"{t}, parcela média por pessoa, %"))[:2]
        periodos = {k: v(f"período predominante: {k} ({faixa}), %") for k, faixa in [
            ("manhã", "5h–9h59"), ("almoço", "11h–13h59"), ("fim do dia", "17h–21h59")]} if any(
            "5h–9h59" in i for i in r.index) else {k: v(next(i for i in r.index if i.startswith(f"período predominante: {k}"))) for k in PERIODO}
        periodo = max(periodos, key=periodos.get)
        tema = max(TEMAS, key=lambda t: v(f"tema: {t}, % das respostas com conteúdo"))
        itens.append(
            f"- **{nome}:** {' e '.join(NOME_TIPO.get(t, t) for t in tipos)} são os treinos mais comuns; "
            f"{pct(periodos[periodo])} treinam mais {PERIODO[periodo]}. "
            f"{pct(v('plano: anual, %'))} estão no plano anual e a mediana de assinatura é de {br(v('dias de assinatura, mediana'))} dias. "
            f"No cadastro, o tema mais citado é {tema} ({pct(v(f'tema: {tema}, % das respostas com conteúdo'))} das respostas com conteúdo)."
        )
    linhas.append("\n".join(itens))
    rc = SEGMENTOS[3][0]
    linhas.append(
        f"Os {rc} vêm mais de influenciadores ({pct(float(r.loc['aquisição: influenciador, %', rc]))}, contra "
        f"{pct(min(float(r.loc['aquisição: influenciador, %', n]) for n, _ in list(SEGMENTOS.values())[:3]))} a "
        f"{pct(max(float(r.loc['aquisição: influenciador, %', n]) for n, _ in list(SEGMENTOS.values())[:3]))} nos demais), "
        f"e {pct(float(r.loc['menos de 90 dias, %', rc]))} deles assinam há menos de 90 dias."
    )
    return linhas


def secao_implicacoes(d):
    r = d["retrato"]
    v = lambda indicador, chave: float(r.loc[indicador, SEGMENTOS[chave][0]])
    faixa = lambda indicador, chaves: (
        f"{pct(min(v(indicador, k) for k in chaves))} a {pct(max(v(indicador, k) for k in chaves))}")
    almoco = "período predominante: almoço (11h–13h59), %"
    manha = "período predominante: manhã (5h–9h59), %"
    fim = "período predominante: fim do dia (17h–21h59), %"
    desemp = "tema: desempenho, % das respostas com conteúdo"
    bem = "tema: mente / bem-estar, % das respostas com conteúdo"
    meta = "meta com data, % das respostas com conteúdo"
    infl = "aquisição: influenciador, %"
    linhas = [
        "## 3. O que cada segmento muda para a Vitaliza",
        "**Os segmentos pedem produto, conteúdo e comunicação diferentes, e a diferença está no uso, não no cadastro.** "
        "Por isso a personalização parte do que e de quando cada grupo treina; as mensagens vão antes da manhã e do fim do dia, "
        f"porque o almoço é o horário principal de só {faixa(almoco, SEGMENTOS)} das pessoas em cada grupo. São propostas a testar, não efeitos medidos, "
        "e todo contato depende de consentimento, de uma forma de sair e de um grupo sem contato para comparar.",
    ]
    tabela = [
        "| Segmento | Produto | Conteúdo | Comunicação |",
        "|---|---|---|---|",
        f"| **{SEGMENTOS[0][0]}**: pagam por ano ({pct(v('plano: anual, %', 0))}) e quase não treinam "
        f"| Recomeço curto, de poucas semanas, com convite para marcar uma meta nova: {br(v('dias com treino em 90 dias, mediana', 0))} dias com treino em 90 "
        f"(mediana) e {pct(v(meta, 0))} tinham meta com data "
        f"| Planos de corrida e caminhada antes de aulas em vídeo: são {pct(v('corrida, parcela média por pessoa, %', 0))} e "
        f"{pct(v('caminhada, parcela média por pessoa, %', 0))} dos treinos "
        f"| De manhã ({pct(v(manha, 0))}), falando de desempenho e do próximo objetivo ({pct(v(desemp, 0))}), sem citar a ausência |",
        f"| **{SEGMENTOS[1][0]}**: o único grupo em que bem-estar pesa muito e desempenho pouco "
        f"| Séries semanais de força, HIIT e ioga ({pct(v('forca, parcela média por pessoa, %', 1))}, {pct(v('hiit, parcela média por pessoa, %', 1))} e "
        f"{pct(v('yoga, parcela média por pessoa, %', 1))} dos treinos), em cerca de duas sessões por semana "
        f"| Momento para si e constância, não marca ou ritmo: bem-estar em {pct(v(bem, 1))} das respostas (demais: {faixa(bem, [0, 2, 3])}) "
        f"| No fim do dia ({pct(v(fim, 1))}), falando de rotina, sem citar saúde |",
        f"| **{SEGMENTOS[2][0]}**: o maior grupo, com a assinatura mais longa e pouca força "
        f"| Metas de distância e ritmo: corrida, caminhada e pedal são {pct(v('corrida, parcela média por pessoa, %', 2) + v('caminhada, parcela média por pessoa, %', 2) + v('pedal, parcela média por pessoa, %', 2))} dos treinos "
        f"| Força curta como complemento da corrida: força é {pct(v('forca, parcela média por pessoa, %', 2))} dos treinos (vídeo: {pct(v('forca, parcela média por pessoa, %', 1))}) "
        f"| No fim do dia ({pct(v(fim, 2))}), com metas de treino ({pct(v(desemp, 2))}) e reconhecendo o tempo de casa ({br(v('dias de assinatura, mediana', 2))} dias de mediana) |",
        f"| **{SEGMENTOS[3][0]}**: começam treinando bastante e chegam mais por influenciador "
        f"| Entrada que mostre rua e vídeo, que ainda se misturam: {pct(sum(v(f'{t}, parcela média por pessoa, %', 3) for t in ['corrida', 'caminhada', 'pedal']))} dos treinos ao ar livre "
        f"e {pct(sum(v(f'{t}, parcela média por pessoa, %', 3) for t in ['forca', 'funcional', 'hiit', 'yoga']))} em vídeo, na média por pessoa "
        f"| Primeiras semanas com uma meta escolhida pela pessoa ({pct(v(meta, 3))} já citam meta com data), sem falar de peso ou aparência "
        f"| Boas-vindas coerentes com o que o influenciador mostrou ({pct(v(infl, 3))}, contra {faixa(infl, [0, 1, 2])} nos demais), só para quem tem menos de 90 dias ({pct(v('menos de 90 dias, %', 3))}) |",
    ]
    linhas.append("\n".join(tabela))
    linhas.append("![Horário principal de treino por segmento](graficos/05_horario_segmento.svg)")
    return linhas


def secao_churn_valor(d):
    s10 = d["s10"]
    camp = s10["campanha"]
    des, ctl = camp["desafio"], camp["controle"]
    linhas = [
        "## 4. Churn e valor por segmento",
    ]
    churn, valor = d["churn_seg"], d["valor_seg"]
    dist = SEGMENTOS[0][0]
    linhas.append(
        f"**Os {dist} concentram a saída e a renovação desligada; os engajados concentram o valor.** "
        f"Em setembro, {pct(churn.loc[0, 'churn_setembro_pct'], 1)} dos {dist} saíram, mais que o dobro da média "
        f"({pct(100 * churn.expiracoes.sum() / churn.pagantes_inicio.sum(), 1)}), e {pct(valor.loc[0, 'renovacao_desligada_pct'], 0)} "
        f"dos que restaram estavam com a renovação desligada no corte. Os dois grupos engajados somam "
        f"{pct(valor.loc[1, 'participacao_contribuicao_pct'] + valor.loc[2, 'participacao_contribuicao_pct'], 0)} da contribuição mensal."
    )
    tabela = [
        "| Segmento | Churn em setembro | Renovação desligada no corte | Contribuição por mês | Parte da contribuição |",
        "|---|---:|---:|---:|---:|",
    ]
    for chave, (nome, _) in SEGMENTOS.items():
        c, v = churn.loc[chave], valor.loc[chave]
        tabela.append(
            f"| **{nome}** | {pct(c.churn_setembro_pct, 1)} ({br(c.expiracoes)} de {br(c.pagantes_inicio)}) "
            f"| {pct(v.renovacao_desligada_pct, 1)} ({br(v.renovacao_desligada)}) | {reais(v.contribuicao_equivalente_mes)} "
            f"| {pct(v.participacao_contribuicao_pct, 1)} |"
        )
    tabela.append(
        f"| **Total** | {pct(100 * churn.expiracoes.sum() / churn.pagantes_inicio.sum(), 2)} ({br(churn.expiracoes.sum())} de {br(churn.pagantes_inicio.sum())}) "
        f"| {pct(100 * valor.renovacao_desligada.sum() / valor.pagantes.sum(), 1)} ({br(valor.renovacao_desligada.sum())}) "
        f"| {reais(valor.contribuicao_equivalente_mes.sum())} | 100,0% |"
    )
    linhas.append("\n".join(tabela))
    linhas.append("![Churn de setembro por segmento](graficos/04_churn_segmento.svg)")
    linhas.append(
        "O segmento de setembro usa só o comportamento até 31/08, para não classificar quem saiu pelo que fez depois. "
        "A contribuição desconta as taxas de canal e o custo de servir de R$ 4,20 por pessoa."
    )
    r = d["retorno"]
    if r is None:
        return linhas + [pendente(51, "desempenho do modelo com a renovação no teste de 01/08/2026.")]
    m = r["modelo"]
    linhas += [
        "**Prever quem vai sair já funciona; saber o que faz a pessoa ficar ainda não.** "
        f"O modelo com a renovação desligada identificou {br(m.saidas_capturadas)} das {br(m.saidas_60d)} saídas em 60 dias a partir de 01/08/2026 "
        f"com {br(m.alertas)} alertas (AUC de {br(m.auc, 2)}; {br(r['auc_renovam'], 2)} entre quem ainda renova). Mas, na campanha de agosto, a taxa de saída em 30 dias do desafio ({pct(100 * des['mean'], 2)}) "
        f"não se distinguiu da do controle ({pct(100 * ctl['mean'], 2)}). Prever o risco não mostra que um contato evita a saída.",
        f"**O alerta separa pouco entre os mensais e não chega aos anuais perto da renovação.** Entre os mensais que ainda renovam, "
        f"{pct(r['limite']['precisao'])} dos alertados saíram em 60 dias, contra {pct(r['limite']['base'])} do grupo "
        f"(AUC de {br(r['limite']['auc'], 3)}). A AUC de {br(r['auc_renovam'], 2)} entre quem renova mede, em boa parte, o modelo separar "
        f"mensais de anuais. Os anuais a até 60 dias da renovação, com ela ligada, não recebem nenhum alerta, e "
        f"{br(r['limite']['perto']['saidas'])} de {br(r['limite']['perto']['n'])} saíram no mesmo período "
        f"({pct(100 * r['limite']['perto']['saidas'] / r['limite']['perto']['n'])}), tanto quanto os mensais. O alerta serve para escolher quem entra no teste, não para prometer quem sairia.",
    ]
    return linhas


def secao_risco(d):
    r = d["retorno"]
    linhas = ["## 5. Grupos de risco e retorno"]
    if r is None:
        return linhas + [pendente(51, "grupos de risco pela renovação, retorno de cada ação e teto do CRM.")]
    g, a, t = r["grupos"], r["acoes"], r["teto"]
    desligada = g.loc[["Renovação desligada, vence em breve", "Renovação desligada, vence depois"], "pessoas"].sum()
    tabela = ["| Grupo de risco | Pagantes | Contribuição mensal média |", "|---|---:|---:|"]
    for nome, linha in g.iterrows():
        tabela.append(f"| **{nome}** | {br(linha.pessoas)} | {reais(linha.contribuicao_mensal_media, 2)} |")
    tabela.append(f"| **Total** | {br(g.pessoas.sum())} | |")
    des, wpp, ate, tot = a.loc["desafio"], a.loc["whatsapp"], a.loc["atendimento"], a.loc["total sem o cupom"]
    pior = t.loc[t.item.str.startswith("custo do mês com o cupom")].iloc[0]
    ganho = r["ganhos"].set_index(["acao", "cenario"]).loc[("desafio", "30 dias")]
    return linhas + [
        "**A renovação desligada é a primeira divisão: quem desligou vai para recuperação; quem ainda renova, para prevenção.** "
        f"{br(desligada)} pagantes estavam com a renovação desligada em 30/09/2026. Entre quem renova, o modelo aponta "
        f"{br(g.loc['Renovação ligada, em risco', 'pessoas'])} em risco, o grupo de maior contribuição média por pessoa "
        f"({reais(g.loc['Renovação ligada, em risco', 'contribuicao_mensal_media'], 2)} por mês).",
        "\n".join(tabela),
        "![Pagantes por grupo de risco](graficos/06_grupos_risco.svg)",
        f"**A prevenção barata se paga com ganho pequeno; a recuperação ainda é aprendizado.** O desafio de treino para "
        f"{br(des.tratados)} pessoas em risco custa {reais(des.custo_fixo)} e empata com {br(des.empata_com_pp, 1)} ponto de permanência; "
        f"com o ganho de 30 dias visto em agosto ({pp(ganho.ganho_pp)}, intervalo de 95% de {br(ganho.ic95_inf, 1)} a {br(ganho.ic95_sup, 1)}), "
        f"rende {reais(des['resultado_30 dias'])} somando os três meses seguintes e se paga em {br(des['payback_meses_30 dias'], 1)} mês. O convite por WhatsApp a "
        f"{br(wpp.tratados)} anuais que desligaram rende {reais(wpp['resultado_30 dias'])} se repetir o ganho de e-mail e push, que não é "
        f"diferente de zero. O atendimento humano a {br(ate.tratados)} anuais custa {reais(ate.custo_fixo)} e serve para medir o efeito. "
        f"Juntas, as três ações custam {reais(tot.custo_fixo)} em uma rodada e deixam um saldo estimado de {reais(tot['resultado_30 dias'])}, "
        "somando a contribuição de quem fica por 3 meses (permanência) ou 12 (religação do anual), com o ganho visto em 30 dias; "
        f"o conjunto se paga em {br(tot['payback_meses_30 dias'], 1)} meses. "
        f"No pior caso, com o cupom resgatado por todos e o mês grátis dado a todos os atendidos, o mês custa {reais(pior.valor)}, "
        f"{pct(pior.uso_pct, 0)} do orçamento de CRM. Os ganhos de agosto são hipóteses a confirmar com grupo de controle.",
        f"**Em jogo: {em_mil(r['ltv']['com_contato'])} de LTV em risco em 60 dias nos grupos com contato, "
        f"{em_mil(r['ltv']['por_grupo']['Renovação ligada, em risco'])} no em risco.** É a perda esperada, não receita garantida: "
        "a contribuição de cada pessoa dividida pelo churn mensal do plano em 2026 e multiplicada pela chance de saída em 60 dias. "
        f"A maior parte, {em_mil(r['ltv']['por_grupo']['Renovação desligada, vence em breve'])}, está em quem desligou a renovação "
        "e vence em breve.",
        f"**Proposta ao Conselho: aprovar uma rodada de teste de {reais(tot.custo_fixo)}, sem ampliar antes da primeira leitura.** "
        f"O saldo depende do WhatsApp, cujo ganho não se distingue de zero; sem ele, a rodada fica em "
        f"{reais(tot['resultado_30 dias'] - wpp['resultado_30 dias'] - wpp.custo_fixo)}.",
    ]


def secao_acao(d):
    camp = d["campanha"]
    cupom = camp["segmentos"].loc[("sem segmento", "cupom")] if camp is not None else None
    efeito = (
        f"Em 30 dias, nenhuma mensagem reduziu a saída de forma clara; até o corte, só o cupom ({pp(cupom.dif_pp)}), que custa mais."
        if cupom is not None else "A campanha de agosto mudou pouco o uso."
    )
    return [
        "## 6. O que fazer agora",
        "\n".join([
            "- **Acompanhar o uso como sinal de risco.** Quem treina menos sai mais, nos dois planos; o uso registrado é o sinal mais barato para agir cedo.",
            f"- **Testar antes de escalar.** {efeito} Uma nova ação de retenção precisa de grupo de controle e de uma medida de efeito, não só de risco.",
        ]),
        "**Uma ação por grupo de risco; as que têm contato são testadas contra um grupo de controle:**",
        "\n".join([
            "- **Renovação ligada, em risco:** desafio de treino por e-mail e push; cupom de 30% só numa amostra de 300.",
            "- **Renovação desligada, vence em breve:** atendimento humano e 1 mês grátis para os anuais que religarem; pausa de até 60 dias para os mensais.",
            "- **Renovação desligada, vence depois:** convite para voltar por WhatsApp.",
            "- **Não acordar:** nenhum contato; acompanhar a saída.",
            "- **Demais:** push, no máximo um por semana, acompanhando a saída sem grupo sorteado.",
        ]),
        "**Três testes por segmento, para o tom e o produto:**",
        "\n".join([
            f"- **{SEGMENTOS[3][0]}:** têm em média {br(d['perfil'].loc[3, 'seguidores_media'], 1)} seguidor, contra "
            f"{br(min(d['perfil'].loc[k, 'seguidores_media'] for k in range(3)), 1)} a {br(max(d['perfil'].loc[k, 'seguidores_media'] for k in range(3)), 1)} nos demais. "
            "Sugerir pessoas para seguir na entrada, entre quem aceitar aparecer, e medir treinos e conexões nas primeiras semanas.",
            f"- **{SEGMENTOS[2][0]}:** oferecer força curta para corredores e medir quantos fazem a primeira sessão e quantos repetem.",
            f"- **{SEGMENTOS[0][0]}:** propor um recomeço ao ar livre, de manhã, e medir quantos voltam a treinar em 30 dias.",
        ]),
    ]


def grafico_churn_mensal(d):
    m = d["churn_mensal"].reset_index()
    desenho = Drawing(500, 210)
    desenho.add(String(10, 192, "Churn mensal (%), jan/2025 a set/2026", fontName="Vera", fontSize=11, fillColor=TEXTO))
    linha = HorizontalLineChart()
    linha.x, linha.y, linha.width, linha.height = 40, 35, 440, 140
    linha.data = [list(m.churn_pct)]
    linha.lines[0].strokeColor = VERDE
    linha.lines[0].strokeWidth = 2
    linha.categoryAxis.categoryNames = [mes[2:4] + "/" + mes[5:] if mes.endswith(("01", "04", "07", "10")) else "" for mes in m.mes]
    linha.categoryAxis.labels.fontName = linha.valueAxis.labels.fontName = "Vera"
    linha.categoryAxis.labels.fontSize = linha.valueAxis.labels.fontSize = 8
    linha.valueAxis.valueMin = 0
    linha.valueAxis.labelTextFormat = lambda v: br(v, 0)
    desenho.add(linha)
    return desenho


def grafico_uso_anterior(d):
    uso = pd.read_csv(JOHN / "churn_uso_anterior.csv", encoding="utf-8").query("ano == 2026")
    desenho = Drawing(500, 190)
    desenho.add(String(10, 172, "Churn em 2026 (%) pelo número de treinos no mês anterior", fontName="Vera", fontSize=11, fillColor=TEXTO))
    barras = VerticalBarChart()
    barras.x, barras.y, barras.width, barras.height = 40, 30, 440, 125
    barras.data = [list(uso.churn_pct)]
    barras.bars[0].fillColor = VERDE
    barras.categoryAxis.categoryNames = list(uso.faixa_uso_anterior)
    barras.categoryAxis.labels.fontName = barras.valueAxis.labels.fontName = "Vera"
    barras.categoryAxis.labels.fontSize = barras.valueAxis.labels.fontSize = 8
    barras.valueAxis.valueMin = 0
    barras.valueAxis.labelTextFormat = lambda v: br(v, 0)
    barras.barLabelFormat = lambda v: br(v, 1)
    barras.barLabels.fontName = "Vera"
    barras.barLabels.fontSize = 8
    barras.barLabels.nudge = 7
    desenho.add(barras)
    return desenho


def grafico_segmentos(d):
    perfil = d["perfil"]
    nomes = [SEGMENTOS[k][0] for k in SEGMENTOS]
    desenho = Drawing(500, 200)
    desenho.add(String(10, 182, "Pagantes e dias ativos em 90 dias (mediana), por segmento", fontName="Vera", fontSize=10, fillColor=TEXTO))
    for i, (coluna, cor, x, titulo, casas) in enumerate([
        ("assinantes", CINZA, 110, "Pagantes", 0),
        ("dias_ativos_90d_mediana", VERDE, 330, "Dias ativos em 90", 0),
    ]):
        barras = HorizontalBarChart()
        barras.x, barras.y, barras.width, barras.height = x, 20, 150, 140
        barras.data = [[float(perfil.loc[k, coluna]) for k in reversed(list(SEGMENTOS))]]
        barras.bars[0].fillColor = cor
        barras.categoryAxis.categoryNames = list(reversed(nomes)) if i == 0 else [""] * len(nomes)
        barras.categoryAxis.labels.fontName = barras.valueAxis.labels.fontName = "Vera"
        barras.categoryAxis.labels.fontSize = 8
        barras.valueAxis.visible = False
        barras.valueAxis.valueMin = 0
        barras.barLabelFormat = lambda v, c=casas: br(v, c)
        barras.barLabels.fontName = "Vera"
        barras.barLabels.fontSize = 8
        barras.barLabels.boxAnchor = "w"
        barras.barLabels.dx = 3
        desenho.add(barras)
        desenho.add(String(x, 165, titulo, fontName="Vera", fontSize=8, fillColor=TEXTO))
    return desenho


def grafico_churn_segmento(d):
    churn = d["churn_seg"]
    desenho = Drawing(500, 190)
    desenho.add(String(10, 172, "Churn em setembro de 2026 (%), por segmento", fontName="Vera", fontSize=11, fillColor=TEXTO))
    barras = VerticalBarChart()
    barras.x, barras.y, barras.width, barras.height = 40, 30, 440, 125
    barras.data = [[float(churn.loc[k, "churn_setembro_pct"]) for k in SEGMENTOS]]
    barras.bars[0].fillColor = VERDE
    barras.categoryAxis.categoryNames = [SEGMENTOS[k][0] for k in SEGMENTOS]
    barras.categoryAxis.labels.fontName = barras.valueAxis.labels.fontName = "Vera"
    barras.categoryAxis.labels.fontSize = barras.valueAxis.labels.fontSize = 8
    barras.valueAxis.valueMin = 0
    barras.valueAxis.labelTextFormat = lambda v: br(v, 0)
    barras.barLabelFormat = lambda v: br(v, 1)
    barras.barLabels.fontName = "Vera"
    barras.barLabels.fontSize = 8
    barras.barLabels.nudge = 7
    desenho.add(barras)
    return desenho


def grafico_horario(d):
    r = d["retrato"]
    periodos = [("manhã", "período predominante: manhã (5h–9h59), %"), ("almoço", "período predominante: almoço (11h–13h59), %"),
                ("fim do dia", "período predominante: fim do dia (17h–21h59), %")]
    desenho = Drawing(500, 200)
    desenho.add(String(10, 182, "Horário principal de treino (% das pessoas), por segmento", fontName="Vera", fontSize=11, fillColor=TEXTO))
    barras = VerticalBarChart()
    barras.x, barras.y, barras.width, barras.height = 40, 30, 440, 125
    barras.data = [[float(r.loc[indicador, SEGMENTOS[k][0]]) for k in SEGMENTOS] for _, indicador in periodos]
    for i, cor in enumerate([CINZA, colors.HexColor("#d9c27a"), VERDE]):
        barras.bars[i].fillColor = cor
    barras.categoryAxis.categoryNames = [SEGMENTOS[k][0] for k in SEGMENTOS]
    barras.categoryAxis.labels.fontName = barras.valueAxis.labels.fontName = "Vera"
    barras.categoryAxis.labels.fontSize = barras.valueAxis.labels.fontSize = 8
    barras.valueAxis.valueMin = 0
    barras.valueAxis.labelTextFormat = lambda v: br(v, 0)
    desenho.add(barras)
    for i, ((nome, _), cor) in enumerate(zip(periodos, [CINZA, colors.HexColor("#d9c27a"), VERDE])):
        desenho.add(Rect(300 + 65 * i, 167, 8, 8, fillColor=cor, strokeColor=None))  # a fonte Vera não tem o glifo ■
        desenho.add(String(311 + 65 * i, 168, nome, fontName="Vera", fontSize=8, fillColor=TEXTO))
    return desenho


def grafico_grupos_risco(d):
    g = d["retorno"]["grupos"]
    desenho = Drawing(500, 170)
    desenho.add(String(10, 152, "Pagantes por grupo de risco em 30/09/2026", fontName="Vera", fontSize=11, fillColor=TEXTO))
    barras = HorizontalBarChart()
    barras.x, barras.y, barras.width, barras.height = 190, 15, 260, 125
    barras.data = [list(reversed(g.pessoas.astype(float).tolist()))]
    barras.bars[0].fillColor = VERDE
    barras.categoryAxis.categoryNames = list(reversed(g.index.tolist()))
    barras.categoryAxis.labels.fontName = barras.valueAxis.labels.fontName = "Vera"
    barras.categoryAxis.labels.fontSize = 8
    barras.valueAxis.visible = False
    barras.valueAxis.valueMin = 0
    barras.barLabelFormat = lambda v: br(v, 0)
    barras.barLabels.fontName = "Vera"
    barras.barLabels.fontSize = 8
    barras.barLabels.boxAnchor = "w"
    barras.barLabels.dx = 3
    desenho.add(barras)
    return desenho


GRAFICOS_POR_ARQUIVO = {
    "04_churn_segmento.svg": grafico_churn_segmento,
    "01_churn_mensal.svg": grafico_churn_mensal,
    "02_churn_uso_anterior.svg": grafico_uso_anterior,
    "03_segmentos.svg": grafico_segmentos,
    "05_horario_segmento.svg": grafico_horario,
    "06_grupos_risco.svg": grafico_grupos_risco,
}


def estilo(nome, tamanho, entrelinha, fonte="Vera"):
    return ParagraphStyle(nome, fontName=fonte, fontSize=tamanho, leading=entrelinha, textColor=TEXTO, spaceAfter=5)


ESTILOS = {
    "h1": estilo("h1", 17, 22, "VeraBold"),
    "h2": estilo("h2", 12, 16, "VeraBold"),
    "corpo": estilo("corpo", 9.3, 13.5),
    "celula": estilo("celula", 7.5, 9.5),
    "pendente": ParagraphStyle("pendente", fontName="Vera", fontSize=8.5, leading=12, textColor=colors.HexColor("#8a5a00"), leftIndent=8, spaceAfter=5),
}


def inline(texto):
    texto = escape(texto)
    return re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", texto)


def gerar_pdf(markdown, desenhos, caminho):
    historia = []
    linhas = markdown.splitlines()
    i = 0
    while i < len(linhas):
        linha = linhas[i].strip()
        i += 1
        if not linha:
            continue
        if linha.startswith("|"):
            bloco = [linha]
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i].strip())
                i += 1
            bloco = [b for b in bloco if not re.fullmatch(r"[|:\- ]+", b)]
            dados = [[Paragraph(inline(c.strip()), ESTILOS["celula"]) for c in b.strip("|").split("|")] for b in bloco]
            larguras = [150] + [(A4[0] - 84 - 150) / (len(dados[0]) - 1)] * (len(dados[0]) - 1)
            tabela = Table(dados, colWidths=larguras, repeatRows=1, hAlign="LEFT")
            tabela.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e1eee3")),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#b6c9bc")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]))
            historia.extend([tabela, Spacer(1, 8)])
        elif linha.startswith("!["):
            arquivo = re.search(r"\(graficos/(.+?)\)", linha).group(1)
            historia.extend([desenhos[arquivo], Spacer(1, 6)])
        elif linha.startswith("# "):
            historia.append(Paragraph(inline(linha[2:]), ESTILOS["h1"]))
        elif linha.startswith("## "):
            historia.append(Paragraph(inline(linha[3:]), ESTILOS["h2"]))
        elif linha.startswith("> "):
            historia.append(Paragraph(inline(linha[2:]), ESTILOS["pendente"]))
        elif linha.startswith("- "):
            historia.append(Paragraph("• " + inline(linha[2:]), ESTILOS["corpo"]))
        else:
            historia.append(Paragraph(inline(linha), ESTILOS["corpo"]))

    def rodape(canvas, documento):
        canvas.setFont("Vera", 7)
        canvas.setFillColor(VERDE)
        canvas.drawString(42, 25, "Vitaliza | Grupo 01 | Dados até 30/09/2026")
        canvas.drawRightString(A4[0] - 42, 25, str(documento.page))

    SimpleDocTemplate(str(caminho), pagesize=A4, leftMargin=42, rightMargin=42, topMargin=36, bottomMargin=42,
                      title="Vitaliza: quem são os assinantes e o que muda", author="Grupo 01").build(historia, onFirstPage=rodape, onLaterPages=rodape)


def montar(d):
    partes = [
        "# Vitaliza: quem são os assinantes e o que muda",
        "Dados até 30/09/2026.",
    ]
    for secao in (secao_base, secao_segmentos, secao_implicacoes, secao_churn_valor, secao_risco, secao_acao, secao_anexo):
        partes.extend(secao(d))
    return "\n\n".join(partes) + "\n"


def main():
    GRAFICOS.mkdir(parents=True, exist_ok=True)
    d = carregar()
    desenhos = {arquivo: funcao(d) for arquivo, funcao in GRAFICOS_POR_ARQUIVO.items()
                if d["retorno"] is not None or arquivo != "06_grupos_risco.svg"}
    for arquivo, desenho in desenhos.items():
        (GRAFICOS / arquivo).write_text(renderSVG.drawToString(desenho), encoding="utf-8")
    markdown = montar(d)
    (SAIDA / "Executivo_Vitaliza.md").write_text(markdown, encoding="utf-8")
    gerar_pdf(markdown, desenhos, SAIDA / "Executivo_Vitaliza.pdf")
    print(f"Executivo gravado em {SAIDA.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
