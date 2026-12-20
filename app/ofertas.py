"""Ofertas disponíveis para rascunho. Seleção de tratados e disparo ficam fora do app."""
DESAFIO = "Renovação ligada, em risco"
VENCE_BREVE = "Renovação desligada, vence em breve"


def oferta_do_perfil(cliente):
    if cliente["grupo"] == DESAFIO:
        return "desafio"
    if cliente["grupo"] == VENCE_BREVE:
        return {"mensal": "pausa", "anual": "atendimento"}.get(cliente.get("plano"))
    if cliente["grupo"] == "Demais":
        return "push"
    return None


INSTRUCOES = {
    "desafio": "Convide para um desafio de treino no próprio ritmo.",
    "pausa": "Pergunte se quer conhecer a pausa da assinatura por até sessenta dias.",
    "atendimento": "Pergunte se quer saber sobre um mês grátis ao religar a renovação automática.",
    "push": "Faça um convite breve para explorar o app, sem incentivo comercial.",
}

# Tom por segmento, da tabela "Tom por segmento" de docs/entregas/plano_intervencao.md. O texto nunca cita o segmento.
TOM = {
    "Distantes": "Tom: recomeço curto e próxima meta. Não cite a ausência nem constranja pelo pouco uso.",
    "Engajados em vídeo": "Tom: rotina, constância e momento para si. Não cite saúde nem presuma onde ou por que a pessoa treina.",
    "Engajados ao ar livre": ("Tom: meta de distância ou ritmo, reconhecendo o tempo de casa. Não infira localização nem "
                              "prometa melhora de desempenho."),
    "Recém-chegados": ("Tom: primeira meta, escolhida pela pessoa, na rua ou em vídeo; boas-vindas só na fase dos primeiros "
                       "90 dias. Não fale de peso nem de aparência."),
}
