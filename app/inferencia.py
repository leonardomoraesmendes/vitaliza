"""Inferência em português para a demonstração da Vitaliza via API local."""
import json
import os
import re
from urllib.request import Request, urlopen


def gerar(cliente, *, simulacao=False):
    porta = int(os.environ.get("VITALIZA_PORTA_LLM", "51387"))
    from ofertas import INSTRUCOES, TOM, oferta_do_perfil
    oferta = oferta_do_perfil(cliente)
    if oferta is None:
        raise ValueError("Perfil fora do envio.")
    sistema = ("Você escreve um rascunho de notificação do aplicativo Vitaliza, para revisão humana. "
               "Escreva em português brasileiro, uma pergunta curta e gentil, de até 180 caracteres. "
               "Adapte o convite ao comportamento observado, sem afirmar necessidades ou motivações não medidas. "
               "Não revele segmento, grupo de risco, score, cancelamento, dados financeiros ou dados pessoais. "
               "Use somente a oferta indicada. Não prometa resultados. Retorne só o texto final.")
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
    contexto["grupo_de_risco"] = cliente["grupo"]
    entrada = ("Contexto estruturado para orientar o texto (não reproduzir score ou números): "
               + json.dumps(contexto, ensure_ascii=False)
               + ". " + " ".join(filter(None, [TOM.get(cliente['persona']), INSTRUCOES[oferta]])))
    mensagens = [{"role": papel, "content": texto} for papel, texto in
                 [("system", sistema), *exemplos, ("user", entrada)]]
    endpoint_openai = "https://api.openai.com/v1/chat/completions"
    endpoint_gemini = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    endpoint = os.environ.get("VITALIZA_LLM_URL")
    if not endpoint:
        if os.getenv("GEMINI_API_KEY"):
            endpoint = endpoint_gemini
        elif os.getenv("OPENAI_API_KEY"):
            endpoint = endpoint_openai
        else:
            endpoint = f"http://127.0.0.1:{porta}/v1/chat/completions"
    modelos = {endpoint_openai: "gpt-4o-mini", endpoint_gemini: "gemini-4-hydrogen"}
    corpo = dict(model=os.getenv("VITALIZA_LLM_MODELO") or modelos.get(endpoint, "vitaliza-qwen"),
                 messages=mensagens)
    if endpoint != endpoint_gemini:
        corpo.update(temperature=0, seed=11, max_tokens=70)
    headers = {"Content-Type": "application/json"}
    chave = os.environ.get("VITALIZA_LLM_API_KEY")
    variaveis = {endpoint_openai: "OPENAI_API_KEY", endpoint_gemini: "GEMINI_API_KEY"}
    if endpoint in variaveis:
        chave = chave or os.environ.get(variaveis[endpoint])
        if not chave:
            raise ValueError(f"Configure {variaveis[endpoint]} no ambiente local.")
    if chave:
        headers["Authorization"] = f"Bearer {chave}"
    req = Request(endpoint,
                  data=json.dumps(corpo).encode(), headers=headers)
    with urlopen(req, timeout=45) as resposta:
        dados = json.load(resposta)
    texto = dados["choices"][0]["message"]["content"].strip().strip('"“”').strip()
    normalizado = texto.casefold()
    termos = {"desafio": ("desafio",), "pausa": ("pausa", "sessenta dias"),
              "atendimento": ("um mês grátis", "relig", "renovação"), "push": ("app",)}
    proibidos = ["desconto", "cupom", "garantid", "cancelamento", "score", "risco", "churn"]
    proibidos.extend(("adormecidos", "rotina em casa", "rua e ritmo", "novatos"))
    proibidos.extend(("distantes", "engajados", "recém-chegad"))
    for outra, palavra in (("desafio", "desafio"), ("pausa", "pausa"), ("atendimento", "grátis")):
        if oferta != outra:
            proibidos.append(palavra)
    if (len(texto) > 180 or texto.count("?") != 1 or not texto.endswith("?")
            or re.search(r"\d", normalizado)
            or any(palavra in normalizado for palavra in proibidos)
            or not all(termo in normalizado for termo in termos[oferta])):
        raise ValueError("O texto gerado requer revisão editorial.")
    return {"cliente": cliente, "mensagem": texto, "briefing": sistema + "\n\n" + entrada,
            "origem": "API de inferência configurada localmente",
            "modelo": dados["model"], "uso": dados.get("usage", {}), "prompt_completo": mensagens}
