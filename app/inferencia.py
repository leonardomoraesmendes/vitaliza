"""Inferência em português para a demonstração da Vitaliza via API local."""
import json
import os
import re
from urllib.request import Request, urlopen


def gerar(cliente):
    porta = int(os.environ.get("VITALIZA_PORTA_LLM", "51387"))
    if cliente["grupo"] != "Convite":
        raise ValueError("Perfil fora do envio.")
    oferta = "um desafio guiado de treino"
    sistema = ("Você escreve um rascunho de notificação do aplicativo Vitaliza, para revisão humana. "
               "Escreva em português brasileiro, uma pergunta curta e gentil, de até 180 caracteres. "
               "Adapte o convite ao comportamento observado, sem afirmar necessidades ou motivações não medidas. "
               "Não revele score, risco, cancelamento, dados financeiros ou dados pessoais. "
               "Não prometa resultado, desconto ou gratuidade. Retorne só o texto final.")
    exemplos = [
        ("user", "Oferta: aula de dança. Redija o convite."),
        ("assistant", "Que tal experimentar uma aula de dança no seu ritmo?"),
        ("user", "Oferta: plano de caminhada. Redija o convite."),
        ("assistant", "Quer experimentar um plano de caminhada que caiba na sua semana?"),
    ]
    dias = int(float(cliente['tempo_assinatura_dias']))
    fase = "primeiros 90 dias de assinatura" if dias < 90 else "assinatura com pelo menos 90 dias; não tratar como recém-chegado"
    contexto = {"persona_chave_herdada": cliente['persona'],
                "score_expiracao_60d": float(cliente['score']),
                "atividades_mes_fechado": int(float(cliente['atividades'])),
                "tempo_assinatura_dias": dias, "fase_observada": fase}
    entrada = ("Contexto estruturado para orientar o texto (não reproduzir score ou números): "
               + json.dumps(contexto, ensure_ascii=False)
               + ". Oferta proposta, ainda sujeita à aprovação do grupo: " + oferta
               + ". Convide a experimentar um desafio no próprio ritmo; não pressuponha que parou de treinar.")
    mensagens = [{"role": papel, "content": texto} for papel, texto in
                 [("system", sistema), *exemplos, ("user", entrada)]]
    corpo = dict(model=os.environ.get("VITALIZA_LLM_MODELO", "vitaliza-qwen"), messages=mensagens, temperature=0, seed=11, max_tokens=70)
    req = Request(os.environ.get("VITALIZA_LLM_URL", f"http://127.0.0.1:{porta}/v1/chat/completions"),
                  data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=45) as resposta:
        dados = json.load(resposta)
    texto = dados["choices"][0]["message"]["content"].strip().strip('"“”').strip()
    if (len(texto) > 180 or texto.count("?") != 1 or not texto.endswith("?")
            or re.search(r'\d|churn|score|cancelamento|garantid|desconto|grátis|risco', re.sub(r'\b6 semanas\b','seis semanas',texto), re.I)
            or 'desafio' not in texto.lower()):
        raise ValueError("O texto gerado requer revisão editorial.")
    return {"cliente": cliente, "mensagem": texto, "briefing": sistema + "\n\n" + entrada,
            "origem": "API de inferência configurada localmente",
            "modelo": dados["model"], "uso": dados.get("usage", {}), "prompt_completo": mensagens}
