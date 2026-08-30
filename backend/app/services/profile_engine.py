"""
InvestIQ — Profile Engine
Lógica de perfil (suitability) e composição de carteiras por perfil.

Os retornos anuais esperados por perfil seguem a tabela documentada no
README ("Perfis de Investidor"); a composição de ativos dentro de cada
perfil é ilustrativa — pesos/retornos por ativo foram calibrados para que
a média ponderada bata com o retorno esperado do perfil, não vieram de
uma fonte de dados real. Este é um projeto educacional/demo (ver
disclaimer no README), não uma recomendação de investimento real.
"""
from typing import Any

from app.models.schemas import ProfileResult

_RISK_COLOR = {
    "Baixíssimo": "#2DBA74",
    "Baixo":      "#4A90D9",
    "Médio":      "#E8C96A",
    "Alto":       "#E8894A",
    "Altíssimo":  "#E05252",
}


def _asset(
    name: str,
    type_: str,
    description: str,
    allocation: float,
    annual_return: float,
    risk: str,
    liquidity: str,
    ticker: str | None = None,
) -> dict[str, Any]:
    asset: dict[str, Any] = {
        "name":          name,
        "type":          type_,
        "description":   description,
        "allocation":    allocation,
        "annual_return": annual_return,
        "risk":          risk,
        "risk_color":    _RISK_COLOR[risk],
        "liquidity":     liquidity,
    }
    if ticker:
        # Só ativos negociados em bolsa (Ações/BDR/FII/ETF) têm ticker —
        # é o que o market_service usa para saber o que cotar via Alpha
        # Vantage (RF/Fundos não têm cotação de mercado no mesmo sentido).
        asset["ticker"] = ticker
    return asset


