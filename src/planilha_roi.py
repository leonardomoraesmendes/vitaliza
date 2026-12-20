"""Planilha do ROI da retenção, com fórmulas abertas (issue 66).

Uso: python src/planilha_roi.py (depois de python src/reproduzir_entrega_s10.py).
Saída: saidas/deck/ROI_Vitaliza.xlsx. As entradas saem das funções de retorno_grupos_s5.py, com todas
as casas; os resultados são fórmulas, para que trocar uma premissa mude a conta. Só agregados.
"""
import json
import re
import warnings
import zipfile
from datetime import datetime
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

import retorno_grupos_s5 as risco

ROOT = Path(__file__).resolve().parents[1]
JOHN = ROOT / "dados/saidas/s5_john"
CHURN_VALOR = ROOT / "dados/saidas/s5_churn_valor"
SAIDA = ROOT / "saidas/deck/ROI_Vitaliza.xlsx"
LTV_EM_RISCO = ROOT / "dados/saidas/s10/ltv_em_risco.json"  # lido pelo deck e pelo executivo
DATA_FIXA = datetime(2026, 9, 30)  # data do corte; mantém o arquivo igual a cada geração

REAIS = '"R$" #,##0.00;-"R$" #,##0.00'
INTEIRO = "#,##0"
PCT = "0.00%"
DECIMAL = "0.00"
PP = '0.00" p.p."'
MESES = '0.0" meses"'

ENUNCIADO = "Enunciado, seção 03"
ARQUIVOS = "Dado do grupo: arquivos até 30/09"
MODELO = "Dado do grupo: modelo"
CAMPANHA = "Dado do grupo: campanha de 10/08"
PREMISSA = "Premissa do grupo"
PLANOS = ["anual", "mensal"]
GRUPOS_COM_CONTATO = [risco.GRUPOS[0], risco.GRUPOS[1], risco.GRUPOS[3]]

NEGRITO = Font(bold=True)
TITULO = Font(bold=True, size=14)
ENTRADA = Font(color="1F4E99")
FUNDO_ENTRADA = PatternFill("solid", fgColor="FFF2CC")
FUNDO_CABECALHO = PatternFill("solid", fgColor="DDEBF7")


def estavel(numero):
    """Corta o ruído de ponto flutuante, que muda de um sistema para outro."""
    return round(float(numero), 10)


def br(numero):
    return f"{numero:.2f}".replace(".", ",").replace("-", "−")


def ltv_em_risco(grupos, churn_plano):
    """O mesmo cálculo da aba "LTV em risco": por grupo, soma de contribuição × chance de saída ÷ churn do plano."""
    por_grupo = {g["nome"]: sum(g[f"soma_risco_{plano}"] / churn_plano[plano] for plano in PLANOS) for g in grupos}
    return {"por_grupo": por_grupo, "com_contato": sum(por_grupo[g] for g in GRUPOS_COM_CONTATO)}


def em_mil(valor):
    """Forma única de escrever o LTV em risco no deck, no executivo e no plano."""
    return f"R$ {round(valor / 1000):d} mil"


def controle_agosto(eventos, periodos, uso, pontuar, limiar):
    """Parcela que saiu no controle da campanha, no mesmo recorte do ganho do desafio e do cupom."""
    camp = pd.read_csv(risco.BRUTOS / "campanha_ago26.csv", usecols=["user_id", "grupo"], encoding="utf-8")
    f = risco.classificar(risco.retrato(risco.GRUPOS_MODELO_CAMPANHA, eventos, periodos, uso), pontuar, limiar)
    f = f.loc[f.grupo == risco.GRUPOS[3]].merge(camp.rename(columns={"grupo": "grupo_campanha"}), on="user_id")
    controle = f[f.grupo_campanha == "controle"]
    limites = {"30": risco.ENVIO.normalize() + pd.Timedelta(days=30), "52": risco.CORTE}
    return {d: float((controle.fim_ts.notna() & (controle.fim_ts < lim)).mean()) for d, lim in limites.items()}


def somas_por_plano(valor, previsto, plano, no_grupo):
    """Somas de um grupo, por plano. A soma de contribuição × chance de saída é feita pessoa a pessoa."""
    somas = {}
    for nome in PLANOS:
        q = no_grupo & (plano == nome)
        somas[f"soma_{nome}"] = estavel(valor[q].sum())
        somas[f"soma_risco_{nome}"] = estavel((valor[q] * previsto[q]).sum())
    return somas


