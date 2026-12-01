"""Eventos opcionais de Pessoas, disponíveis no conjunto estendido."""

EVENTOS_DE_CLIMA = (
    (
        "Acidente de trabalho", "acidente_trabalho", 2, -6, 10,
        "Um acidente interrompeu parte das atividades no chão de fábrica.",
        "Equipes com carga de 85% ou mais na rodada anterior perdem 6 pontos de satisfação e têm 10% dos operadores afastados nesta rodada. Na próxima, os efeitos caem para 3 pontos e 5%.",
    ),
    (
        "Interdição do vestiário", "clima_equipe", 1, -4, 0,
        "Uma manutenção emergencial interditou o vestiário.",
        "A indisponibilidade das instalações reduz a satisfação em 4 pontos nesta rodada.",
    ),
    (
        "Interrupção no transporte dos funcionários", "clima_equipe", 1, -3, 8,
        "A interrupção do transporte deixou parte da equipe sem acesso à fábrica.",
        "A satisfação cai 3 pontos e 8% dos operadores ficam indisponíveis nesta rodada.",
    ),
    (
        "Reconhecimento da equipe", "clima_equipe", 1, 3, 0,
        "A turma celebrou o esforço das equipes de operação.",
        "O reconhecimento acrescenta 3 pontos de satisfação nesta rodada.",
    ),
)


def dados_eventos_clima():
    for nome, efeito, duracao, satisfacao, afastamento, frase, descricao in EVENTOS_DE_CLIMA:
        yield nome, {
            "tipo": "pessoas", "modo_aplicacao": "estado", "efeito_estado": efeito,
            "duracao_rodadas": duracao, "impacto_percentual": satisfacao,
            "afastamento_operadores_percent": afastamento, "frase_indicativa": frase,
            "descricao": descricao, "probabilidade": 8, "extensao": True,
            "unico_por_jogo": efeito == "acidente_trabalho",
        }