def _build_profiles() -> dict[str, dict[str, Any]]:
    profiles: dict[str, dict[str, Any]] = {
        "conservador": {
            "name":        "Conservador",
            "subtitle":    "Preservação de capital, baixa volatilidade",
            "description": (
                "Prioriza segurança e liquidez, com exposição mínima a "
                "ativos de renda variável. Indicado para quem não tolera "
                "perdas no curto prazo ou tem horizonte curto de resgate."
            ),
            "color":       "#4A90D9",
            "score_range": "0–30",
            "risk_score":  2,
            "characteristics": [
                "Baixa volatilidade", "Alta liquidez", "Foco em Renda Fixa",
            ],
            "assets": [
                _asset("Tesouro Selic", "RF", "Título público pós-fixado, liquidez diária",
                       40, 11.0, "Baixíssimo", "D+1"),
                _asset("CDB 110% CDI", "RF", "Certificado de depósito bancário, garantido pelo FGC",
                       30, 11.5, "Baixo", "D+30"),
                _asset("LCI/LCA", "RF", "Crédito imobiliário/agronegócio, isento de IR",
                       20, 10.0, "Baixo", "D+90"),
                _asset("Fundo Renda Fixa", "Fundo", "Fundo referenciado, gestão ativa em títulos públicos",
                       10, 9.0, "Baixo", "D+1"),
            ],
        },
        "moderado": {
            "name":        "Moderado",
            "subtitle":    "Equilíbrio entre segurança e crescimento",
            "description": (
                "Combina Renda Fixa com uma parcela de renda variável "
                "(FIIs e ETF de Ibovespa) buscando retorno acima do CDI "
                "sem abrir mão de uma base de proteção."
            ),
            "color":       "#E8C96A",
            "score_range": "31–55",
            "risk_score":  5,
            "characteristics": [
                "Volatilidade moderada", "Diversificação", "RF + Renda Variável",
            ],
            "assets": [
                _asset("Tesouro IPCA+", "RF", "Título público indexado à inflação",
                       25, 10.0, "Baixo", "D+1"),
                _asset("FII Tijolo", "FII", "Fundo imobiliário de galpões logísticos e lajes corporativas",
                       20, 10.5, "Médio", "D+2", ticker="HGLG11.SAO"),
                _asset("ETF Ibovespa (BOVA11)", "Fundo", "Exposição passiva ao principal índice da B3",
                       30, 14.5, "Médio", "D+2", ticker="BOVA11.SAO"),
                _asset("Multimercado", "Fundo", "Fundo com estratégia macro, liquidez em D+30",
                       25, 13.0, "Médio", "D+30"),
            ],
        },
        "arrojado": {
            "name":        "Arrojado",
            "subtitle":    "Crescimento patrimonial no longo prazo",
            "description": (
                "Maior exposição a renda variável (ações e BDRs), com uma "
                "âncora menor em Renda Fixa. Aceita oscilações relevantes "
                "no curto prazo em troca de retorno potencial maior."
            ),
            "color":       "#8B6FD4",
            "score_range": "56–75",
            "risk_score":  7,
            "characteristics": [
                "Alta volatilidade", "Foco em Renda Variável", "Horizonte longo",
            ],
            "assets": [
                _asset("Tesouro IPCA+", "RF", "Âncora de proteção contra inflação",
                       10, 10.0, "Baixo", "D+1"),
                _asset("FII Híbrido", "FII", "Mescla de lajes corporativas e recebíveis imobiliários",
                       10, 11.0, "Médio", "D+2", ticker="HGLG11.SAO"),
                _asset("Blue Chips", "Ações", "Ações de empresas grandes e líderes de setor na B3",
                       45, 16.5, "Alto", "D+2", ticker="ITUB4.SAO"),
                _asset("BDR S&P 500", "BDR", "Recibo de ações de empresas globais, negociado na B3",
                       35, 17.5, "Alto", "D+2", ticker="AAPL34.SAO"),
            ],
        },
        "sofisticado": {
            "name":        "Sofisticado",
            "subtitle":    "Máxima exposição a risco e crescimento",
            "description": (
                "Portfólio concentrado em ativos de alto crescimento e "
                "criptoativos. Volatilidade elevada e horizonte de longo "
                "prazo são pré-requisitos — indicado só para quem já tem "
                "experiência e reserva de segurança separada."
            ),
            "color":       "#C97A3D",
            "score_range": "76–80",
            "risk_score":  9,
            "characteristics": [
                "Volatilidade muito alta", "Growth + Cripto", "Só p/ investidor experiente",
            ],
            "assets": [
                _asset("Growth Stocks", "Ações", "Ações de empresas em fase de crescimento acelerado",
                       30, 19.0, "Alto", "D+2", ticker="MGLU3.SAO"),
                _asset("Big Techs (BDR)", "BDR", "Recibos de grandes empresas de tecnologia global",
                       30, 18.5, "Alto", "D+2", ticker="NVDC34.SAO"),
                _asset("Small Caps", "Ações", "Ações de empresas menores, maior potencial e risco",
                       20, 23.0, "Altíssimo", "D+2", ticker="CASH3.SAO"),
                _asset("Criptoativos", "Cripto", "Exposição a Bitcoin/Ethereum via corretora regulada",
                       20, 27.0, "Altíssimo", "D+0"),
            ],
        },
    }

    for profile in profiles.values():
        profile["weighted_return"] = round(
            sum(a["annual_return"] * a["allocation"] for a in profile["assets"]) / 100, 2
        )

    return profiles


PROFILES: dict[str, dict[str, Any]] = _build_profiles()


def get_portfolio(profile_key: str) -> dict[str, Any]:
    """Retorna a carteira completa do perfil. Chamador garante que
    profile_key é válido (ver _check_profile nos routers)."""
    return PROFILES[profile_key]


def list_profiles_summary() -> list[dict[str, str]]:
    return [
        {
            "profile":         key,
            "name":            profile["name"],
            "score_range":     profile["score_range"],
            "expected_return": f"{profile['weighted_return']}% a.a.",
        }
        for key, profile in PROFILES.items()
    ]


# ── Quiz de Suitability ─────────────────────────────────────────────────────
# 8 perguntas, 4 alternativas cada (pontos 0/3/6/10) — máximo 80 pontos,
# alinhado com a faixa de pontuação da tabela de perfis do README.