def entradas():
    """Valores agregados que alimentam a planilha."""
    _, eventos, periodos, uso = risco.carregar_base()
    f, limiar, pontuar = risco.grupos_de_risco(eventos, periodos, uso)
    valor = f[["user_id"]].merge(
        pd.read_csv(risco.VALOR, usecols=["user_id", "contribuicao_equivalente_mes"], encoding="utf-8"),
        on="user_id", how="left", validate="one_to_one").contribuicao_equivalente_mes
    valor.index = f.index
    assert valor.notna().all()
    previsto = pd.Series(pontuar(f), index=f.index)
    ganhos, sem_contato = risco.ganhos_agosto(eventos, periodos, uso, pontuar, limiar)
    grupos = [dict(nome=g, pessoas=int((f.grupo == g).sum()), contrib=estavel(valor[f.grupo == g].mean()),
                   risco=estavel(previsto[f.grupo == g].mean()), **somas_por_plano(valor, previsto, f.plano, f.grupo == g))
              for g in risco.GRUPOS]
    anual_breve = (f.grupo == risco.GRUPOS[0]) & (f.plano == "anual")
    carteira = pd.read_csv(CHURN_VALOR / "valor_renovacao_por_segmento.csv", encoding="utf-8").contribuicao_equivalente_mes.sum()
    pagantes = pd.read_csv(JOHN / "base_corte_resumo.csv", encoding="utf-8").assinantes.sum()
    churn = pd.read_csv(JOHN / "churn_por_ano.csv", encoding="utf-8").set_index("ano").media_mensal_simples_pct.loc[2026]
    por_plano = pd.read_csv(JOHN / "churn_plano_ano.csv", encoding="utf-8")
    por_plano = por_plano[por_plano.ano == 2026].set_index("plano").churn_pct
    assert int(pagantes) == risco.PAGANTES
    return dict(
        grupos=grupos, ganhos=ganhos, sem_contato=sem_contato,
        efeito={a: {c: estavel(v) for c, v in e.items()} for a, e in risco.efeitos(ganhos).items()},
        saidas_controle={d: estavel(v) for d, v in controle_agosto(eventos, periodos, uso, pontuar, limiar).items()},
        anuais_breve=int(anual_breve.sum()), contrib_anual_breve=estavel(valor[anual_breve].mean()),
        contrib_carteira=estavel(carteira / pagantes), churn_2026=estavel(churn / 100),
        churn_plano={plano: estavel(por_plano.loc[plano] / 100) for plano in PLANOS},
    )


def cabecalho(aba, linha, textos):
    for coluna, texto in enumerate(textos, 1):
        c = aba.cell(linha, coluna, texto)
        c.font, c.fill = NEGRITO, FUNDO_CABECALHO
        c.alignment = Alignment(wrap_text=True, vertical="top")


def titulo(aba, texto, nota):
    aba["A1"] = texto
    aba["A1"].font = TITULO
    aba["A2"] = nota


def larguras(aba, valores):
    for indice, largura in enumerate(valores, 1):
        aba.column_dimensions[get_column_letter(indice)].width = largura


def linha_de(aba, linha, valores, formatos=()):
    for coluna, valor in enumerate(valores, 1):
        aba.cell(linha, coluna, valor)
    for coluna, formato in formatos:
        aba.cell(linha, coluna).number_format = formato


