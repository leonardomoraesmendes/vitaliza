"""Gera o deck do Conselho (#29) em Markdown, HTML e PDF a partir das saídas dos scripts.

Segue os seis slides do passo a passo da disciplina, com anexos. Rodar antes, nesta ordem:
    python src/reproduzir_entrega_s10.py
    python src/churn_valor_segmentos_s10.py
    python src/deck.py
Saídas em saidas/deck/. Só números agregados.
"""
import json
import re
from functools import lru_cache
from html import escape
from pathlib import Path
from math import exp, factorial
from statistics import NormalDist

import pandas as pd
from reportlab.graphics import renderSVG
from reportlab.graphics.charts.barcharts import HorizontalBarChart, VerticalBarChart
from reportlab.graphics.shapes import Drawing, Rect, String
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

import retorno_grupos_s5 as risco
from planilha_roi import LTV_EM_RISCO, em_mil
from preparar_diagnostico_s5 import FEES, money_cents, timestamps

ROOT = Path(__file__).resolve().parents[1]
JOHN = ROOT / "dados/saidas/s5_john"
LEO = ROOT / "dados/saidas/s5_leo"
VALOR = ROOT / "dados/saidas/s5_churn_valor"
MODELO = ROOT / "dados/saidas/s10/modelo_renovacao.json"
RETORNO = ROOT / "saidas/s5/retorno_grupos"
CAMPANHA = ROOT / "saidas/s5/campanha_segmentos"
S10 = ROOT / "saidas/s10/anexos/resultados_agregados.json"
PLANO = ROOT / "docs/entregas/plano_intervencao.md"
DECISOES = ROOT / "decisoes.md"
SAIDA = ROOT / "saidas/deck"

CAC = 118  # enunciado, seção 03
LIMIAR_DE_COMPARACAO = 0.12  # só para mostrar a troca; o limiar adotado vem da validação
CUSTO_DE_SERVIR = 4.20  # por pessoa por mês, enunciado, seção 03
SEGMENTOS = ["Distantes", "Engajados em vídeo", "Engajados ao ar livre", "Recém-chegados"]
VERDE, VERDE_CLARO, CINZA, TEXTO = (colors.HexColor(c) for c in ("#2f6b45", "#e1eee3", "#9aa89f", "#1d2b22"))
LARGURA, ALTURA, MARGEM = 960, 540, 40
RODAPE = "Vitaliza · Grupo 01 · Dados até 30/09/2026"

pdfmetrics.registerFont(TTFont("Vera", "Vera.ttf"))
pdfmetrics.registerFont(TTFont("VeraBold", "VeraBd.ttf"))


def br(v, casas=0):
    texto = f"{abs(v):,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return ("−" if v < 0 and texto.strip("0,.") else "") + texto


def rs(v, sinal=False):
    return ("−" if v < -0.5 else "+" if sinal and v > 0.5 else "") + "R$ " + br(abs(v))


def csv(pasta, nome):
    return pd.read_csv(pasta / nome, encoding="utf-8")


