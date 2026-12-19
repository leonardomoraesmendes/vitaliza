"""Confere a planilha do ROI versionada contra as saídas do grupo, sem dados brutos.

O openpyxl não calcula fórmulas, então a classe Planilha calcula o subconjunto que o gerador usa.
"""
import csv
import math
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.formula.tokenizer import Token, Tokenizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import planilha_roi as p  # noqa: E402

RETORNO = ROOT / "saidas/s5/retorno_grupos"


def numeros(argumentos):
    for argumento in argumentos:
        valor = argumento()
        for item in valor if isinstance(valor, list) else [valor]:
            if isinstance(item, (int, float)):
                yield item


def se(condicao, sim, nao):
    return sim() if condicao() else nao()


def se_erro(valor, alternativa):
    try:
        return valor()
    except ZeroDivisionError:
        return alternativa()


FUNCOES = dict(
    SUM=lambda *a: sum(numeros(a)), MIN=lambda *a: min(numeros(a)), MAX=lambda *a: max(numeros(a)),
    ROUND=lambda valor, casas: math.floor(valor() * 10 ** casas() + 0.5) / 10 ** casas(),
    IF=se, AND=lambda *a: all(x() for x in a), IFERROR=se_erro,
)


class Planilha:
    def __init__(self, caminho=p.SAIDA, trocas=None):
        self.wb = load_workbook(caminho)
        for rotulo, novo in (trocas or {}).items():
            self.premissa(rotulo).value = novo
        self.calculadas = {}

    def premissa(self, rotulo):
        return next(linha[1] for linha in self.wb["Premissas"].iter_rows() if linha[0].value == rotulo)

    def formulas(self):
        return {(aba.title, c.coordinate): c.value for aba in self.wb for linha in aba.iter_rows() for c in linha
                if isinstance(c.value, str) and c.value.startswith("=")}

    def valor(self, aba, celula):
        conteudo = self.wb[aba][celula].value
        if not (isinstance(conteudo, str) and conteudo.startswith("=")):
            return conteudo
        if (aba, celula) not in self.calculadas:
            # Cada argumento de função vira um lambda, para IF e IFERROR só calcularem o que usam.
            codigo = ""
            for t in Tokenizer(conteudo).items:
                if t.type == Token.FUNC:
                    codigo += f"{t.value[:-1]}(lambda:(" if t.subtype == Token.OPEN else "))"
                elif t.type == Token.SEP:
                    codigo += "),lambda:("
                elif t.type == Token.OPERAND and t.subtype == Token.RANGE:
                    outra, _, alvo = t.value.rpartition("!")
                    codigo += f"ref({outra.strip(chr(39)) or aba!r},{alvo.replace('$', '')!r})"
                elif t.type == Token.OP_IN:
                    codigo += {"=": "==", "<>": "!="}.get(t.value, t.value)
                elif t.type != Token.WSPACE:
                    codigo += t.value
            self.calculadas[aba, celula] = eval(codigo, {**FUNCOES, "ref": self.ref})
        return self.calculadas[aba, celula]

    def ref(self, aba, alvo):
        if ":" in alvo:
            return [self.valor(aba, c.coordinate) for linha in self.wb[aba][alvo] for c in linha]
        return self.valor(aba, alvo)