def premissas(aba, d):
    """Aba de entradas. Devolve o endereço de cada premissa pelo nome curto."""
    titulo(aba, "Premissas", "Células amarelas são entradas: troque o valor e as outras abas recalculam.")
    cabecalho(aba, 4, ["Premissa", "Valor", "Unidade", "Origem", "Nota"])
    ref, n = {}, 4

    def secao(texto):
        nonlocal n
        n += 2
        aba.cell(n, 1, texto).font = NEGRITO

    def campo(chave, rotulo, valor, formato, unidade, origem, nota=""):
        nonlocal n
        n += 1
        linha_de(aba, n, [rotulo, valor, unidade, origem, nota], [(2, formato)])
        if not (isinstance(valor, str) and valor.startswith("=")):
            aba.cell(n, 2).font, aba.cell(n, 2).fill = ENTRADA, FUNDO_ENTRADA
        ref[chave] = f"Premissas!$B${n}"

    p = risco.PREMISSAS
    secao("Custo por contato")
    campo("preparacao", "Preparação por ação", p["preparacao_por_acao"], REAIS, "por ação", PREMISSA, "Sem fonte externa.")
    campo("email", "E-mail", p["email_por_tratado"], REAIS, "por envio", ENUNCIADO)
    campo("ia", "IA generativa", p["ia_por_tratado"], REAIS, "por tratado", PREMISSA, "Cotação do provedor pendente.")
    campo("whatsapp", "WhatsApp", p["whatsapp_por_tratado"], REAIS, "por mensagem", ENUNCIADO)
    campo("atendimento", "Atendimento do time de CS", p["atendimento_por_tratado"], REAIS, "por atendimento", ENUNCIADO)
    campo("infra", "Infraestrutura extra por tratado", 0.0, REAIS, "por tratado", PREMISSA,
          "Os R$ 4,20 de custo de servir já incluem infraestrutura (enunciado) e já saem da contribuição.")

    secao("Ofertas")
    campo("preco", "Preço do plano mensal", 39.90, REAIS, "por mês", ENUNCIADO)
    campo("desconto", "Desconto do cupom", 0.30, PCT, "do preço", ENUNCIADO)
    campo("meses_cupom", "Duração do desconto", 3, INTEIRO, "meses", ENUNCIADO)
    campo("custo_resgate", "Custo por resgate do cupom", f"={ref['preco']}*{ref['desconto']}*{ref['meses_cupom']}",
          REAIS, "por resgate", "Calculado", "Preço × desconto × meses.")
    campo("resgate_baixo", "Resgate do cupom, hipótese baixa", 0.10, PCT, "da amostra", PREMISSA)
    campo("resgate_alto", "Resgate do cupom, pior caso", 1.00, PCT, "da amostra", PREMISSA)
    campo("mes_gratis", "Mês grátis", p["mes_gratis"], REAIS, "por resgate", ENUNCIADO)

    secao("Desenho da rodada")
    campo("meses_fica", "Meses de valor de quem fica", p["meses_valor_quem_fica"], INTEIRO, "meses", PREMISSA)
    campo("meses_religa", "Meses de valor de quem religa o anual", p["meses_valor_quem_religa_anual"], INTEIRO, "meses", PREMISSA)
    campo("controle", "Controle do desafio", p["controle_desafio"], PCT, "do grupo", PREMISSA)
    campo("amostra", "Amostra do cupom", p["amostra_cupom"], INTEIRO, "pessoas", PREMISSA)
    campo("atendidos", "Atendimentos da rodada", p["tratados_atendimento"], INTEIRO, "pessoas", PREMISSA,
          f"Sorteados entre os {d['anuais_breve']} anuais que vencem em breve.")
    campo("controle_atendimento", "Controle do atendimento", p["tratados_atendimento"], INTEIRO, "pessoas", PREMISSA)
    campo("fracao_whatsapp", "Fração tratada no WhatsApp", p["fracao_tratada_whatsapp"], PCT, "do grupo", PREMISSA)

    secao("Limites do CRM por mês")
    campo("teto", "Orçamento de CRM", p["teto_crm_mes"], REAIS, "por mês", ENUNCIADO, "Inclui descontos e IA.")
    campo("teto_whatsapp", "Teto de WhatsApp", p["teto_whatsapp_mes"], INTEIRO, "mensagens", ENUNCIADO)
    campo("teto_atendimento", "Teto de atendimentos", p["teto_atendimento_mes"], INTEIRO, "atendimentos", ENUNCIADO)

    secao("Carteira de 30/09/2026")
    for i, g in enumerate(d["grupos"]):
        campo(f"pessoas{i}", f"Pessoas: {g['nome']}", g["pessoas"], INTEIRO, "pessoas", ARQUIVOS)
        campo(f"contrib{i}", f"Contribuição mensal média: {g['nome']}", g["contrib"], REAIS, "por pessoa/mês", ARQUIVOS,
              "Última cobrança, líquida das taxas, menos o custo de servir.")
        campo(f"risco{i}", f"Saída prevista em 60 dias: {g['nome']}", g["risco"], PCT, "média", MODELO)
    campo("contrib_anual_breve", "Contribuição média dos anuais que vencem em breve", d["contrib_anual_breve"], REAIS,
          "por pessoa/mês", ARQUIVOS)
    campo("contrib_carteira", "Contribuição mensal média da carteira", d["contrib_carteira"], REAIS, "por pessoa/mês", ARQUIVOS)
    campo("churn", "Churn mensal médio de 2026", d["churn_2026"], PCT, "por mês", ARQUIVOS, "Janeiro a setembro.")
    campo("cac", "Custo de aquisição (CAC)", 118, REAIS, "por cliente", ENUNCIADO)

    secao("LTV em risco: churn por plano e somas por grupo")
    for plano in PLANOS:
        campo(f"churn_{plano}", f"Churn mensal de 2026 no {plano}", d["churn_plano"][plano], PCT, "por mês", ARQUIVOS,
              "Saídas ÷ assinantes expostos, janeiro a setembro.")
    for i, g in enumerate(d["grupos"]):
        for plano in PLANOS:
            campo(f"soma_{plano}{i}", f"Soma das contribuições, {plano}: {g['nome']}", g[f"soma_{plano}"], REAIS,
                  "por mês", ARQUIVOS)
            campo(f"soma_risco_{plano}{i}", f"Soma de contribuição × chance de saída, {plano}: {g['nome']}",
                  g[f"soma_risco_{plano}"], REAIS, "por mês", MODELO, "Calculada pessoa a pessoa.")

    secao("Campanha de 10/08: o que aconteceu no controle")
    campo("saidas30", "Saíram no controle do grupo em risco, 30 dias", d["saidas_controle"]["30"], PCT, "do controle", CAMPANHA)
    campo("saidas52", "Saíram no controle do grupo em risco, 52 dias", d["saidas_controle"]["52"], PCT, "do controle", CAMPANHA)
    campo("religaram", "Anuais que religaram sem contato", int(d["sem_contato"]["religaram"]), INTEIRO, "pessoas", CAMPANHA)
    campo("no_controle", "Anuais no controle", int(d["sem_contato"]["anuais_no_controle"]), INTEIRO, "pessoas", CAMPANHA)
    campo("religacao", "Religação sem contato", f"={ref['religaram']}/{ref['no_controle']}", PCT, "dos anuais", "Calculado")

    secao("Campanha de 10/08: ganho sobre o controle, em pontos percentuais")
    intervalos = {(l.acao, l.cenario): f"IC 95% de {br(l.ic95_inf)} a {br(l.ic95_sup)}." for l in d["ganhos"].itertuples()}
    for acao in ["desafio", "cupom", "whatsapp", "atendimento"]:
        for dias in ["30", "52"]:
            chave = (acao, f"{dias} dias")
            nota = intervalos.get(chave, "Não testado: entra só como custo.")
            rotulo = f"Ganho do {acao}, {dias} dias"
            if acao == "whatsapp":
                nota = "Religação até 30/09, medida em e-mail e push; o canal WhatsApp não foi testado. " + nota
            campo(f"ganho_{acao}_{dias}", rotulo, float(d["efeito"][acao][f"{dias} dias"]), PP, "p.p.",
                  CAMPANHA if chave in intervalos else PREMISSA, nota)
    larguras(aba, [58, 14, 18, 34, 92])
    aba.freeze_panes = "A5"
    return ref


