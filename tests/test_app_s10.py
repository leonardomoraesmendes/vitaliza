"""Contratos de decisão e contexto; testes não aprovam o conteúdo pelo grupo."""
import json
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
        for grupo in ['Controle','Fora do piloto']:
            with patch('inferencia.gerar') as gerar:
                with self.assertRaisesRegex(ValueError,'bloqueado'):app.generate(dict(grupo=grupo),'local')
                gerar.assert_not_called()

    def test_perfil_inexistente(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'perfis.csv';p.write_text('perfil_id,persona,grupo,score,atividades,tempo_assinatura_dias\n')
            with patch.object(app,'PERFIS',p):
                with self.assertRaisesRegex(ValueError,'inexistente'):app.customer('V99999')

    def test_contexto_vai_ao_prompt_e_muda_com_o_perfil(self):
        chamadas=[]
        def fake(req,timeout):chamadas.append(json.loads(req.data));return Response()
        primeiro=dict(persona='Novatos',grupo='Convite',score='0.22',atividades='4',tempo_assinatura_dias='27')
        segundo={**primeiro,'score':'0.44','atividades':'0','tempo_assinatura_dias':'120'}
        with patch('inferencia.urlopen',side_effect=fake):
            inferencia.gerar(primeiro);inferencia.gerar(segundo)
        a=chamadas[0]['messages'][-1]['content'];b=chamadas[1]['messages'][-1]['content']
        self.assertNotEqual(a,b)
        self.assertIn('"score_expiracao_60d": 0.22',a)
        self.assertIn('"atividades_mes_fechado": 4',a)
        self.assertIn('não tratar como recém-chegado',b)

    def test_rejeita_texto_que_expoe_score(self):
        class Bad(Response):
            def read(self):return json.dumps({'choices':[{'message':{'content':'Seu score é 22, quer um desafio?'}}],'model':'teste'}).encode()
        with patch('inferencia.urlopen',return_value=Bad()):
            with self.assertRaisesRegex(ValueError,'revisão editorial'):
                inferencia.gerar(dict(persona='Novatos',grupo='Convite',score='0.22',atividades='4',tempo_assinatura_dias='27'))


if __name__=='__main__':unittest.main()