QUIZ_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": 1, "category": "Objetivo",
        "question": "Qual seu principal objetivo ao investir?",
        "description": "Pense no que mais pesa na sua decisão hoje.",
        "options": [
            {"label": "Preservar o capital que já tenho", "points": 0},
            {"label": "Complementar renda no médio prazo", "points": 3},
            {"label": "Crescimento patrimonial no longo prazo", "points": 6},
            {"label": "Maximizar retorno, mesmo com risco elevado", "points": 10},
        ],
    },
    {
        "id": 2, "category": "Horizonte",
        "question": "Por quanto tempo pretende manter o dinheiro investido?",
        "description": "Considere quando você realmente vai precisar resgatar.",
        "options": [
            {"label": "Menos de 1 ano", "points": 0},
            {"label": "De 1 a 3 anos", "points": 3},
            {"label": "De 3 a 7 anos", "points": 6},
            {"label": "Mais de 7 anos", "points": 10},
        ],
    },
    {
        "id": 3, "category": "Tolerância a perdas",
        "question": "Se sua carteira caísse 20% em um mês, o que você faria?",
        "description": "Não existe resposta certa — seja honesto sobre como reagiria.",
        "options": [
            {"label": "Resgataria tudo imediatamente", "points": 0},
            {"label": "Resgataria parte para reduzir o risco", "points": 3},
            {"label": "Manteria e esperaria recuperar", "points": 6},
            {"label": "Aproveitaria para investir mais", "points": 10},
        ],
    },
    {
        "id": 4, "category": "Conhecimento",
        "question": "Como você avalia seu conhecimento sobre investimentos?",
        "description": "",
        "options": [
            {"label": "Iniciante, nunca investi", "points": 0},
            {"label": "Básico, conheço poupança e CDB", "points": 3},
            {"label": "Intermediário, já invisto em fundos/ações", "points": 6},
            {"label": "Avançado, opero ativamente e conheço derivativos", "points": 10},
        ],
    },
    {
        "id": 5, "category": "Estabilidade de renda",
        "question": "Como é sua fonte de renda atual?",
        "description": "",
        "options": [
            {"label": "Instável ou variável", "points": 0},
            {"label": "Estável, mas sem reserva de emergência", "points": 3},
            {"label": "Estável, com reserva de emergência formada", "points": 6},
            {"label": "Estável, múltiplas fontes, alta capacidade de poupança", "points": 10},
        ],
    },
    {
        "id": 6, "category": "Percentual investido",
        "question": "Que parcela do seu patrimônio total pretende investir aqui?",
        "description": "Quanto menor a parcela, menor o impacto de uma perda pontual.",
        "options": [
            {"label": "Mais de 70% do que tenho", "points": 0},
            {"label": "De 40% a 70%", "points": 3},
            {"label": "De 15% a 40%", "points": 6},
            {"label": "Menos de 15%", "points": 10},
        ],
    },
    {
        "id": 7, "category": "Reação a crises",
        "question": "Ao ver notícias de queda forte na bolsa, você:",
        "description": "",
        "options": [
            {"label": "Fica muito preocupado e evita investir", "points": 0},
            {"label": "Fica atento, mas mantém a estratégia", "points": 3},
            {"label": "Vê como parte natural do processo", "points": 6},
            {"label": "Vê como oportunidade de comprar mais barato", "points": 10},
        ],
    },
    {
        "id": 8, "category": "Experiência prévia",
        "question": "Você já investiu em ativos de maior risco (ações, multimercado, cripto)?",
        "description": "",
        "options": [
            {"label": "Nunca", "points": 0},
            {"label": "Já investi, mas com pouco resultado", "points": 3},
            {"label": "Já investi e tive experiências positivas", "points": 6},
            {"label": "Invisto regularmente e tenho boa experiência", "points": 10},
        ],
    },
]

_MAX_SCORE = sum(max(opt["points"] for opt in q["options"]) for q in QUIZ_QUESTIONS)

# Limites superiores (inclusive) de cada faixa — mesmos da tabela do README.
_SCORE_THRESHOLDS = [
    (30, "conservador", "Baixa"),
    (55, "moderado", "Moderada"),
    (75, "arrojado", "Alta"),
    (_MAX_SCORE, "sofisticado", "Muito alta"),
]


def get_quiz_questions() -> list[dict[str, Any]]:
    return QUIZ_QUESTIONS


def evaluate_quiz(answers: dict[int, int]) -> ProfileResult:
    """Soma os pontos das respostas e classifica no perfil correspondente.
    `answers` é {question_id: pontos_da_opção_escolhida}."""
    total_score = sum(answers.values())
    total_score = max(0, min(total_score, _MAX_SCORE))  # nunca sai da faixa válida

    for upper_bound, profile_key, risk_label in _SCORE_THRESHOLDS:
        if total_score <= upper_bound:
            profile = PROFILES[profile_key]
            return ProfileResult(
                profile=profile_key,
                total_score=total_score,
                max_score=_MAX_SCORE,
                percentage=round(total_score / _MAX_SCORE * 100, 1),
                risk_label=risk_label,
                description=profile["description"],
            )

    raise AssertionError("unreachable — _SCORE_THRESHOLDS cobre até _MAX_SCORE")