def ler(nome):
    with open(RETORNO / nome, encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


class PlanilhaRoiTest(unittest.TestCase):
    def confere(self, obtido, esperado, nome):
        self.assertAlmostEqual(obtido, float(esperado), delta=0.005 + 1e-9, msg=nome)

    def test_resultados_batem_com_as_saidas_do_grupo(self):
        x = Planilha()
        for aba, celula in x.formulas():
            x.valor(aba, celula)  # nenhuma fórmula pode falhar
        coluna = {c.value: c.column_letter for c in x.wb["Cálculo"][4]}
        campos = {
            "tratados": "Tratados", "custo_fixo": "Custo", "resultado_zero": "Resultado sem efeito",
            "resultado_30 dias": "Resultado 30 dias", "resultado_52 dias": "Resultado 52 dias",
            "contribuicao_mensal_retida_30 dias": "Contribuição retida por mês, 30 dias",
            "payback_meses_30 dias": "Payback 30 dias", "payback_meses_52 dias": "Payback 52 dias",
        }
        linhas = {"desafio": 5, "whatsapp": 6, "atendimento": 7, "total sem o cupom": 8,
                  "cupom, resgate de 10%": 11, "cupom, resgate de 100%": 12}
        acoes = {linha["acao"]: linha for linha in ler("retorno_por_acao.csv")}
        for acao, n in linhas.items():
            for campo, titulo in campos.items():
                esperado = acoes[acao][campo]
                if not esperado or (n >= 8 and campo.startswith("payback")) or (n >= 11 and campo.startswith("contribuicao")):
                    continue
                self.confere(x.valor("Cálculo", f"{coluna[titulo]}{n}"), esperado, f"{acao}: {campo}")
        total = acoes["total sem o cupom"]
        self.confere(x.valor("Cenários", "C9"), total["payback_meses_30 dias"], "payback 30 dias")
        self.confere(x.valor("Cenários", "D9"), total["payback_meses_52 dias"], "payback 52 dias")
        for n, linha in zip([5, 6, 7, 8], ler("teto.csv")):
            self.confere(x.valor("Orçamento", f"B{n}"), linha["valor"], linha["item"])

    def test_entradas_batem_com_as_saidas_do_grupo(self):
        x = Planilha()
        for linha in ler("grupos.csv"):
            self.assertEqual(x.premissa(f"Pessoas: {linha['grupo']}").value, int(linha["pessoas"]))
            self.confere(x.premissa(f"Contribuição mensal média: {linha['grupo']}").value,
                         linha["contribuicao_mensal_media"], linha["grupo"])
        for linha in ler("ganhos_agosto.csv"):
            rotulo = f"Ganho do {linha['acao']}, {linha['cenario']}"
            self.confere(x.premissa(rotulo).value, linha["ganho_pp"], rotulo)
        self.assertEqual(x.premissa("Preparação por ação").value, p.risco.PREMISSAS["preparacao_por_acao"])
        self.assertEqual(x.premissa("IA generativa").value, p.risco.PREMISSAS["ia_por_tratado"])

    def test_ltv_em_risco_pondera_pela_chance_de_saida_e_usa_o_churn_do_plano(self):
        x = Planilha()
        aba = x.wb["LTV em risco"]
        linha = {aba[f"A{n}"].value: n for n in range(10, aba.max_row + 1)}
        v = lambda rotulo, coluna: x.valor("LTV em risco", f"{coluna}{linha[rotulo]}")
        entrada = lambda rotulo: x.premissa(rotulo).value
        churn = {plano: entrada(f"Churn mensal de 2026 no {plano}") for plano in p.PLANOS}
        for grupo in ler("grupos.csv"):
            nome = grupo["grupo"]
            somas = sum(entrada(f"Soma das contribuições, {plano}: {nome}") for plano in p.PLANOS)
            self.assertAlmostEqual(somas / int(grupo["pessoas"]), float(grupo["contribuicao_mensal_media"]), delta=0.006)
            esperado = sum(entrada(f"Soma de contribuição × chance de saída, {plano}: {nome}") / churn[plano]
                           for plano in p.PLANOS)
            self.assertAlmostEqual(v(nome, "G"), esperado, msg=nome)
            self.assertLessEqual(v(nome, "G"), v(nome, "D"), nome)  # o que está em risco não passa do LTV inteiro
        em_risco = p.risco.GRUPOS[3]
        self.assertEqual(entrada(f"Soma das contribuições, anual: {em_risco}"), 0)  # o alerta só marca mensais
        self.assertAlmostEqual(v(em_risco, "G") / v(em_risco, "H"), entrada("Churn mensal médio de 2026") / churn["mensal"])
        for coluna in "BDFGH":
            self.assertAlmostEqual(v("Total", coluna), sum(v(g, coluna) for g in p.risco.GRUPOS), msg=coluna)
            self.assertAlmostEqual(v("Subtotal: grupos com contato na rodada", coluna),
                                   sum(v(g, coluna) for g in p.GRUPOS_COM_CONTATO), msg=coluna)

    def test_ltv_em_risco_e_o_mesmo_no_deck_no_executivo_e_no_plano(self):
        x = Planilha()
        aba = x.wb["LTV em risco"]
        linha = {aba[f"A{n}"].value: n for n in range(10, aba.max_row + 1)}
        v = lambda rotulo: x.valor("LTV em risco", f"G{linha[rotulo]}")
        numeros = [p.em_mil(v("Subtotal: grupos com contato na rodada")), p.em_mil(v(p.risco.GRUPOS[3]))]
        for documento in ["docs/entregas/plano_intervencao.md", "saidas/deck/Deck_Vitaliza.md",
                          "saidas/executivo/Executivo_Vitaliza.md"]:
            texto = (ROOT / documento).read_text(encoding="utf-8")
            for numero in numeros:
                self.assertIn(numero, texto, documento)

    def test_ltv_em_risco_da_funcao_bate_com_a_planilha(self):
        x = Planilha()
        aba = x.wb["LTV em risco"]
        linha = {aba[f"A{n}"].value: n for n in range(10, aba.max_row + 1)}
        entrada = lambda rotulo: x.premissa(rotulo).value
        grupos = [{"nome": g, **{f"soma_risco_{plano}": entrada(f"Soma de contribuição × chance de saída, {plano}: {g}")
                                 for plano in p.PLANOS}} for g in p.risco.GRUPOS]
        calculado = p.ltv_em_risco(grupos, {plano: entrada(f"Churn mensal de 2026 no {plano}") for plano in p.PLANOS})
        self.assertAlmostEqual(calculado["com_contato"],
                               x.valor("LTV em risco", f"G{linha['Subtotal: grupos com contato na rodada']}"))

    def test_trocar_uma_premissa_muda_o_resultado(self):
        antes, depois = Planilha(), Planilha(trocas={"Preparação por ação": 500})
        for aba, celula, diferenca in [("Cenários", "B5", 300), ("Cenários", "C7", -300), ("Orçamento", "B5", 300)]:
            self.assertAlmostEqual(depois.valor(aba, celula) - antes.valor(aba, celula), diferenca)
        self.assertGreater(depois.valor("Cenários", "C9"), antes.valor("Cenários", "C9"))

    def test_arquivo_versionado_tem_as_formulas_do_gerador(self):
        somas = {f"{soma}_{plano}": 1.0 for soma in ["soma", "soma_risco"] for plano in p.PLANOS}
        dados = dict(  # valores quaisquer: só as fórmulas e os rótulos são comparados
            grupos=[dict(nome=g, pessoas=1, contrib=1.0, risco=0.1, **somas) for g in p.risco.GRUPOS],
            ganhos=pd.DataFrame(columns=["acao", "cenario", "ic95_inf", "ic95_sup"]),
            efeito={a: {"30 dias": 0.0, "52 dias": 0.0} for a in ["desafio", "cupom", "whatsapp", "atendimento"]},
            sem_contato=dict(religaram=1, anuais_no_controle=2), saidas_controle={"30": 0.1, "52": 0.2},
            anuais_breve=1, contrib_anual_breve=1.0, contrib_carteira=1.0, churn_2026=0.1,
            churn_plano={plano: 0.1 for plano in p.PLANOS},
        )
        with tempfile.TemporaryDirectory() as pasta:
            destino = Path(pasta) / "roi.xlsx"
            p.montar(dados, destino)
            gerada, versionada = Planilha(destino), Planilha()
            self.assertEqual(versionada.formulas(), gerada.formulas())
            self.assertIn("Cálculo", gerada.wb.sheetnames)  # acentos intactos no sistema que roda o teste
            self.assertEqual(versionada.wb.sheetnames, gerada.wb.sheetnames)
            for aba in gerada.wb:
                self.assertEqual([c.value for c in versionada.wb[aba.title]["A"]], [c.value for c in aba["A"]], aba.title)


if __name__ == "__main__":
    unittest.main()
