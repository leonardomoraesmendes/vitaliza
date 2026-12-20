"""Contratos de decisão e contexto; testes não aprovam o conteúdo pelo grupo."""
import csv
import json
from math import exp
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import app_vitaliza as app
import inferencia


class Response:
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def read(self):return json.dumps({'choices':[{'message':{'content':'Que tal experimentar um desafio no seu ritmo?'}}], 'model':'teste','usage':{}}).encode()


class TestContratos(unittest.TestCase):
    def test_perfis_bloqueados_nao_chamam_modelo(self):
        for grupo in ['Controle', 'Fora do piloto', 'Convite', 'Classificação pendente']:
            with patch('inferencia.gerar') as gerar:
                with self.assertRaisesRegex(ValueError,'bloqueado'):app.generate(dict(grupo=grupo),'local')
                gerar.assert_not_called()

    def test_ofertas_do_fluxo_normal(self):
        from ofertas import oferta_do_perfil, VENCE_BREVE
        self.assertEqual(oferta_do_perfil(dict(grupo=VENCE_BREVE, plano="mensal")), "pausa")
        self.assertEqual(oferta_do_perfil(dict(grupo=VENCE_BREVE, plano="anual")), "atendimento")
        self.assertEqual(oferta_do_perfil(dict(grupo="Demais")), "push")
        for grupo in ("Não acordar", "Renovação desligada, vence depois"):
            with patch("inferencia.urlopen") as abrir:
                with self.assertRaisesRegex(ValueError, "bloqueado"):
                    app.generate(dict(grupo=grupo), "local")
                abrir.assert_not_called()

    def test_perfil_inexistente(self):
        with TemporaryDirectory() as d:
            p = Path(d) / 'perfis_modelo.csv'
            p.write_text('perfil_id,persona,atividades,tempo_assinatura_dias\n', encoding="utf-8")
            with patch.object(app,'PERFIS',p):
                with self.assertRaisesRegex(ValueError,'inexistente'):app.customer('V99999')

    def test_contexto_vai_ao_prompt_e_muda_com_o_perfil(self):
        chamadas=[]
        def fake(req,timeout):chamadas.append(json.loads(req.data));return Response()
        primeiro=dict(persona='Novatos',grupo='Renovação ligada, em risco',score='0.22',atividades='4',tempo_assinatura_dias='27')
        segundo={**primeiro,'score':'0.44','atividades':'0','tempo_assinatura_dias':'120'}
        with patch('inferencia.urlopen',side_effect=fake):
            inferencia.gerar(primeiro);inferencia.gerar(segundo)
        a=chamadas[0]['messages'][-1]['content'];b=chamadas[1]['messages'][-1]['content']
        self.assertNotEqual(a,b)
        self.assertIn('"score_expiracao_60d": 0.22',a)
        self.assertIn('"atividades_mes_fechado": 4',a)
        self.assertIn('não tratar como recém-chegado',b)

    def test_tom_do_segmento_vem_do_plano_e_fica_fora_do_contexto(self):
        from ofertas import TOM
        plano = (Path(__file__).resolve().parents[1] / "docs/entregas/plano_intervencao.md").read_text(encoding="utf-8")
        tabela = plano[plano.index("### Tom por segmento"):plano.index("### O que nenhuma mensagem diz")]
        for segmento in TOM:
            self.assertIn(f"**{segmento}**", tabela)
        chamadas = []
        def fake(req, timeout): chamadas.append(json.loads(req.data)); return Response()
        for segmento in TOM:
            with patch("inferencia.urlopen", side_effect=fake):
                inferencia.gerar(dict(persona=segmento, grupo="Renovação ligada, em risco", score=0.2,
                                      atividades=2, tempo_assinatura_dias=200))
            self.assertIn(TOM[segmento], chamadas[-1]["messages"][-1]["content"])

    def test_rota_openai_recebe_seis_campos_sem_identificador(self):
        perfil = dict(persona="Distantes", grupo="Renovação ligada, em risco", score=0.25,
                      atividades=3, tempo_assinatura_dias=100, perfil_id="V99999")
        with patch.dict("os.environ", {"OPENAI_API_KEY": "chave-ficticia"}, clear=True):
            with patch("inferencia.urlopen", return_value=Response()) as abrir:
                inferencia.gerar(perfil)
            req = abrir.call_args.args[0]
            self.assertEqual(req.full_url, "https://api.openai.com/v1/chat/completions")
            self.assertEqual(req.get_header("Authorization"), "Bearer chave-ficticia")
            entrada = json.loads(req.data)["messages"][-1]["content"]
            contexto, _ = json.JSONDecoder().raw_decode(entrada[entrada.index("{"):])
            self.assertEqual(set(contexto), {"persona_chave_herdada", "grupo_de_risco",
                             "score_expiracao_60d", "atividades_mes_fechado",
                             "tempo_assinatura_dias", "fase_observada"})
            self.assertNotIn("V99999", entrada)
            with patch.dict("os.environ", {"VITALIZA_LLM_URL": "http://127.0.0.1:5000"}):
                with patch("inferencia.urlopen", return_value=Response()) as local:
                    inferencia.gerar(perfil)
                self.assertIsNone(local.call_args.args[0].get_header("Authorization"))

    def test_gemini_usa_somente_a_chave_do_google(self):
        perfil = dict(persona="Distantes", grupo="Renovação ligada, em risco", score=0.25,
                      atividades=3, tempo_assinatura_dias=100)
        with patch.dict("os.environ", {"OPENAI_API_KEY": "openai", "GEMINI_API_KEY": "google"}, clear=True):
            with patch("inferencia.urlopen", return_value=Response()) as abrir:
                inferencia.gerar(perfil)
        req = abrir.call_args.args[0]
        self.assertEqual(req.full_url, "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions")
        self.assertEqual(req.get_header("Authorization"), "Bearer google")
        self.assertNotIn("openai", req.data.decode())

    def test_rejeita_texto_que_expoe_score(self):
        class Bad(Response):
            def read(self):return json.dumps({'choices':[{'message':{'content':'Seu score é 22, quer um desafio?'}}],'model':'teste'}).encode()
        with patch('inferencia.urlopen',return_value=Bad()):
            with self.assertRaisesRegex(ValueError,'revisão editorial'):
                inferencia.gerar(dict(persona='Novatos',grupo='Renovação ligada, em risco',score='0.22',atividades='4',tempo_assinatura_dias='27'))

    def test_rejeita_nome_de_segmento_no_rascunho(self):
        perfil = dict(persona="Recém-chegados", grupo="Renovação ligada, em risco",
                      score=0.22, atividades=4, tempo_assinatura_dias=27)
        nomes = ("Novatos", "Distantes", "Engajados em vídeo", "Engajados ao ar livre",
                 "Recém-chegados")
        for nome in nomes:
            class ComNome(Response):
                def read(self, nome=nome):
                    texto = f"Que tal um desafio para o grupo {nome}?"
                    return json.dumps({"choices": [{"message": {"content": texto}}]}).encode()

            with self.subTest(nome=nome), patch("inferencia.urlopen", return_value=ComNome()):
                with self.assertRaisesRegex(ValueError, "revisão editorial"):
                    inferencia.gerar(perfil)