COLUNAS = [  # chave, cabeçalho, largura, formato
    ("acao", "Ação", 24, None), ("grupo", "Grupo", 42, None), ("canal", "Canal", 19, None),
    ("tratados", "Tratados", 10, INTEIRO), ("controle", "Controle", 10, INTEIRO), ("custo", "Custo", 15, REAIS),
    ("valor", "Valor por quem fica", 14, REAIS), ("cpqf", "Custo por quem fica", 13, REAIS),
    ("empata", "Ganho mínimo para empatar", 14, PP),
    ("g30", "Ganho 30 dias", 12, PP), ("g52", "Ganho 52 dias", 12, PP),
    ("p30", "A mais que ficam ou religam, 30 dias", 17, DECIMAL), ("p52", "A mais que ficam ou religam, 52 dias", 17, DECIMAL),
    ("r0", "Resultado sem efeito", 15, REAIS), ("r30", "Resultado 30 dias", 15, REAIS), ("r52", "Resultado 52 dias", 15, REAIS),
    ("m30", "Contribuição retida por mês, 30 dias", 18, REAIS), ("m52", "Contribuição retida por mês, 52 dias", 18, REAIS),
    ("meses", "Meses de contribuição", 13, INTEIRO), ("pb30", "Payback 30 dias", 14, MESES), ("pb52", "Payback 52 dias", 14, MESES),
    ("rev30", "Parcela das saídas do controle evitada, 30 dias", 19, PCT),
    ("rev52", "Parcela das saídas do controle evitada, 52 dias", 19, PCT),
]
COL = {chave: get_column_letter(i) for i, (chave, *_) in enumerate(COLUNAS, 1)}


def escrever_acao(aba, n, valores):
    c = {chave: f"{letra}{n}" for chave, letra in COL.items()}
    base = dict(
        empata=f'=IFERROR(100*{c["custo"]}/({c["tratados"]}*({c["valor"]}-{c["cpqf"]})),"—")',
        p30=f"={c['tratados']}*{c['g30']}/100", p52=f"={c['tratados']}*{c['g52']}/100",
        r0=f"=-{c['custo']}",
        r30=f"={c['p30']}*({c['valor']}-{c['cpqf']})-{c['custo']}",
        r52=f"={c['p52']}*({c['valor']}-{c['cpqf']})-{c['custo']}",
    )
    base.update(valores(c))
    for chave, _, _, formato in COLUNAS:
        if chave in base:
            celula = aba[c[chave]]
            celula.value = base[chave]
            if formato:
                celula.number_format = formato


