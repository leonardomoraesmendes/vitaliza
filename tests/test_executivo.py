import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import executivo as e  # noqa: E402


class FormatoTest(unittest.TestCase):
    def test_numeros_em_portugues(self):
        self.assertEqual(e.br(14753), "14.753")
        self.assertEqual(e.reais(4720.68), "R$ 4.721")
        self.assertEqual(e.pct(4.99, 2), "4,99%")
        self.assertEqual(e.pp(-1.74), "−1,7 p.p.")


class RiscoTest(unittest.TestCase):
    def test_sem_retorno_fica_pendente(self):
        linhas = e.secao_risco({"retorno": None})
        self.assertIn("Pendente (#51)", linhas[-1])

    def test_total_e_grafico(self):
        # Dados sintéticos, sem relação com o data room.
        nomes = ["Renovação desligada, vence em breve", "Renovação desligada, vence depois", "Não acordar",
                 "Renovação ligada, em risco", "Demais"]
        grupos = pd.DataFrame({"pessoas": [1, 2, 3, 4, 5], "contribuicao_mensal_media": [10.0] * 5}, index=nomes)
        acao = dict(tratados=10, custo_fixo=100.0, empata_com_pp=1.0, **{"resultado_30 dias": 50.0, "payback_meses_30 dias": 2.0})
        acoes = pd.DataFrame([acao] * 4, index=["desafio", "whatsapp", "atendimento", "total sem o cupom"])
        teto = pd.DataFrame([{"item": "custo do mês com o cupom no pior caso", "valor": 900.0, "uso_pct": 9.0}])
        ganhos = pd.DataFrame([{"acao": "desafio", "cenario": "30 dias", "ganho_pp": 2.0, "ic95_inf": -1.0, "ic95_sup": 5.0}])
        ltv = {"com_contato": 4_400.0, "por_grupo": {nomes[0]: 3_000.0, nomes[3]: 1_200.0}}
        texto = "\n".join(e.secao_risco({"retorno": {"grupos": grupos, "acoes": acoes, "teto": teto, "ganhos": ganhos, "ltv": ltv}}))
        self.assertIn("R$ 4 mil de LTV em risco", texto)
        self.assertIn("| **Total** | 15 | |", texto)
        self.assertIn("graficos/06_grupos_risco.svg", texto)
        self.assertIn("3 pagantes estavam com a renovação desligada", texto)


if __name__ == "__main__":
    unittest.main()