class TestPrevisaoRenovacao(unittest.TestCase):
    def setUp(self):
        from previsao_renovacao import FEATURES_RENOVACAO

        pasta = self.enterContext(TemporaryDirectory())
        self.perfis = Path(pasta) / "perfis_modelo.csv"
        self.modelo = Path(pasta) / "modelo_renovacao.json"
        self.enterContext(patch.multiple(app, PERFIS=self.perfis, MODELO_RENOVACAO=self.modelo))
        self.pesos = dict.fromkeys(FEATURES_RENOVACAO, 0.0)
        self.pesos["intercepto"] = -2.0
        self.pesos["desligada_mensal"] = 3.0
        self._gravar_modelo()
        perfil = dict.fromkeys(FEATURES_RENOVACAO, 0.0)
        perfil.update(persona="Distantes", atividades=0, tempo_assinatura_dias=200, score=0.99)
        with self.perfis.open("w", encoding="utf-8", newline="") as arquivo:
            writer = csv.DictWriter(arquivo, fieldnames=["perfil_id", *perfil])
            writer.writeheader()
            writer.writerow(dict(perfil, perfil_id="V00001", mensal=1))
            writer.writerow(dict(perfil, perfil_id="V00002", mensal=1, desligada_mensal=1))
            writer.writerow(dict(perfil, perfil_id="V00003", desligada_anual_perto=1))

    def _gravar_modelo(self):
        dados = {
            "coeficientes": self.pesos,
            "logistica_renovacao": {"limiar": 0.5},
            "logistica_base": {"limiar": 0.9},
        }
        self.modelo.write_text(json.dumps(dados), encoding="utf-8")

    def test_fluxo_normal_calcula_risco_e_ignora_score_pronto(self):
        primeiro, segundo, terceiro = (app.customer(f"V{i:05d}") for i in range(1, 4))
        self.assertAlmostEqual(primeiro["score"], 1 / (1 + exp(2)))
        self.assertAlmostEqual(segundo["score"], 1 / (1 + exp(-1)))
        self.assertAlmostEqual(terceiro["score"], primeiro["score"])
        self.assertFalse(primeiro["acima_limiar"])
        self.assertTrue(segundo["acima_limiar"])
        self.assertEqual(segundo["grupo"], "Renovação desligada, vence em breve")
        self.assertTrue(app.pode_gerar(segundo))
        self.assertNotIn("desligada_mensal", segundo)

        self.pesos["desligada_mensal"] = 2.0
        self._gravar_modelo()
        no_limiar = app.customer("V00002")
        self.assertEqual(no_limiar["score"], 0.5)
        self.assertTrue(no_limiar["acima_limiar"])

    def test_modelo_incompleto_e_perfil_desatualizado_exigem_reproducao(self):
        from previsao_renovacao import DadosModeloInvalidos

        del self.pesos["loja"]
        self._gravar_modelo()
        with self.assertRaisesRegex(DadosModeloInvalidos, "reprodução S10"):
            app.customer("V00001")
        self.pesos["loja"] = 0.0
        self._gravar_modelo()
        self.perfis.write_text("perfil_id,score\nV00001,0.99\n", encoding="utf-8")
        with self.assertRaisesRegex(DadosModeloInvalidos, "reprodução S10"):
            app.customer("V00001")