def calculo(aba, r):
    titulo(aba, "Cálculo por ação",
           "Uma rodada sobre a carteira de 30/09. Retorno em contribuição (líquida de taxas e do custo de servir), não em receita.")
    cabecalho(aba, 4, [texto for _, texto, _, _ in COLUNAS])
    contato = f"{r['ia']}+{r['infra']}"

    def com_retorno(c):
        return dict(
            m30=f"={c['p30']}*({c['valor']}-{c['cpqf']})/{c['meses']}",
            m52=f"={c['p52']}*({c['valor']}-{c['cpqf']})/{c['meses']}",
            pb30=f'=IF(AND({c["m30"]}>0,{c["custo"]}<={c["m30"]}*{c["meses"]}),{c["custo"]}/{c["m30"]},"não se paga")',
            pb52=f'=IF(AND({c["m52"]}>0,{c["custo"]}<={c["m52"]}*{c["meses"]}),{c["custo"]}/{c["m52"]},"não se paga")',
        )

    def reversao(c):
        return dict(rev30=f"={c['g30']}/100/{r['saidas30']}", rev52=f"={c['g52']}/100/{r['saidas52']}")

    def ganho(acao):
        return dict(g30=f"={r[f'ganho_{acao}_30']}", g52=f"={r[f'ganho_{acao}_52']}")

    escrever_acao(aba, 5, lambda c: dict(
        acao="desafio", grupo=risco.GRUPOS[3], canal="e-mail e push",
        tratados=f"={r['pessoas3']}-{c['controle']}-{r['amostra']}",
        controle=f"=ROUND({r['pessoas3']}*{r['controle']},0)",
        custo=f"={r['preparacao']}+{c['tratados']}*({r['email']}+{contato})",
        valor=f"={r['meses_fica']}*{r['contrib3']}", cpqf=0, meses=f"={r['meses_fica']}",
        **ganho("desafio"), **com_retorno(c), **reversao(c)))
    escrever_acao(aba, 6, lambda c: dict(
        acao="whatsapp", grupo=risco.GRUPOS[1], canal="WhatsApp",
        tratados=f"=ROUND({r['pessoas1']}*{r['fracao_whatsapp']},0)",
        controle=f"={r['pessoas1']}-{c['tratados']}",
        custo=f"={r['preparacao']}+{c['tratados']}*({r['whatsapp']}+{contato})",
        valor=f"={r['meses_religa']}*{r['contrib1']}", cpqf=0, meses=f"={r['meses_religa']}",
        **ganho("whatsapp"), **com_retorno(c)))
    escrever_acao(aba, 7, lambda c: dict(
        acao="atendimento", grupo=risco.GRUPOS[0] + " (anual)", canal="atendimento humano",
        tratados=f"={r['atendidos']}", controle=f"={r['controle_atendimento']}",
        custo=(f"={r['preparacao']}+{c['tratados']}*({r['atendimento']}+{contato}+"
               f"{r['religacao']}*{r['mes_gratis']})"),
        valor=f"={r['meses_religa']}*{r['contrib_anual_breve']}", cpqf=f"={r['mes_gratis']}", meses=f"={r['meses_religa']}",
        **ganho("atendimento"), **com_retorno(c)))

    linha_de(aba, 8, ["total sem o cupom"])
    for chave, _, _, formato in COLUNAS:
        if chave in ("tratados", "controle", "custo", "p30", "p52", "r0", "r30", "r52", "m30", "m52"):
            celula = aba[f"{COL[chave]}8"]
            celula.value = f"=SUM({COL[chave]}5:{COL[chave]}7)"
            celula.number_format = formato
    for celula in aba[8]:
        celula.font = NEGRITO

    aba["A10"] = "Cupom, só na amostra (a preparação está no desafio)"
    aba["A10"].font = NEGRITO
    for n, rotulo, resgate in [(11, "cupom, resgate baixo", "resgate_baixo"), (12, "cupom, pior caso", "resgate_alto")]:
        escrever_acao(aba, n, lambda c: dict(
            acao=rotulo, grupo=risco.GRUPOS[3], canal="e-mail e push", tratados=f"={r['amostra']}",
            custo=f"={c['tratados']}*({r['email']}+{contato}+{r[resgate]}*{r['custo_resgate']})",
            valor=f"={r['meses_fica']}*{r['contrib3']}", cpqf=0,
            **ganho("cupom"), **reversao(c)))
    larguras(aba, [largura for _, _, largura, _ in COLUNAS])
    aba.row_dimensions[4].height = 46
    aba.freeze_panes = "B5"


