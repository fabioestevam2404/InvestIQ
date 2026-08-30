"""
InvestIQ — AI Insight Service
Gera uma análise textual da carteira via Claude (Anthropic). O router
(app/routers/report.py) já garante que ANTHROPIC_API_KEY está setada
antes de chamar generate_insight — este módulo assume que está.
"""
import os

import anthropic

from app.services.profile_engine import get_portfolio
from app.services.simulation import run_simulation

# Configurável via env var — troque pelo modelo/plano da sua conta caso
# precise. claude-sonnet-5 é o padrão por equilibrar qualidade e custo
# para um texto curto de análise.
_DEFAULT_MODEL = "claude-sonnet-5"
_MAX_TOKENS = 600

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


def _build_prompt(profile_key: str, initial_amount: float, monthly_contrib: float, years: int) -> str:
    portfolio = get_portfolio(profile_key)
    simulation = run_simulation(profile_key, initial_amount, monthly_contrib, years)

    return (
        "Você é um analista financeiro. Escreva uma análise curta (3-4 parágrafos, "
        "em português) desta carteira de investimentos para um cliente de private banking:\n\n"
        f"Perfil: {portfolio['name']} — {portfolio['description']}\n"
        f"Retorno ponderado esperado: {portfolio['weighted_return']}% a.a.\n"
        f"Score de risco: {portfolio['risk_score']}/10\n"
        f"Simulação: aporte inicial R$ {initial_amount:,.2f}, aporte mensal "
        f"R$ {monthly_contrib:,.2f}, horizonte de {years} anos.\n"
        f"Patrimônio final projetado: R$ {simulation['final_carteira']:,.2f} "
        f"({simulation['roi_percentage']:.1f}% de retorno sobre o total aportado).\n\n"
        "Comente a adequação do perfil ao objetivo, os principais riscos da carteira "
        "e um ponto de atenção prático para o investidor. Não dê recomendação de compra "
        "de ativos específicos fora da carteira apresentada."
    )


def generate_insight(profile_key: str, initial_amount: float, monthly_contrib: float, years: int) -> str:
    prompt = _build_prompt(profile_key, initial_amount, monthly_contrib, years)

    message = _get_client().messages.create(
        model=os.environ.get("ANTHROPIC_MODEL", _DEFAULT_MODEL),
        max_tokens=_MAX_TOKENS,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