def ler_json(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- gráficos

def _eixos(grafico):
    for eixo in (grafico.categoryAxis, grafico.valueAxis):
        eixo.labels.fontName = "Vera"
        eixo.labels.fontSize = 9


def barras(titulo, nomes, valores, largura, altura, rotulo, deitado=False, cores=None):
    d = Drawing(largura, altura)
    d.add(String(0, altura - 12, titulo, fontName="VeraBold", fontSize=10, fillColor=TEXTO))
    g = HorizontalBarChart() if deitado else VerticalBarChart()
    if deitado:
        g.x, g.y, g.width, g.height = 215, 8, largura - 270, altura - 32
        nomes, valores = nomes[::-1], valores[::-1]
    else:
        g.x, g.y, g.width, g.height = 30, 24, largura - 40, altura - 56
    g.data = [list(valores)]
    g.categoryAxis.categoryNames = list(nomes)
    _eixos(g)
    g.bars[0].fillColor = VERDE
    for i, cor in enumerate((cores or [])[::-1] if deitado else (cores or [])):
        g.bars[(0, i)].fillColor = cor
    g.valueAxis.valueMin = min(0, min(valores) * 1.9)
    g.valueAxis.valueMax = max(valores) * 1.2
    g.valueAxis.visible = False
    g.categoryAxis.labelAxisMode = "low"
    g.barLabelFormat = rotulo
    g.barLabels.fontName = "Vera"
    g.barLabels.fontSize = 9
    if deitado:
        g.barLabels.boxAnchor = "w"
        g.barLabels.dx = 4
    else:
        g.barLabels.nudge = 9
    d.add(g)
    return d


def _legenda(d, nomes, cores, y):
    x = 0
    for nome, cor in zip(nomes, cores):
        d.add(Rect(x, y, 8, 8, fillColor=cor, strokeColor=None))
        d.add(String(x + 11, y + 1, nome, fontName="Vera", fontSize=8, fillColor=TEXTO))
        x += 24 + pdfmetrics.stringWidth(nome, "Vera", 8)


def empilhado(titulo, nomes, series, legendas, cores, claras, largura, altura):
    """Barras deitadas empilhadas: uma barra por nome, um pedaço por série."""
    d = Drawing(largura, altura)
    d.add(String(0, altura - 12, titulo, fontName="VeraBold", fontSize=10, fillColor=TEXTO))
    _legenda(d, legendas, cores, altura - 28)
    g = HorizontalBarChart()
    g.x, g.y, g.width, g.height = 130, 2, largura - 140, altura - 36
    g.data = [list(reversed(v)) for v in series]
    g.categoryAxis.categoryNames = list(reversed(nomes))
    g.categoryAxis.style = "stacked"
    _eixos(g)
    g.valueAxis.visible = False
    g.valueAxis.valueMin = 0
    g.bars.strokeColor = None
    g.barLabelFormat = lambda v: br(v) if v >= 200 else ""
    g.barLabels.fontName, g.barLabels.fontSize = "Vera", 8
    g.barLabels.boxTarget, g.barLabels.boxAnchor, g.barLabels.nudge = "mid", "c", 0
    for i, (cor, clara) in enumerate(zip(cores, claras)):
        g.bars[i].fillColor = cor
        for j in range(len(nomes)):
            g.barLabels[(i, j)].fillColor = TEXTO if clara else colors.white
    d.add(g)
    return d


def agrupado(titulo, categorias, series, legendas, cores, largura, altura, rotulo):
    d = Drawing(largura, altura)
    d.add(String(0, altura - 12, titulo, fontName="VeraBold", fontSize=10, fillColor=TEXTO))
    _legenda(d, legendas, cores, altura - 28)
    g = VerticalBarChart()
    g.x, g.y, g.width, g.height = 30, 18, largura - 40, altura - 60
    g.data = [list(v) for v in series]
    g.categoryAxis.categoryNames = list(categorias)
    _eixos(g)
    g.valueAxis.visible = False
    g.valueAxis.valueMin = 0
    g.valueAxis.valueMax = max(max(v) for v in series) * 1.2
    for i, cor in enumerate(cores):
        g.bars[i].fillColor = cor
    g.barLabelFormat = rotulo
    g.barLabels.fontName, g.barLabels.fontSize, g.barLabels.nudge = "Vera", 9, 8
    d.add(g)
    return d


# ---------------------------------------------------------------- conteúdo

@lru_cache(maxsize=1)
def cruzamento():
    """Segmento × grupo de risco, risco previsto por segmento e saída dos alertados em datas passadas. Só agregados."""
    _, eventos, periodos, uso = risco.carregar_base()
    f, limiar, pontuar = risco.grupos_de_risco(eventos, periodos, uso)
    f = f.merge(pd.read_csv(risco.VALOR, usecols=["user_id", "cluster"], encoding="utf-8"), on="user_id", validate="one_to_one")
    assert len(f) == risco.PAGANTES
    f["p"] = pontuar(f)
    previsto = f.groupby("cluster").p.mean() * 100
    tabela = pd.crosstab(f.cluster, f.grupo).reindex(columns=risco.GRUPOS, fill_value=0)
    oficial = csv(RETORNO, "grupos.csv").set_index("grupo").pessoas
    assert (tabela.sum() == oficial.reindex(risco.GRUPOS)).all(), "grupos diferentes dos de retorno_grupos_s5"
    datas = {}
    for dia in ["2026-06-01", "2026-08-01"]:  # fora dos meses usados no treino
        antes = risco.classificar(risco.retrato(dia, eventos, periodos, uso), pontuar, limiar)
        alerta = antes.grupo == "Renovação ligada, em risco"
        sem = ~antes.desligada & ~antes.alerta
        datas[dia] = {"alertados": antes.saiu[alerta].mean() * 100, "sem": antes.saiu[sem].mean() * 100,
                      "nao_acordar": antes.saiu[antes.grupo == "Não acordar"].mean() * 100,
                      "demais": antes.saiu[antes.grupo == "Demais"].mean() * 100,
                      "previsto": pontuar(antes).mean() * 100, "observado": antes.saiu.mean() * 100,
                      "saidas": int(antes.saiu.sum()), "capturadas": int(antes.saiu[alerta].sum()),
                      "saidas_desligadas": int(antes.saiu[antes.desligada].sum())}
        renovam = antes[~antes.desligada]
        p_renovam = pontuar(renovam)
        for nome, corte in (("atual", limiar), ("menor", LIMIAR_DE_COMPARACAO)):
            alertados = renovam.saiu[p_renovam >= corte]
            datas[dia][nome] = {"alertados": len(alertados), "precisao": alertados.mean() * 100,
                                "recall": alertados.sum() / renovam.saiu.sum() * 100}
    return tabela, datas, limiar, previsto, f.p.mean() * 100


def modelo():
    m = csv(RETORNO, "modelo_teste.csv").iloc[0]
    renovam = ler_json(MODELO)["logistica_renovacao"]["renovam"]
    return m, renovam


def limite_do_modelo():
    """Quem renova, no teste de 01/08/2026, por plano: onde o alerta separa pouco e onde ele não chega."""
    j = ler_json(MODELO)
    mensais = j["logistica_renovacao"]["mensais_renovam"]
    perto = next(e for e in j["erros_por_estrato"] if not e["desligada"] and e["plano"] == "anual_perto")
    assert perto["alertas"] == 0, "algum anual perto da renovação passou a receber alerta: reescreva o texto"
    return {"auc": mensais["auc"], "precisao": mensais["precisao"] * 100,
            "base": mensais["saidas"] / mensais["n"] * 100, "mensais": mensais["n"],
            "perto": {"n": perto["n"], "saidas": perto["saidas"], "taxa": perto["saidas"] / perto["n"] * 100}}


def saidas_por_canal():
    canal = csv(JOHN, "churn_por_canal_mes.csv").query("'2026-06' <= mes <= '2026-09'").groupby("canal_cobranca").perdas.sum()
    return float(canal[["app_store", "google_play"]].sum()), float(canal[["web_cartao", "web_pix"]].sum())


def contribuicao_de_quem_saiu_pelo_site():
    """Saídas pelo site de junho a setembro de 2026 e a contribuição mensal média dessas pessoas, pela última cobrança aprovada."""
    _, _, periodos, _ = risco.carregar_base()
    pagos = risco.ler("pagamentos")
    pagos = pagos[pagos.status == "aprovado"].copy()
    pagos["ts"], pagos["centavos"] = timestamps(pagos.data_hora), money_cents(pagos.valor)
    pagos = pagos.sort_values(["ts", "pagamento_id"]).drop_duplicates(["user_id", "ts", "centavos"])
    partes = []
    for inicio in pd.date_range("2026-06-01", "2026-09-01", freq="MS"):
        saidas = periodos[(periodos.inicio_ts < inicio) & (periodos.fim_ts >= inicio)
                          & (periodos.fim_ts < inicio + pd.offsets.MonthBegin(1))
                          & periodos.canal_cobranca.isin(["web_cartao", "web_pix"])]
        ultima = pagos.merge(saidas[["user_id", "fim_ts", "plano"]], on="user_id")
        ultima = ultima[ultima.ts < ultima.fim_ts].drop_duplicates("user_id", keep="last")
        assert len(ultima) == len(saidas), "saída pelo site sem cobrança anterior"
        partes.append(ultima)
    x = pd.concat(partes)
    assert x.metodo.map(FEES).notna().all()
    liquido = x.centavos / 100 / x.plano.map({"anual": 12, "mensal": 1}) * (1 - x.metodo.map(FEES))
    return len(x), float((liquido - CUSTO_DE_SERVIR).mean())


def segmentos():
    perfil = csv(LEO, "perfil_segmentos.csv").set_index("segmento")
    churn = csv(VALOR, "churn_setembro_por_segmento.csv").set_index("segmento")
    valor = csv(VALOR, "valor_renovacao_por_segmento.csv").set_index("segmento")
    return perfil, churn, valor


def slide_diagnostico():
    mensal = csv(JOHN, "churn_mensal.csv").set_index("mes")
    ano = csv(JOHN, "churn_por_ano.csv").set_index("ano").media_mensal_simples_pct
    plano = csv(JOHN, "churn_por_plano_mes.csv").set_index(["mes", "plano"]).churn_pct
    uso = csv(JOHN, "churn_uso_anterior.csv").query("ano == 2026").set_index("faixa_uso_anterior").churn_pct
    pagantes = int(csv(JOHN, "base_corte_resumo.csv").assinantes.sum())
    contrib = csv(VALOR, "valor_renovacao_por_segmento.csv").contribuicao_equivalente_mes.sum() / pagantes
    ltv = contrib / (ano.loc[2026] / 100)
    pico, set_ = mensal.loc["2026-04"], mensal.loc["2026-09"]
    assert mensal.churn_pct.idxmax() == "2026-04", "o pior mês mudou: reescreva o texto"
    deste_ano = mensal[mensal.index >= "2026-01"].churn_pct
    assert deste_ano.idxmin() == "2026-09" and set_.churn_pct < ano.loc[2025], "setembro mudou: reescreva o título e o texto"
    baixo, alto = mensal.loc["2025-06"].churn_pct, mensal.loc["2025-08"].churn_pct
    assert baixo < set_.churn_pct + 0.1 and alto > baixo + 1
    meses = "jan fev mar abr mai jun jul ago set out nov dez".split()
    nomes = [meses[int(m[5:]) - 1] + "/" + m[2:4] for m in mensal.index]
    return {
        "titulo": f"O churn médio subiu de {br(ano.loc[2025], 2)}% para {br(ano.loc[2026], 2)}% ao mês; caiu desde o pico de "
                  f"abril e fechou setembro em {br(set_.churn_pct, 2)}%",
        "tiles": [
            (f"{br(ano.loc[2025], 2)}%", "churn médio mensal em 2025"),
            (f"{br(ano.loc[2026], 2)}%", "churn médio mensal de jan a set/2026"),
            ("R$ " + br(ler_json(S10)["liquido_perdido_set"] / 1000, 1) + " mil",
             f"líquidos por mês ligados às {br(set_.perdas)} saídas de setembro"),
            (br(ltv / CAC, 2), f"LTV/CAC, estimativa do deck: {rs(contrib)} por mês ÷ churn = {rs(ltv)}, sobre CAC de R$ {CAC}"),
        ],
        "graficos": [("01_saidas_mes", barras(
            "Saídas de assinantes por mês, jan/2025 a set/2026", nomes, [float(v) for v in mensal.perdas], 880, 190,
            lambda v: br(v), cores=[VERDE if m == "2026-04" else CINZA for m in mensal.index]))],
        "pontos": [
            f"Abril de 2026: {br(pico.perdas)} saídas de {br(pico.expostos)}. Coincide com o reajuste do mensal em 01/03: "
            f"no mensal, {br(plano.loc[('2026-04', 'mensal')], 1)}% contra {br(plano.loc[('2025-04', 'mensal')], 1)}% um ano antes.",
            f"O preço não explica tudo: o anual, sem reajuste registrado, foi de {br(plano.loc[('2025-04', 'anual')], 1)}% a "
            f"{br(plano.loc[('2026-04', 'anual')], 1)}% no mesmo mês. Hipótese a testar, não causa provada.",
            f"Sem treino no mês anterior, {br(uso.loc['0 treinos'], 1)}% saem; com oito ou mais, {br(uso.loc['8+ treinos'], 1)}% "
            "(2026). É associação, mas é o sinal que chega antes do cancelamento.",
            f"Por que agora: setembro foi o mês mais baixo de 2026, mas um mês não é tendência (em 2025, foi de {br(baixo, 2)}% em "
            f"junho a {br(alto, 2)}% em agosto); e o Strava passou a analisar cada treino (2024) e anunciou a compra do Runna (2025).",
            "A pergunta: reagir quando a pessoa cancela ou agir antes, pelo que ela está fazendo no app?",
        ],
        "fonte": "Eventos de assinatura, pagamentos e uso mensal até 30/09/2026. Preço, CAC e Strava: enunciado (case v1).",
        "notas": ["Churn do mês = saídas ÷ pagantes no início do mês.",
                  f"Setembro de 2025 teve {br(mensal.loc['2025-09'].churn_pct, 2)}%: o último mês também está abaixo do mesmo mês do ano anterior.",
                  "LTV: contribuição média (líquido de taxas menos R$ 4,20 de custo de servir) ÷ churn médio de 2026, sem desconto no tempo.",
                  "O valor ligado às saídas soma a última cobrança líquida mensalizada; não é perda futura garantida."],
    }


def slide_quem_cancela():
    perfil, churn, valor = segmentos()
    tabela_risco, datas, _, previsto, media_risco = cruzamento()
    cluster = ler_json(LEO / "resumo.json")
    pagantes = int(perfil.assinantes.sum())
    media_churn = churn.expiracoes.sum() / churn.pagantes_inicio.sum() * 100
    media_valor = valor.contribuicao_equivalente_mes.sum() / valor.pagantes.sum()
    assert churn.loc[3].churn_setembro_pct < media_churn, "os Recém-chegados mudaram: reescreva o texto"
    linhas = [["Segmento", "Pagantes", "Como usa (medianas)", "Saíram em setembro", "Risco em 60 dias (modelo)",
               "Contribuição por pessoa (parte do total)", "Valor × risco"]]
    assert previsto.idxmax() == 0 and previsto.loc[3] > media_risco, "o risco por segmento mudou: reescreva o título"
    assert (valor.contribuicao_equivalente_mes / valor.pagantes).idxmax() == 3
    for k, nome in enumerate(SEGMENTOS):
        p, c, v = perfil.loc[k], churn.loc[k], valor.loc[k]
        por_pessoa = v.contribuicao_equivalente_mes / v.pagantes
        linhas.append([
            nome,
            f"{br(p.assinantes)} ({br(p.assinantes / pagantes * 100, 1)}%)",
            f"{br(p.dias_ativos_90d_mediana)} dias ativos em 90 · {br(p.proporcao_video_mediana * 100)}% em vídeo · "
            f"{br(p.tempo_assinatura_dias_mediana)} dias de casa",
            f"{br(c.churn_setembro_pct, 1)}% ({br(c.expiracoes)} de {br(c.pagantes_inicio)})",
            f"{br(previsto.loc[k], 1)}%",
            f"{rs(por_pessoa)} ({br(v.participacao_contribuicao_pct, 1)}%)",
            f"valor {'alto' if por_pessoa > media_valor else 'baixo'}, "
            f"risco {'alto' if previsto.loc[k] > media_risco else 'baixo'}",
        ])
    em_risco = tabela_risco["Renovação ligada, em risco"]
    quietos = tabela_risco["Não acordar"]
    ago = datas["2026-08-01"]
    curtos = ["Desligada, vence em breve", "Desligada, vence depois", "Não acordar", "Ligada, em risco", "Demais"]
    cores = [colors.HexColor(c) for c in ("#8c3b2a", "#d0873f", "#9aa89f", "#2f6b45", "#d5e6d9")]
    return {
        "titulo": "Os Distantes têm o maior risco; os Recém-chegados juntam risco previsto acima da média e o maior valor por pessoa",
        "graficos": [("02_segmento_risco", empilhado(
            "Pagantes por segmento e grupo de risco, 30/09/2026", SEGMENTOS,
            [[float(v) for v in tabela_risco[g]] for g in risco.GRUPOS], curtos, cores,
            [False, False, True, False, True], 880, 160))],
        "tabela": linhas,
        "larguras": [1.35, 0.95, 2.1, 1.15, 0.85, 1.15, 0.9],
        "corpo": 8.2,
        "texto": 9.6,
        "pontos": [
            f"Dos {br(em_risco.sum())} em risco que ainda renovam, {br(em_risco.loc[3])} são Recém-chegados, que em setembro saíram "
            f"{br(churn.loc[3].churn_setembro_pct, 1)}% (carteira: {br(media_churn, 2)}%): o risco maior é o previsto para 60 dias. "
            "O risco dos Distantes vem de quem já desligou a renovação.",
            f"Não acordar: {br(quietos.sum())} anuais que renovam e não treinaram em setembro ({br(quietos.loc[0])} Distantes). "
            f"Ficam sem contato porque saem pouco: {br(ago['nao_acordar'], 1)}% em 60 dias no teste de 01/08, contra "
            f"{br(ago['demais'], 1)}% dos demais.",
            "Desde o Artefato 1: os segmentos passaram a ser descritos por como a pessoa treina, com um só nome, e quem recebe "
            "ação é definido pelo grupo de risco, como pediu a devolutiva (pessoas primeiro, churn como desdobramento).",
            f"Ressalva: tamanhos na carteira de 30/09 ({br(pagantes)}); os segmentos são tendências, não tipos fechados "
            f"(silhueta {br(cluster['silhueta'], 2)}).",
        ],
        "fonte": "Eventos de assinatura e uso. Churn de setembro com o segmento calculado só até 31/08. Grupos: decisão de 16/12/2026.",
        "notas": [f"Valor × risco: acima ou abaixo da média de {rs(media_valor)} de contribuição e de {br(media_risco, 1)}% de risco previsto.",
                  f"Calibração no teste de 01/08: o modelo previu {br(ago['previsto'], 1)}% de saída em 60 dias e saíram {br(ago['observado'], 1)}%.",
                  f"Churn médio de setembro: {br(media_churn, 2)}%.",
                  "O modelo usa o tempo de assinatura, e os Recém-chegados são definidos por ele: parte da concentração vem daí.",
                  f"Os segmentos se repetem ao reamostrar (concordância de {br(cluster['ari_medio'], 2)}).",
                  "Onde reproduzir: src/clusterizacao_s5.py, src/churn_valor_segmentos_s10.py e src/retorno_grupos_s5.py."],
    }


def slide_caminhos():
    loja, site = saidas_por_canal()
    _, renovam = modelo()
    grupos = csv(RETORNO, "grupos.csv").set_index("grupo")
    camp = ler_json(S10)["campanha"]
    ganho = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"]).loc[("desafio", "30 dias")]
    saidas_site, valor_a = contribuicao_de_quem_saiu_pelo_site()
    assert saidas_site == site, "as saídas pelo site divergem de churn_por_canal_mes.csv"
    site_mes = site / 4
    risco_g = grupos.loc["Renovação ligada, em risco"]
    saem_60 = risco_g.pessoas * renovam["precisao"]
    teto_a = site_mes * valor_a * 3
    valor_b = float(csv(RETORNO, "retorno_por_acao.csv").set_index("acao").loc["desafio", "valor_por_quem_fica"])
    em_jogo_b = saem_60 * valor_b / 2
    assert teto_a > em_jogo_b, "A deixou de ter o teto maior: reescreva o título"
    teste = cruzamento()[1]["2026-08-01"]
    alcance_b = teste["capturadas"] / teste["saidas"] * 100
    alcance_a = site / (loja + site) * 100
    assert alcance_a > alcance_b, "B passou a alcançar mais que A: reescreva o texto"
    return {
        "titulo": "No papel, o teto de A é maior; só a prevenção alcança quem paga na loja e teve efeito testado em sorteio, "
                  "ainda incerto",
        "graficos": [("03_saidas_canal", barras(
            "Saídas de junho a setembro de 2026, por onde a pessoa paga", ["Loja (App Store e Google Play)", "Site (cartão e Pix)"],
            [loja, site], 880, 110, lambda v: br(v), deitado=True, cores=[VERDE, CINZA]))],
        "tabela": [
            ["Critério", "A · Oferta ao cancelar no site", "B · Prevenção por sinais de uso"],
            ["Alcance", f"só quem cancela no site: no máximo {br(site)} das {br(loja + site)} saídas de junho a setembro "
             f"({br(alcance_a)}%)",
             f"todos os canais, antes do cancelamento; no teste de 01/08, achou {br(teste['capturadas'])} das "
             f"{br(teste['saidas'])} saídas em 60 dias ({br(alcance_b)}%)"],
            ["Impacto: 3 meses de contribuição de quem sairia",
             f"teto de {rs(teto_a)} por mês ({br(site_mes)} saídas × R$ {br(valor_a * 3, 2)}, de quem saiu pelo site)",
             f"{rs(em_jogo_b)} por mês ({br(saem_60)} saídas esperadas em 60 dias × R$ {br(valor_b, 2)}, de quem está em risco, ÷ 2)"],
            ["Efeito", "nenhum teste feito",
             f"desafio em quem está em risco: +{br(ganho.ganho_pp, 1)} p.p. de permanência em 30 dias (IC 95%: {br(ganho.ic95_inf, 1)} a "
             f"{br(ganho.ic95_sup, 1)}); na base toda, saída de {br(camp['desafio']['mean'] * 100, 2)}% contra "
             f"{br(camp['controle']['mean'] * 100, 2)}% no controle"],
            ["Prazo", "não estimado", "primeiro contato na semana 6 (marco proposto)"],
            ["Risco", "não vê o cancelamento feito na loja",
             f"o contato pode incomodar ou adiantar a saída; {br(100 - renovam['precisao'] * 100)}% dos alertados ficariam mesmo sem ele"],
            ["Frente ao Strava", "reage ao pedido de saída; não personaliza o treino", "usa o histórico de treino para personalizar"],
        ],
        "larguras": [1.2, 2, 2.4],
        "pontos": [f"O melhor argumento de A é alcançar mais ({br(alcance_a)}% das saídas, contra {br(alcance_b)}%), com teto maior e "
                   f"sem incomodar os outros. Mas isso supõe reter todos, A não vê a loja ({br(loja / (loja + site) * 100)}% das saídas) "
                   f"e não há teste do efeito. Quem já desligou a renovação ({br(teste['saidas_desligadas'] / teste['saidas'] * 100)}% "
                   "das saídas do teste) fica com a reação do slide 5."],
        "fonte": "Eventos de assinatura e pagamentos de junho a setembro de 2026; modelo testado em 01/08/2026; campanha sorteada "
                 "de 10/08/2026.",
        "notas": ["O teto de A supõe que a oferta retém todas as saídas pelo site, inclusive as de falha de pagamento; é o máximo, não a estimativa.",
                  "Cada lado usa a contribuição do próprio público: A, a de quem saiu pelo site de junho a setembro (média mensal "
                  "das quatro safras, pela última cobrança aprovada); B, a de quem está em risco no corte.",
                  "Em B, as saídas esperadas são os alertados vezes a precisão do teste; o ciclo de 60 dias foi dividido por 2.",
                  "Saídas contam quem assinava no início de cada mês, como o churn do slide 1; quem entrou e saiu no mesmo mês fica fora.",
                  "Os alcances vêm de janelas diferentes (A, junho a setembro; B, 60 dias a partir de 01/08): compare as proporções.",
                  f"{br(teste['capturadas'])} são as saídas achadas no teste; {br(saem_60)}, as esperadas entre os alertados do corte."],
    }


def slide_recomendacao():
    tabela_risco, datas, limiar = cruzamento()[:3]
    m, r = modelo()
    lim = limite_do_modelo()
    em_risco = tabela_risco["Renovação ligada, em risco"]
    acoes, total, _ = custos_rodada()
    atual, menor = datas["2026-08-01"]["atual"], datas["2026-08-01"]["menor"]
    assert round(atual["recall"]) == round(r["recall"] * 100), "o teste do deck diverge das métricas do modelo"
    reacao = (acoes.loc["atendimento", "custo_fixo"] + acoes.loc["whatsapp", "custo_fixo"]) / total.custo_fixo * 100
    linhas = [["Segmento", "Em risco", "Quando e em que tom", "Hipótese de saída a testar", "Teste e medida"]]
    textos = {
        3: ("fim do dia; primeira meta, escolhida pela pessoa", "não chegam a criar o hábito", "sugerir pessoas para seguir; treinos e conexões nas primeiras semanas"),
        1: ("fim do dia; rotina e momento para si", "a rotina semanal se desfaz", "série semanal de força, HIIT e ioga; sessões por semana"),
        2: ("fim do dia; meta de distância ou ritmo", "a meta perde o sentido sem variação", "força curta para corredores; 1ª sessão e repetição"),
        0: ("de manhã; recomeço curto, sem citar a ausência", "perderam o hábito", "recomeço ao ar livre; quantos voltam a treinar em 30 dias"),
    }
    for k in [3, 1, 2, 0]:
        linhas.append([SEGMENTOS[k], br(em_risco.loc[k]), *textos[k]])
    return {
        "titulo": f"Propomos começar pela prevenção (B), nos {br(em_risco.sum())} em risco, e reagir a quem desliga a renovação",
        "tiles": [
            (f"{br(limiar * 100, 1)}%", "de risco em 60 dias: o limiar do alerta"),
            (f"{br(r['recall'] * 100)}%", "das saídas de quem ainda renova são encontradas"),
            (f"{br(r['precisao'] * 100)}%", "dos alertados, entre quem ainda renova, saem em 60 dias"),
            (br(lim["auc"], 3), f"AUC entre os mensais que renovam ({br(r['auc'], 2)} com os anuais juntos)"),
        ],
        "graficos": [("04_alerta_confirmado", agrupado(
            "Saíram em 60 dias (%): alertados pelo modelo × quem renova sem alerta",
            ["a partir de 01/06/2026", "a partir de 01/08/2026"],
            [[datas[d]["alertados"] for d in datas], [datas[d]["sem"] for d in datas]],
            ["alertados", "sem alerta"], [VERDE, CINZA], 880, 130, lambda v: br(v, 1)))],
        "tabela": linhas,
        "larguras": [1.3, 0.6, 1.9, 1.7, 2.4],
        "corpo": 8.4,
        "texto": 9.6,
        "pontos": [
            "Três razões: alcança quem paga na loja; o contato custa centavos, então alertar quem ficaria custa pouco; e o efeito "
            "é medido contra um grupo de controle antes de ampliar.",
            f"Limiar: percentil 80 da validação, {br(limiar * 100, 1)}% (decisão de 16/12). No teste, com "
            f"{br(LIMIAR_DE_COMPARACAO * 100)}% o modelo acharia {br(menor['recall'])}% das saídas de quem renova, e não "
            f"{br(atual['recall'])}%, mas alertaria {br(menor['alertados'])} pessoas em vez de {br(atual['alertados'])}, com "
            f"{br(menor['precisao'])}% de acerto contra {br(atual['precisao'])}%. O ganho do desafio só foi medido acima do limiar atual.",
            f"Limite do modelo: entre os mensais que renovam, {br(lim['precisao'], 1)}% dos alertados saíram em 60 dias, contra "
            f"{br(lim['base'], 1)}% do grupo (AUC {br(lim['auc'], 3)}); os anuais perto da renovação não recebem alerta, e "
            f"{br(lim['perto']['saidas'])} de {br(lim['perto']['n'])} saíram ({br(lim['perto']['taxa'], 1)}%). Quem desliga a renovação recebe uma reação (slide 5), "
            f"{br(reacao)}% do custo da rodada.",
            "Marcos propostos: semana 4, consentimento e sorteio prontos; semana 6, início do contato; semana 10, primeira leitura "
            "para manter, ajustar ou parar. Se o consentimento atrasar, os outros marcos atrasam junto.",
        ],
        "fonte": "Modelo logístico com a renovação; limiar da validação de 01/05/2026, teste em 01/08/2026. Grupos em 30/09/2026.",
        "notas": [f"A AUC de {br(r['auc'], 2)} entre quem renova junta os dois planos e mede, em boa parte, o modelo separar "
                  f"mensais de anuais. Entre os {br(lim['mensais'])} mensais que renovam, a ordenação é fraca: o alerta serve para "
                  "escolher quem entra no teste, não para prometer quem sairia.",
                  f"Em toda a base, o modelo acha {br(m.saidas_capturadas)} das {br(m.saidas_60d)} saídas; a maior parte das que "
                  "ficam de fora deste slide são de quem já desligou a renovação e avisa sozinho.",
                  "As hipóteses por segmento são propostas a testar, não causas medidas.",
                  "Onde reproduzir: src/retorno_grupos_s5.py e saidas/s5/retorno_grupos/modelo_teste.csv."],
    }


def ltv_em_risco():
    """LTV em risco em 60 dias, gravado por src/planilha_roi.py com a mesma conta da planilha; o plano cita o mesmo número."""
    ltv = ler_json(LTV_EM_RISCO)
    total, em_risco = em_mil(ltv["com_contato"]), em_mil(ltv["por_grupo"]["Renovação ligada, em risco"])
    plano = PLANO.read_text(encoding="utf-8")
    assert total in plano and em_risco in plano, "o plano cita outro LTV em risco: atualize o plano"
    return total, em_risco, em_mil(ltv["por_grupo"]["Renovação desligada, vence em breve"])


def custos_rodada():
    acoes = csv(RETORNO, "retorno_por_acao.csv").set_index("acao")
    total = acoes.loc["total sem o cupom"]
    zap = acoes.loc["whatsapp"]
    sem_zap = total["resultado_30 dias"] - zap["resultado_30 dias"] - zap.custo_fixo
    return acoes, total, sem_zap


def chance_de_ver_o_ganho(cenario, tratados, controle):
    """Chance de o IC de 95% excluir zero se o ganho de agosto for real (aproximação normal, erro escalado pelo tamanho)."""
    g = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"]).loc[("desafio", cenario)]
    erro = (g.ic95_sup - g.ic95_inf) / (2 * 1.959964) * ((1 / tratados + 1 / controle) / (1 / g.tratados + 1 / g.controle)) ** 0.5
    return NormalDist().cdf(g.ganho_pp / erro - 1.959964)


def slide_plano():
    acoes, total, sem_zap = custos_rodada()
    grupos = csv(RETORNO, "grupos.csv").set_index("grupo").pessoas
    teto = csv(RETORNO, "teto.csv")
    premissas = csv(RETORNO, "premissas.csv").set_index("premissa").valor
    tabela_risco = cruzamento()[0]
    em_risco = int(grupos["Renovação ligada, em risco"])
    controle_desafio = round(em_risco * float(premissas["controle_desafio"]))
    amostra = int(float(premissas["amostra_cupom"]))
    depois = int(grupos["Renovação desligada, vence depois"])
    zap_tratados = int(acoes.loc["whatsapp", "tratados"])
    atendidos = int(acoes.loc["atendimento", "tratados"])
    assert em_risco - controle_desafio - amostra == int(acoes.loc["desafio", "tratados"])

    medidos = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"])

    def ganho(acao):
        d30, d52 = medidos.loc[(acao, "30 dias")], medidos.loc[(acao, "52 dias")]
        if d30.ganho_pp == d52.ganho_pp:
            return f"+{br(d30.ganho_pp, 2)} (IC {br(d30.ic95_inf, 2)} a {br(d30.ic95_sup, 2)})"
        return f"+{br(d30.ganho_pp, 2)} / +{br(d52.ganho_pp, 2)}"  # duas casas: o CSV já vem arredondado

    def por_pessoa(chave):
        return "R$ " + br(acoes.loc[chave, "valor_por_quem_fica"], 2)

    zap_ic = medidos.loc[("whatsapp", "30 dias")]
    assert zap_ic.ic95_inf < 0 < zap_ic.ic95_sup, "o ganho do WhatsApp mudou: reescreva o texto"
    peso_atendimento = acoes.loc["atendimento", "custo_fixo"] / total.custo_fixo * 100

    def valores(chave):
        a = acoes.loc[chave]
        return [rs(a.custo_fixo), rs(a.resultado_zero, True), rs(a["resultado_30 dias"], True), rs(a["resultado_52 dias"], True)]

    tratados_desafio = int(acoes.loc["desafio", "tratados"])
    chance = [chance_de_ver_o_ganho(c, tratados_desafio, controle_desafio) * 100 for c in ("30 dias", "52 dias")]
    ia = float(premissas["ia_por_tratado"]) * (acoes.loc["total sem o cupom", "tratados"] + amostra)
    roi = [total[c] / total.custo_fixo * 100 for c in ("resultado_zero", "resultado_30 dias", "resultado_52 dias")]
    cenarios = [float(total.resultado_zero), float(total["resultado_30 dias"]), float(total["resultado_52 dias"])]
    ltv_total, ltv_risco, ltv_breve = ltv_em_risco()
    return {
        "titulo": f"A rodada custa {rs(total.custo_fixo)} e se paga em {br(total['payback_meses_30 dias'], 1)} meses "
                  "se o efeito de 30 dias se repetir",
        "graficos": [("05_saldo_cenarios", barras(
            "Saldo de uma rodada, sem o cupom (R$)", ["sem efeito", "efeito de 30 dias", "efeito de 52 dias"],
            cenarios, 880, 112, lambda v: rs(v, True), cores=[CINZA, VERDE, VERDE]))],
        "tabela": [
            ["Sinal e gatilho", "Canal e oferta", "Tratados / controle", "Ganho 30 / 52 dias (p.p.)", "Valor por quem fica",
             "Custo", "Sem efeito", "30 dias", "52 dias"],
            ["Em risco, na lista mensal do modelo", "e-mail e push: desafio de 6 semanas",
             f"{br(acoes.loc['desafio', 'tratados'])} / {br(controle_desafio)}", ganho("desafio"), por_pessoa("desafio"),
             *valores("desafio")],
            ["Desligou, anual a até 60 dias do fim", "atendimento humano: 1 mês grátis se religar",
             f"{br(atendidos)} / {br(atendidos)}", "sem medida", por_pessoa("atendimento") + " − mês grátis",
             *valores("atendimento")],
            ["Desligou, anual com mais de 60 dias", "WhatsApp: plano de treino (proposta)",
             f"{br(zap_tratados)} / {br(depois - zap_tratados)}", ganho("whatsapp"), por_pessoa("whatsapp"), *valores("whatsapp")],
            ["Total sem o cupom", "", br(total.tratados), "", "", *valores("total sem o cupom")],
            ["Amostra do em risco (mensal)", "30% por 3 meses, com 10% de resgate", f"{br(amostra)} (dentro do em risco)",
             ganho("cupom"), por_pessoa("desafio"), *valores("cupom, resgate de 10%")],
            ["Desligou, mensal (no dia)", "e-mail: pausa de até 60 dias", "metade / metade", "sem medida", "", "menos de R$ 5",
             "não estimado", "", ""],
            ["Não acordar; demais", "nenhum contato; push semanal",
             f"{br(grupos['Não acordar'])}; {br(grupos['Demais'])}", "", "", "R$ 0", "só acompanhar", "", ""],
        ],
        "larguras": [1.75, 1.8, 0.95, 1.2, 0.95, 0.65, 0.75, 0.75, 0.75],
        "corpo": 7.9,
        "texto": 9.4,
        "pontos": [
            f"Proposta ao Conselho: aprovar uma rodada de teste de {rs(total.custo_fixo)}, sem ampliar antes da leitura da semana 10. "
            f"O saldo de 30 dias depende do WhatsApp, cujo ganho (religação, medido em e-mail e push) não se distingue de zero; "
            f"sem ele, {rs(sem_zap)}. Em jogo: {ltv_total} de LTV em risco em 60 dias nos grupos com contato ({ltv_risco} no "
            "em risco), perda esperada e não receita garantida.",
            f"ROI (saldo ÷ custo): {br(roi[0])}% sem efeito, +{br(roi[1])}% com o de 30 dias, +{br(roi[2])}% com o de 52. Quem fica vale "
            f"3 meses de contribuição; a religação do anual, 12. O atendimento é {br(peso_atendimento)}% do custo, não tem ganho "
            f"medido e só se paga com {br(acoes.loc['atendimento', 'empata_com_pp'], 1)} p.p.: é custo de aprender.",
            f"Orçamento: {rs(teto.valor[0])} com todos os meses grátis ({br(teto.uso_pct[0])}% de R$ 40.000); pior caso com cupom, "
            f"{rs(teto.valor[1])} ({br(teto.uso_pct[1])}%). IA: {rs(ia)} na rodada, premissa de R$ "
            f"{br(float(premissas['ia_por_tratado']), 2)} por pessoa até a cotação do provedor.",
            "KPIs: permanência em 30 e 60 dias contra o controle, ganho em p.p., religação, resgate, descadastro e payback. "
            "A semana 10 não amplia: ampliar só com as rodadas somadas, intervalo de 95% acima de zero e ganho acima do empate "
            "(proposta). Reavaliar todo mês.",
        ],
        "fonte": "Retorno por grupo, com os ganhos da campanha de agosto como hipótese. Canais, tetos e ofertas: enunciado, seção 03.",
        "notas": [f"LTV em risco: contribuição ÷ churn mensal do plano em 2026 × chance de saída em 60 dias, pessoa a pessoa "
                  f"(decisão de 19/12). {ltv_breve} dos {ltv_total} são dos que desligaram e vencem em breve. Conta aberta na "
                  "aba \"LTV em risco\" da planilha de ROI.",
                  f"Payback com o efeito de 52 dias: {br(total['payback_meses_52 dias'], 1)} mês.",
                  f"Uma rodada sozinha quase não decide: se o ganho for real, o intervalo de 95% do desafio exclui zero em cerca de "
                  f"{br(chance[0])}% das vezes em 30 dias e {br(chance[1])}% em 52.",
                  "Em caixa, a contribuição do WhatsApp só entra na renovação anual; sem ela, o desafio cobre "
                  f"{rs(acoes.loc['desafio', 'contribuicao_mensal_retida_30 dias'] * 3)} dos {rs(total.custo_fixo)} em 3 meses.",
                  "Onde reproduzir: src/retorno_grupos_s5.py, com as fórmulas em saidas/s5/retorno_grupos/retorno_por_acao.csv."],
    }


def slide_riscos():
    m, renovam = modelo()
    lim = limite_do_modelo()
    acoes, total, sem_zap = custos_rodada()
    grupos = csv(RETORNO, "grupos.csv").set_index("grupo")
    datas = cruzamento()[1]
    ganhos = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"]).ganho_pp
    premissas = csv(RETORNO, "premissas.csv").set_index("premissa").valor
    valor = float(acoes.loc["desafio", "valor_por_quem_fica"])
    resgate = float(premissas["custo_por_resgate_cupom"])
    empate = {c: (ganhos[("cupom", c)] - ganhos[("desafio", c)]) / 100 * valor / resgate * 100 for c in ("30 dias", "52 dias")}
    em_risco = int(grupos.loc["Renovação ligada, em risco", "pessoas"])
    cupom_todos = em_risco * (float(premissas["email_por_tratado"]) + float(premissas["ia_por_tratado"]) + resgate)
    quietos = grupos.loc["Não acordar"]
    esperadas = quietos.pessoas * datas["2026-08-01"]["nao_acordar"] / 100
    alarme = next(k for k in range(1, 100)
                  if 1 - sum(exp(-esperadas) * esperadas ** i / factorial(i) for i in range(k)) < 0.02)
    convidados = int(acoes.loc["desafio", "tratados"])
    controle = round(em_risco * float(premissas["controle_desafio"]))
    d = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"]).loc[("desafio", "30 dias")]
    meia_largura = (d.ic95_sup - d.ic95_inf) / 2 * ((1 / convidados + 1 / controle) / (1 / d.tratados + 1 / d.controle)) ** 0.5
    return {
        "titulo": "O maior risco é ampliar antes de o efeito estar medido; cada risco tem um sinal e um plano B",
        "graficos": [("06_auc_renovacao", barras(
            "AUC do modelo no teste de 01/08/2026", ["Todos os pagantes", "Só quem ainda renova", "Só os mensais que renovam"],
            [float(m.auc), float(renovam["auc"]), float(lim["auc"])], 880, 110, lambda v: br(v, 2), deitado=True,
            cores=[CINZA, CINZA, VERDE]))],
        "tabela": [
            ["Risco", "Tamanho", "Sinal de alerta", "Plano B"],
            ["Premissa mais frágil: o efeito de agosto não se repete",
             f"a rodada de {rs(total.custo_fixo)} sem retorno",
             "tratados e controle com a mesma permanência em 30 dias", "manter só o desafio e não ampliar"],
            ["Limites do dado: a loja não informa o motivo; efeitos recortados depois do sorteio",
             "segmentos e causas são hipóteses", "o ganho some no controle novo", "tratar tudo como teste; não inferir motivo"],
            ["Acordar quem ficaria: o convite antecipar a saída",
             f"{br(convidados)} convidados; {br(quietos.pessoas)} ficam de fora "
             f"({rs(quietos.pessoas * quietos.contribuicao_mensal_media)} por mês)",
             f"convidados ficando menos que o controle (IC 95%), ou {alarme} ou mais saídas no Não acordar em 60 dias (propostos)",
             "parar o convite e manter o Não acordar sem contato"],
            ["LGPD: base legal e consentimento por canal ainda pendentes",
             "sem consentimento, as listas de contato encolhem", "descadastro, reclamação, cadastro sem aceite",
             "não ligar o envio antes das checagens (anexo)"],
            ["Degradação do modelo, ou apoio em quem já desligou",
             f"AUC de {br(m.auc, 2)} no total, {br(renovam['auc'], 2)} entre quem renova e {br(lim['auc'], 3)} entre os mensais "
             "que renovam; nenhum alerta nos anuais perto da renovação",
             f"AUC de quem renova e não recebeu ação abaixo de {br(renovam['auc'] - 0.05, 2)} (limite proposto)",
             "medir todo mês, com o controle ponderado, e retreinar"],
        ],
        "larguras": [2.2, 1.7, 1.7, 1.6],
        "corpo": 8.6,
        "pontos": [
            f"“Por que não dar cupom aos {br(em_risco)} em risco?” Se todos resgatassem, custaria {rs(cupom_todos)}, acima do teto de "
            f"R$ 40.000; e o cupom só supera o desafio com resgate abaixo de {br(empate['30 dias'])}% (efeito de 30 dias) ou "
            f"{br(empate['52 dias'])}% (52 dias).",
            f"Se a premissa mais frágil falhar: sem efeito só no WhatsApp, o saldo vai a {rs(sem_zap)}; sem efeito nenhum, a "
            f"{rs(total.resultado_zero)}, e a recomendação passa a ser medir antes de gastar mais.",
        ],
        "fonte": "Modelo no teste de 01/08/2026; ganhos da campanha de 10/08/2026, com intervalos largos.",
        "notas": ["Os riscos escolhidos são os que mudariam a recomendação se ocorressem.",
                  f"{alarme} saídas no Não acordar disparam por acaso em menos de 2% das vezes, com a taxa do teste "
                  f"({br(datas['2026-08-01']['nao_acordar'], 2)}%). No desafio, uma rodada só detecta dano de cerca de "
                  f"{br(meia_largura, 1)} p.p.",
                  "A AUC não se mede só no controle: ele sai de quem já recebeu alerta ou desligou. Entram na conta quem ficou abaixo "
                  "do limiar e o controle do em risco, com peso pelo tamanho do grupo que representa.",
                  "Os ganhos de agosto são recortes feitos depois do sorteio: hipóteses a testar, não efeito comprovado."],
    }


def _linhas_tabela(texto, cabecalho):
    """Linhas de uma tabela Markdown que começa em `cabecalho`, sem marcação."""
    linhas = texto[texto.index(cabecalho):].splitlines()[2:]
    saida = []
    for linha in linhas:
        if not linha.startswith("|"):
            break
        celulas = [c.strip() for c in linha.strip().strip("|").split("|")]
        saida.append([re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", c).replace("**", "").replace("`", "") for c in celulas])
    return saida


def evidencias():
    """A evidência que decidiu cada linha do diário, lida das saídas que a sustentam."""
    j = ler_json(MODELO)
    com, sem = j["logistica_renovacao"], j["logistica_base"]
    validacao = com["validacao"]
    teste = cruzamento()[1]["2026-08-01"]
    g = csv(RETORNO, "ganhos_agosto.csv").set_index(["acao", "cenario"])
    teto = csv(RETORNO, "teto.csv").iloc[1]

    def ganho(acao, cenario="30 dias"):
        x = g.loc[(acao, cenario)]
        return f"+{br(x.ganho_pp, 1)} p.p. (IC 95%: {br(x.ic95_inf, 1)} a {br(x.ic95_sup, 1)})"

    return {
        "Modelo": f"teste de 01/08: AUC de {br(com['teste']['auc'], 3)} e precisão de {br(com['teste']['precisao'] * 100, 1)}% "
                  f"com a renovação, contra {br(sem['teste']['auc'], 3)} e {br(sem['teste']['precisao'] * 100, 1)}% sem ela",
        "Limiar": f"validação de 01/05: alerta {br(validacao['alertas'] / validacao['n'] * 100)}% dos pagantes e acha "
                  f"{br(validacao['recall'] * 100)}% das saídas",
        "Grupos de risco": f"teste de 01/08: {br(teste['alertados'], 1)}% dos alertados saíram em 60 dias, contra "
                           f"{br(teste['sem'], 1)}% de quem renova sem alerta",
        "Prevenção": f"agosto, em quem estava em risco: desafio {ganho('desafio')} de permanência em 30 dias; cupom "
                     f"{ganho('cupom')}, a um custo maior",
        "Recuperação": f"agosto, em quem tinha desligado: religação {ganho('whatsapp')}",
        "Retorno": "a campanha de agosto foi medida até 52 dias; valor além de alguns meses seria extrapolação",
        "Teto": f"pior caso de {rs(teto.valor)} no mês, {br(teto.uso_pct)}% do orçamento de R$ 40.000",
    }


def anexo_decisoes():
    linhas = _linhas_tabela(DECISOES.read_text(encoding="utf-8"), "| Assunto | Decisão | Alternativa descartada |")
    provas = evidencias()
    assert [l[0] for l in linhas] == list(provas), "o diário mudou: atualize as evidências"
    nomes = ["13/12", "Nomes dos segmentos: os quatro atuais, sem subdividir os Distantes (mudou depois da devolutiva da semana 5)",
             "devolutiva do Artefato 1: descrever pessoas pelo uso, antes do churn",
             "rótulos de trabalho e subdivisão dos Distantes", "—", "Kiril, Claudinne, John e Leonardo"]
    return {
        "anexo": True,
        "titulo": "Anexo A · Diário de decisões",
        "tabela": [["Data", "Decisão", "Evidência que decidiu", "Alternativa descartada", "Quem defendeu", "Quem decidiu"], nomes]
                  + [["16/12", f"{l[0]}: {l[1]}", provas[l[0]], l[2], l[3], l[4]] for l in linhas],
        "larguras": [0.45, 2.4, 2.1, 2.1, 0.8, 1.15],
        "corpo": 7.6,
        "fonte": "Registro de decisões do grupo (decisoes.md), issues 15 e 50; evidências das saídas do modelo e da campanha.",
    }


def anexo_ia():
    return {
        "anexo": True,
        "titulo": "Anexo · Uso de IA no trabalho e no produto",
        "tabela": [
            ["Onde", "Ferramenta", "O que fez", "Como foi controlado"],
            ["Análise, código e textos", "agentes de programação (Claude Code e Codex)",
             "ajudaram a escrever scripts, testes e rascunhos de texto a partir das issues; rodaram a reprodução e revisões locais de PR",
             "os números saem de scripts versionados; as mudanças passam por pull request; "
             "decisão só com registro do grupo em decisoes.md"],
            ["App: rascunho da mensagem", "modelo de linguagem por API (gpt-4o-mini ou Gemini) ou modelo local",
             "escreve a ação (desafio, pausa, atendimento ou push) a partir de segmento, score, grupo de risco, atividade "
             "e tempo de assinatura",
             "não envia nada; não gera o convite por WhatsApp; o texto não pode citar score, risco nem cupom de desconto; "
             "a qualidade do texto ainda não foi avaliada"],
        ],
        "larguras": [1.3, 1.6, 2.8, 3.3],
        "corpo": 9,
        "fonte": "Histórico do repositório; app/inferencia.py; docs/entregas/anexo_b_ia_s10.md.",
    }


def anexo_lgpd():
    linhas = _linhas_tabela(PLANO.read_text(encoding="utf-8"), "| Checagem | Critério verificável |")
    return {
        "anexo": True,
        "titulo": "Anexo · LGPD: seis checagens e duas lacunas",
        "tabela": [["Checagem", "Critério verificável", "Quem confere", "Situação"]]
                  + [[l[0], l[1], l[3], l[4]] for l in linhas],
        "larguras": [1.5, 5, 1.2, 1.2],
        "corpo": 8,
        "fonte": "Plano de intervenção. Não é parecer jurídico.",
    }


def anexo_frentes():
    return {
        "anexo": True,
        "titulo": "Anexo · Quem responde por cada frente",
        "tabela": [
            ["Frente", "Dono", "Revisor"],
            ["Qualidade, exploração, clusterização e README", "Leonardo", "Kiril"],
            ["Personas, deck e plano de intervenção", "Kiril", "Leonardo"],
            ["Checagens de qualidade, campanha de agosto, executivo e retorno por grupo", "Claudinne", "John"],
            ["Preparação, diagnóstico, valor, modelo e app", "John", "Claudinne"],
        ],
        "larguras": [3, 1, 1],
        "fonte": "Frentes do AGENTS.md, completadas com os donos das issues.",
    }


# ---------------------------------------------------------------- saídas

def markdown(slides):
    linhas = ["# Vitaliza: de quem assina ao que fazer", "", RODAPE, ""]
    for i, s in enumerate(slides, 1):
        linhas += [f"## {s['titulo']}" if s.get("anexo") else f"## {i} · {s['titulo']}", ""]
        if s.get("tiles"):
            linhas += [f"- **{v}**: {r}" for v, r in s["tiles"]] + [""]
        for nome, _ in s.get("graficos", []):
            linhas += [f"![{nome}](graficos/{nome}.svg)", ""]
        if s.get("tabela"):
            cabecalho, *corpo = s["tabela"]
            linhas += ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
            linhas += ["| " + " | ".join(c) + " |" for c in corpo] + [""]
        if s.get("pontos"):
            linhas += [f"- {p}" for p in s["pontos"]] + [""]
        linhas += [f"*Fonte: {s['fonte']}*", ""]
        if s.get("notas"):
            linhas += ["Notas de quem apresenta:", ""] + [f"- {n}" for n in s["notas"]] + [""]
    return "\n".join(linhas)


def svg(desenho):
    texto = renderSVG.drawToString(desenho)
    texto = texto[texto.index("<svg"):]
    return texto.replace("VeraBold", "DejaVu Sans, Verdana, sans-serif; font-weight: bold").replace(
        "font-family: Vera;", "font-family: DejaVu Sans, Verdana, sans-serif;")


CSS = """body{margin:0;background:#eef2ef;color:#1d2b22;font-family:'DejaVu Sans',Verdana,sans-serif}
section{box-sizing:border-box;max-width:1040px;min-height:585px;margin:24px auto;padding:36px 44px 22px;background:#fff;
border-top:8px solid #2f6b45;display:flex;flex-direction:column;gap:12px;page-break-after:always}
h2{margin:0;font-size:23px;line-height:1.3}
.tiles{display:flex;gap:12px}.tiles div{flex:1;background:#e1eee3;padding:10px 12px;border-radius:6px}
.tiles b{display:block;font-size:22px}.tiles span{font-size:12px}
.graficos{display:flex;flex-wrap:wrap;gap:16px;justify-content:center}.graficos svg{max-width:100%;height:auto}
table{border-collapse:collapse;width:100%;font-size:12.5px}td,th{border:1px solid #b6c9bc;padding:5px 7px;text-align:left;vertical-align:top}
th{background:#e1eee3}ul{margin:0;padding-left:18px;font-size:13.5px;line-height:1.5}
footer{margin-top:auto;font-size:10.5px;color:#5b6b61;display:flex;justify-content:space-between;gap:16px}
details{font-size:12px;color:#44544a}@media(max-width:700px){table{display:block;overflow-x:auto}.tiles{flex-wrap:wrap}.tiles div{flex:1 1 40%}}@media print{body{background:#fff}details{display:none}}"""


def html(slides):
    partes = ["<!doctype html><html lang='pt-br'><head><meta charset='utf-8'>",
              "<meta name='viewport' content='width=device-width,initial-scale=1'>",
              f"<title>Vitaliza: deck do Grupo 01</title><style>{CSS}</style></head><body>"]
    for i, s in enumerate(slides, 1):
        partes.append(f"<section><h2>{escape(s['titulo'])}</h2>")
        if s.get("tiles"):
            partes.append("<div class='tiles'>" + "".join(f"<div><b>{escape(v)}</b><span>{escape(r)}</span></div>"
                                                         for v, r in s["tiles"]) + "</div>")
        if s.get("graficos"):
            partes.append("<div class='graficos'>" + "".join(svg(d) for _, d in s["graficos"]) + "</div>")
        if s.get("tabela"):
            cabecalho, *corpo = s["tabela"]
            partes.append("<table><tr>" + "".join(f"<th>{escape(c)}</th>" for c in cabecalho) + "</tr>"
                          + "".join("<tr>" + "".join(f"<td>{escape(c)}</td>" for c in l) + "</tr>" for l in corpo) + "</table>")
        if s.get("pontos"):
            partes.append("<ul>" + "".join(f"<li>{escape(p)}</li>" for p in s["pontos"]) + "</ul>")
        if s.get("notas"):
            partes.append("<details><summary>Notas de quem apresenta</summary><ul>"
                          + "".join(f"<li>{escape(n)}</li>" for n in s["notas"]) + "</ul></details>")
        partes.append(f"<footer><span>Fonte: {escape(s['fonte'])}</span><span>{RODAPE} · {i}</span></footer></section>")
    partes.append("</body></html>")
    return "\n".join(partes)


def estilo(tamanho, fonte="Vera", cor=TEXTO):
    return ParagraphStyle(f"{fonte}{tamanho}", fontName=fonte, fontSize=tamanho, leading=tamanho * 1.3, textColor=cor)


def pdf(slides, caminho):
    c = Canvas(str(caminho), pagesize=(LARGURA, ALTURA), invariant=1)
    c.setTitle("Vitaliza: deck do Grupo 01")
    c.setAuthor("Grupo 01")
    util = LARGURA - 2 * MARGEM
    for i, s in enumerate(slides, 1):
        c.setFillColor(VERDE)
        c.rect(0, ALTURA - 8, LARGURA, 8, stroke=0, fill=1)
        y = ALTURA - 26

        def por(elemento, x=MARGEM, largura=util, folga=8):
            nonlocal y
            _, h = elemento.wrapOn(c, largura, ALTURA)
            elemento.drawOn(c, x, y - h)
            y -= h + folga

        por(Paragraph(escape(s["titulo"]), estilo(19, "VeraBold")), folga=12)
        if s.get("tiles"):
            n = len(s["tiles"])
            t = Table([[Paragraph(escape(v), estilo(17, "VeraBold")) for v, _ in s["tiles"]],
                       [Paragraph(escape(r), estilo(8.5)) for _, r in s["tiles"]]], colWidths=[util / n] * n)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), VERDE_CLARO), ("LINEAFTER", (0, 0), (-2, -1), 8, colors.white)]))
            por(t)
        if s.get("graficos"):
            larguras = sum(d.width for _, d in s["graficos"]) + 20 * (len(s["graficos"]) - 1)
            altura = max(d.height for _, d in s["graficos"])
            x = (LARGURA - larguras) / 2
            for _, d in s["graficos"]:
                d.drawOn(c, x, y - d.height)
                x += d.width + 20
            y -= altura + 8
        if s.get("tabela"):
            n = len(s["tabela"][0])
            partes = s.get("larguras") or [1] * n
            corpo = s.get("corpo", 8.8)
            t = Table([[Paragraph(escape(v), estilo(corpo, "VeraBold" if r == 0 else "Vera")) for v in l]
                       for r, l in enumerate(s["tabela"])], colWidths=[util * v / sum(partes) for v in partes])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), VERDE_CLARO), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b6c9bc")),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
            por(t)
        for p in s.get("pontos", []):
            por(Paragraph("• " + escape(p), estilo(s.get("texto", 10.2))), folga=2)
        assert y > 34, f"slide {i} não cabe na página (sobra {y:.0f})"
        c.setFillColor(colors.HexColor("#5b6b61"))
        c.setFont("Vera", 7.5)
        c.drawString(MARGEM, 16, "Fonte: " + s["fonte"])
        c.drawRightString(LARGURA - MARGEM, 16, f"{RODAPE} · {i}")
        c.showPage()
    c.save()


def main():
    slides = [slide_diagnostico(), slide_quem_cancela(), slide_caminhos(), slide_recomendacao(), slide_plano(),
              slide_riscos(), anexo_decisoes(), anexo_lgpd(), anexo_ia(), anexo_frentes()]
    (SAIDA / "graficos").mkdir(parents=True, exist_ok=True)
    for s in slides:
        for nome, desenho in s.get("graficos", []):
            (SAIDA / "graficos" / f"{nome}.svg").write_text(svg(desenho), encoding="utf-8")
    (SAIDA / "Deck_Vitaliza.md").write_text(markdown(slides), encoding="utf-8")
    (SAIDA / "Deck_Vitaliza.html").write_text(html(slides), encoding="utf-8")
    pdf(slides, SAIDA / "Deck_Vitaliza.pdf")
    print("deck em", SAIDA.relative_to(ROOT), "-", len(slides), "páginas")


if __name__ == "__main__":
    main()