def cenarios(aba, r):
    titulo(aba, "Cenários",
           "Os três cenários mudam só o ganho sobre o controle. Sem o cupom, salvo onde indicado.")
    cabecalho(aba, 4, ["Indicador", "Pessimista: sem efeito", "Realista: efeito de 30 dias", "Otimista: efeito de 52 dias"])
    total = lambda chave: f"'Cálculo'!{COL[chave]}8"
    linhas = {
        5: ("Custo da rodada", [f"={total('custo')}"] * 3, REAIS),
        6: ("Contribuição das pessoas a mais, líquida do custo por quem fica", [f"={c}7+{c}5" for c in "BCD"], REAIS),
        7: ("Saldo da rodada", [f"={total(k)}" for k in ("r0", "r30", "r52")], REAIS),
        8: ("ROI (saldo ÷ custo)", [f"={c}7/{c}5" for c in "BCD"], PCT),
        9: ("Payback", ['="não se paga"', "=C19", "=D19"], MESES),
    }
    for n, (rotulo, formulas, formato) in linhas.items():
        linha_de(aba, n, [rotulo, *formulas], [(c, formato) for c in (2, 3, 4)])
    for celula in aba[7]:
        celula.font = NEGRITO

    aba["A11"] = "Conta do payback: cada ação rende só no seu horizonte"
    aba["A11"].font = NEGRITO
    curto = f"MIN({r['meses_fica']},{r['meses_religa']})"
    longo = f"MAX({r['meses_fica']},{r['meses_religa']})"
    for c, mensal in [("C", COL["m30"]), ("D", COL["m52"])]:
        aba[f"{c}12"] = f"=MAX(0,'Cálculo'!{mensal}5)"
        aba[f"{c}13"] = f"=MAX(0,'Cálculo'!{mensal}6)+MAX(0,'Cálculo'!{mensal}7)"
        aba[f"{c}14"] = f"={curto}"
        aba[f"{c}15"] = f"={longo}"
        aba[f"{c}16"] = f"={c}12+{c}13"
        aba[f"{c}17"] = f"={c}16*{c}14"
        aba[f"{c}18"] = f"=IF({r['meses_fica']}>{r['meses_religa']},{c}12,IF({r['meses_religa']}>{r['meses_fica']},{c}13,0))"
        aba[f"{c}19"] = (f'=IF(AND({c}16>0,{c}5<={c}17),{c}5/{c}16,IF(AND({c}18>0,{c}5<={c}17+{c}18*({c}15-{c}14)),'
                         f'{c}14+({c}5-{c}17)/{c}18,"não se paga"))')
    rotulos = {
        12: ("Contribuição por mês do desafio", REAIS),
        13: ("Contribuição por mês das religações", REAIS),
        14: ("Primeiro horizonte, em meses", INTEIRO),
        15: ("Último horizonte, em meses", INTEIRO),
        16: ("Contribuição por mês até o primeiro horizonte", REAIS),
        17: ("Acumulado no primeiro horizonte", REAIS),
        18: ("Contribuição por mês depois dele", REAIS),
        19: ("Payback, em meses", DECIMAL),
    }
    for n, (rotulo, formato) in rotulos.items():
        aba.cell(n, 1, rotulo)
        for c in (3, 4):
            aba.cell(n, c).number_format = formato

    aba["A21"] = "Com o cupom na amostra"
    aba["A21"].font = NEGRITO
    for n, rotulo, linha in [(22, "Saldo com cupom, resgate baixo", 11), (23, "Saldo com cupom, pior caso", 12)]:
        linha_de(aba, n, [rotulo, *[f"={c}7+'Cálculo'!{COL[k]}{linha}" for c, k in zip("BCD", ("r0", "r30", "r52"))]],
                 [(c, REAIS) for c in (2, 3, 4)])
    larguras(aba, [66, 24, 26, 26])


