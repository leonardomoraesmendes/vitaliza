"""Aplicativo local. O navegador seleciona um assinante e o servidor gera a mensagem localmente."""
from argparse import ArgumentParser
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
import csv,json,webbrowser,os
from urllib.parse import urlparse, parse_qs
ROOT=Path(__file__).resolve().parents[1]
PERFIS = ROOT / 'dados/processados/s10/perfis_modelo.csv'
MODELO_RENOVACAO = ROOT / 'dados/saidas/s10/modelo_renovacao.json'
INTERFACE=Path(__file__).with_name('interface.html')
DEMO_SINTETICA = False


def customer(customer_id):
    if DEMO_SINTETICA:
        from demo_sintetica import consultar
        return consultar(customer_id)
    from previsao_renovacao import DadosModeloInvalidos, prever

    with PERFIS.open(encoding="utf-8", newline="") as stream:
        for perfil in csv.DictReader(stream):
            if perfil.get('perfil_id') != customer_id:
                continue
            score, acima_limiar, grupo = prever(perfil, MODELO_RENOVACAO)
            try:
                return {
                    'persona': perfil['persona'],
                    'grupo': grupo,
                    'plano': 'mensal' if float(perfil['mensal']) else 'anual',
                    'atividades': int(float(perfil['atividades'])),
                    'tempo_assinatura_dias': int(perfil['tempo_assinatura_dias']),
                    'score': score,
                    'acima_limiar': acima_limiar,
                }
            except (KeyError, TypeError, ValueError, OverflowError) as erro:
                raise DadosModeloInvalidos('Perfil incompleto. Execute a reprodução S10.') from erro
    raise ValueError('Perfil inexistente.')


def pode_gerar(cliente):
    from ofertas import DESAFIO, oferta_do_perfil
    if DEMO_SINTETICA:
        return cliente['grupo'] == DESAFIO
    return oferta_do_perfil(cliente) is not None


def generate(cliente, motor):
    if not pode_gerar(cliente):
        raise ValueError('Contato bloqueado pelo plano de intervenção para este grupo.')
    from inferencia import gerar
    return gerar(cliente, simulacao=True) if DEMO_SINTETICA else gerar(cliente)


def configuracao():
    if DEMO_SINTETICA:
        from demo_sintetica import EXEMPLOS
        return {"sintetica": True, "exemplos": EXEMPLOS}
    return {
        "sintetica": False,
        "exemplos": [(codigo, f"Perfil {codigo}") for codigo in ("V00004", "V00046", "V00002")],
    }


def responder_json(handler, status, data):
    handler.send_response(status)
    handler.send_header('Content-Type', 'application/json; charset=utf-8')
    handler.end_headers()
    handler.wfile.write(json.dumps(data, ensure_ascii=False).encode())



class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed=urlparse(self.path)
        if parsed.path == '/api/config':
            responder_json(self, 200, configuracao())
            return
        if parsed.path=='/api/perfil':
            from previsao_renovacao import DadosModeloInvalidos

            try:
                code=parse_qs(parsed.query).get('id',[''])[0]
                record=customer(code)
                data={**record,'perfil_id':code,'pode_gerar':pode_gerar(record)}
                status=200
            except (DadosModeloInvalidos, FileNotFoundError):
                data = {'erro': 'Dados locais indisponíveis. Execute a reprodução S10.'}
                status = 503
            except ValueError:
                erro = ('Perfil sintético indisponível. Escolha um dos exemplos.' if DEMO_SINTETICA
                        else 'Perfil indisponível. Confira o código escolhido.')
                data = {'erro': erro}
                status = 404
            responder_json(self, status, data)
            return
        if parsed.path not in ('/','/App_Vitaliza.html'):self.send_error(404);return
        data=INTERFACE.read_bytes()
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(data)
    def do_POST(self):
        try:
            if self.path!='/api/mensagem':self.send_error(404);return
            origin=self.headers.get('Origin')
            if origin and origin!=('http://'+self.headers['Host']):self.send_error(403);return
            size=int(self.headers.get('Content-Length',0))
            if not 1<=size<=100:raise ValueError('Entrada inválida.')
            req=json.loads(self.rfile.read(size)); data=generate(customer(req['id']),req.get('motor','local'))
            status=200
        except Exception as exc:
            data={'erro':str(exc)};status=400
        responder_json(self, status, data)
if __name__=='__main__':
    parser = ArgumentParser(description="Aplicativo local do case Vitaliza.")
    parser.add_argument("--demo-sintetica", action="store_true", help="Executa o modelo com perfis inventados.")
    DEMO_SINTETICA = parser.parse_args().demo_sintetica
    httpd=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    addr=f'http://127.0.0.1:{httpd.server_port}'
    print(addr,flush=True)
    if not os.environ.get('VITALIZA_SEM_NAVEGADOR'): webbrowser.open(addr)
    httpd.serve_forever()