class TestDemonstracaoSintetica(unittest.TestCase):
    def test_perfis_passam_pelo_modelo_e_cobrem_os_cinco_grupos(self):
        from demo_sintetica import consultar

        esperados = {
            "D00001": "Renovação desligada, vence em breve",
            "D00002": "Renovação desligada, vence depois",
            "D00003": "Não acordar",
            "D00004": "Renovação ligada, em risco",
            "D00005": "Demais",
        }
        with patch.object(app, "DEMO_SINTETICA", True):
            perfis = {codigo: app.customer(codigo) for codigo in esperados}
            self.assertEqual({codigo: perfil["grupo"] for codigo, perfil in perfis.items()}, esperados)
            self.assertGreater(perfis["D00004"]["score"], perfis["D00005"]["score"])
            # Mudar a probabilidade emitida pelo modelo muda a decisão, sem editar o perfil.
            with patch("demo_sintetica.pontuar_logistica", return_value=[0.01]) as pontuar:
                self.assertEqual(consultar("D00004")["grupo"], "Demais")
                pontuar.assert_called_once()
            with self.assertRaisesRegex(ValueError, "inexistente"):
                app.customer("V00060")

    def test_so_desafio_pode_usar_a_api(self):
        with patch.object(app, "DEMO_SINTETICA", True), patch("inferencia.urlopen") as abrir:
            abrir.return_value = Response()
            for codigo in ("D00001", "D00002", "D00003", "D00005"):
                with self.subTest(codigo=codigo), self.assertRaisesRegex(ValueError, "bloqueado"):
                    app.generate(app.customer(codigo), "local")
            abrir.assert_not_called()
            resposta = app.generate(app.customer("D00004"), "local")
            self.assertEqual(resposta["mensagem"], "Que tal experimentar um desafio no seu ritmo?")
            abrir.assert_called_once()
            briefing = json.loads(abrir.call_args.args[0].data)["messages"][-1]["content"]
            self.assertIn('"grupo_de_risco": "Renovação ligada, em risco"', briefing)
            self.assertNotIn("D00004", briefing)
            self.assertNotIn("user_id", briefing)


if __name__=='__main__':unittest.main()