def contas_do_deck(aba, r):
    titulo(aba, "Outras contas dos slides 5 e 6", "Cada linha refaz um número citado no deck.")
    cabecalho(aba, 4, ["Conta", "Efeito de 30 dias (ou valor único)", "Efeito de 52 dias"])
    c, k = (lambda chave, linha: f"'Cálculo'!{COL[chave]}{linha}"), r
    linhas = [
        ("Atendimento: parcela do custo da rodada", f"={c('custo', 7)}/{c('custo', 8)}", None, PCT),
        ("Atendimento: ganho mínimo para se pagar", f"={c('empata', 7)}", None, PP),
        ("Desafio: ganho mínimo para se pagar", f"={c('empata', 5)}", None, PP),
        ("WhatsApp: ganho mínimo para se pagar", f"={c('empata', 6)}", None, PP),
        ("Saldo se só o WhatsApp não tiver efeito", f"={c('r30', 8)}-({c('r30', 6)}+{c('custo', 6)})",
         f"={c('r52', 8)}-({c('r52', 6)}+{c('custo', 6)})", REAIS),
        ("Desafio: contribuição nos meses de quem fica", f"={c('m30', 5)}*{k['meses_fica']}",
         f"={c('m52', 5)}*{k['meses_fica']}", REAIS),
        ("O cupom só supera o desafio com resgate abaixo de",
         f"=({c('g30', 11)}-{c('g30', 5)})/100*{c('valor', 11)}/{k['custo_resgate']}",
         f"=({c('g52', 11)}-{c('g52', 5)})/100*{c('valor', 11)}/{k['custo_resgate']}", PCT),
        ("Custo de IA na rodada, com a amostra do cupom",
         f"=({c('tratados', 5)}+{c('tratados', 6)}+{c('tratados', 7)}+{c('tratados', 11)})*{k['ia']}", None, REAIS),
    ]
    for n, (rotulo, f30, f52, formato) in enumerate(linhas, 5):
        linha_de(aba, n, [rotulo, f30, f52], [(2, formato), (3, formato)])
    larguras(aba, [58, 32, 22])


def orcamento(aba, r):
    titulo(aba, "Orçamento e tetos do mês", "O custo sem o cupom conta o mês grátis de todos os atendidos.")
    cabecalho(aba, 4, ["Item", "Valor", "Limite", "Uso do limite", "Situação"])
    sem_cupom = f"='Cálculo'!{COL['custo']}8+{r['atendidos']}*{r['mes_gratis']}*(1-{r['religacao']})"
    itens = [
        (5, "Custo do mês sem o cupom", sem_cupom, r["teto"], REAIS),
        (6, "Custo do mês com o cupom no pior caso", f"=B5+'Cálculo'!{COL['custo']}12", r["teto"], REAIS),
        (7, "Mensagens de WhatsApp", f"='Cálculo'!{COL['tratados']}6", r["teto_whatsapp"], INTEIRO),
        (8, "Atendimentos humanos", f"='Cálculo'!{COL['tratados']}7", r["teto_atendimento"], INTEIRO),
        (10, "Para comparar: cupom para todo o grupo em risco, no pior caso",
         f"={r['pessoas3']}*({r['email']}+{r['ia']}+{r['infra']}+{r['resgate_alto']}*{r['custo_resgate']})", r["teto"], REAIS),
    ]
    for n, rotulo, valor, limite, formato in itens:
        linha_de(aba, n, [rotulo, valor, f"={limite}", f"=B{n}/C{n}", f'=IF(B{n}<=C{n},"dentro do teto","acima do teto")'],
                 [(2, formato), (3, formato), (4, PCT)])
    linha_de(aba, 12, ["Fora da conta: a pausa de até 60 dias (menos de R$ 5 no slide 5) e o push semanal aos Demais (R$ 0)."])
    linha_de(aba, 13, ["Uma preparação própria para a pausa somaria o valor de uma preparação por ação."])
    larguras(aba, [66, 18, 18, 16, 18])


def ltv(aba, r, grupos):
    titulo(aba, "LTV em risco (estimativa)",
           "Não entra no ROI. LTV = contribuição mensal ÷ churn mensal de 2026, sem desconto no tempo. "
           "LTV em risco = LTV × chance de saída em 60 dias, somado pessoa a pessoa.")
    cabecalho(aba, 4, ["Carteira (churn médio, como no deck)", "Valor"])
    for n, rotulo, formula, formato in [
        (5, "LTV médio da carteira", f"={r['contrib_carteira']}/{r['churn']}", REAIS),
        (6, "CAC", f"={r['cac']}", REAIS),
        (7, "LTV ÷ CAC", "=B5/B6", DECIMAL),
    ]:
        linha_de(aba, n, [rotulo, formula], [(2, formato)])
    cabecalho(aba, 9, ["Grupo de risco", "Pessoas", "LTV por pessoa, churn do plano", "LTV do grupo, churn do plano",
                       "Saída prevista em 60 dias", "Saídas previstas em 60 dias", "LTV em risco em 60 dias, churn do plano",
                       "LTV em risco em 60 dias, churn médio"])

    def por_plano(soma, i):
        return "=" + "+".join(f"{r[f'{soma}_{plano}{i}']}/{r[f'churn_{plano}']}" for plano in PLANOS)

    for i, g in enumerate(grupos):
        n = 10 + i
        media = "+".join(r[f"soma_risco_{plano}{i}"] for plano in PLANOS)
        linha_de(aba, n, [g["nome"], f"={r[f'pessoas{i}']}", f"=D{n}/B{n}", por_plano("soma", i), f"={r[f'risco{i}']}",
                          f"=B{n}*E{n}", por_plano("soma_risco", i), f"=({media})/{r['churn']}"],
                 [(2, INTEIRO), (3, REAIS), (4, REAIS), (5, PCT), (6, INTEIRO), (7, REAIS), (8, REAIS)])
    fim = 9 + len(grupos)
    contato = [10 + risco.GRUPOS.index(g) for g in GRUPOS_COM_CONTATO]
    totais = [(fim + 1, "Total", lambda c: f"=SUM({c}10:{c}{fim})"),
              (fim + 2, "Subtotal: grupos com contato na rodada", lambda c: "=" + "+".join(f"{c}{n}" for n in contato))]
    for n, rotulo, soma in totais:
        linha_de(aba, n, [rotulo, soma("B"), None, soma("D"), None, soma("F"), soma("G"), soma("H")],
                 [(2, INTEIRO), (4, REAIS), (6, INTEIRO), (7, REAIS), (8, REAIS)])
        for celula in aba[n]:
            celula.font = NEGRITO
    linha_de(aba, fim + 4, ["O churn do plano é a leitura principal: o grupo em risco é todo mensal, que sai mais que a média."])
    linha_de(aba, fim + 5, ["Atenção: o risco é de 60 dias. Quem desligou a renovação e vence depois desse prazo aparece com risco "
                            "perto de zero, mas sai na renovação se não religar."])
    linha_de(aba, fim + 6, ["O LTV em risco é a perda esperada (LTV × chance de saída em 60 dias), não receita garantida. Nos anuais, "
                            "o churn de 3,3% ao mês equivale a cerca de 30 meses de permanência."])
    linha_de(aba, fim + 7, ["O churn médio é a média simples dos meses (6,62%); o churn por plano é saídas ÷ expostos, "
                            "que na base toda dá 6,61%."])
    larguras(aba, [44, 14, 20, 20, 16, 18, 24, 22])


def padronizar(caminho):
    """Deixa o arquivo igual a cada geração, em qualquer sistema.

    Fixa as datas que o openpyxl grava e o sistema de origem do zip, e guarda as partes sem compressão,
    porque a zlib do Windows comprime os mesmos bytes de outro jeito.
    """
    with zipfile.ZipFile(caminho) as z:
        partes = [(i.filename, z.read(i.filename)) for i in z.infolist()]
    marca = DATA_FIXA.strftime("%Y-%m-%dT%H:%M:%SZ").encode()
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_STORED) as z:
        for nome, dados in partes:
            if nome == "docProps/core.xml":
                dados = re.sub(rb"(<dcterms:(created|modified)[^>]*>)[^<]*", rb"\g<1>" + marca, dados)
            info = zipfile.ZipInfo(nome, DATA_FIXA.timetuple()[:6])
            info.create_system, info.external_attr = 3, 0o600 << 16
            z.writestr(info, dados)


def montar(d, destino=SAIDA):
    wb = Workbook()
    aba = wb.active
    aba.title = "Premissas"
    ref = premissas(aba, d)
    calculo(wb.create_sheet("Cálculo"), ref)
    cenarios(wb.create_sheet("Cenários"), ref)
    contas_do_deck(wb.create_sheet("Contas do deck"), ref)
    orcamento(wb.create_sheet("Orçamento"), ref)
    ltv(wb.create_sheet("LTV em risco"), ref, d["grupos"])
    for folha in wb.worksheets:
        folha.page_setup.orientation = "landscape"
        folha.page_setup.fitToWidth, folha.page_setup.fitToHeight = 1, 0
        folha.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.creator = "Vitaliza, Grupo 01"
    wb.properties.created = DATA_FIXA
    destino.parent.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        # O openpyxl reserva o nome de um arquivo temporário sem declarar encoding; o XML sai em UTF-8.
        # Sem isto, o modo estrito (-W error::EncodingWarning) interrompe a gravação pela metade.
        warnings.simplefilter("ignore", EncodingWarning)
        wb.save(destino)
    padronizar(destino)


def main():
    d = entradas()
    montar(d)
    LTV_EM_RISCO.parent.mkdir(parents=True, exist_ok=True)
    LTV_EM_RISCO.write_text(json.dumps(ltv_em_risco(d["grupos"], d["churn_plano"]), ensure_ascii=False, indent=2),
                            encoding="utf-8")
    print(f"Planilha gravada em {SAIDA.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    main()
