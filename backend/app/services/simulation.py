"""
InvestIQ — Simulation Service
Projeção de valor futuro (FV) com aportes mensais, comparando a carteira do
perfil contra três benchmarks de referência. As taxas de benchmark abaixo
são valores médios ilustrativos (não são dados de mercado ao vivo) — ver
disclaimer no README.
"""
from typing import Any

from app.services.profile_engine import get_portfolio

# Taxas anuais assumidas para os benchmarks (%). Valores de referência de
# longo prazo, não cotações em tempo real.
BENCHMARK_RATES: dict[str, float] = {
    "cdi":      10.5,
    "ibovespa": 12.0,
    "poupanca": 6.2,
    "ipca":     4.0,
}

# Cenários padrão de aporte mensal usados por get_scenarios (6 cenários,
# conforme documentado no README).
_SCENARIO_MONTHLY_CONTRIBS = [0, 500, 1000, 2000, 5000, 10000]
_SCENARIO_DEFAULT_INITIAL = 10_000.0
_SCENARIO_DEFAULT_YEARS = 10


def _future_value_series(initial: float, monthly: float, annual_rate_pct: float, years: int) -> list[float]:
    """Valor acumulado ao final de cada ano (índice 0 = ano 0, antes de
    qualquer aporte/rendimento), compondo mensalmente."""
    monthly_rate = (1 + annual_rate_pct / 100) ** (1 / 12) - 1
    balance = initial
    values = [round(balance, 2)]
    for _year in range(years):
        for _month in range(12):
            balance = balance * (1 + monthly_rate) + monthly
        values.append(round(balance, 2))
    return values


def run_simulation(profile: str, initial_amount: float, monthly_contrib: float, years: int) -> dict[str, Any]:
    portfolio = get_portfolio(profile)
    weighted_return = portfolio["weighted_return"]

    carteira = _future_value_series(initial_amount, monthly_contrib, weighted_return, years)
    cdi      = _future_value_series(initial_amount, monthly_contrib, BENCHMARK_RATES["cdi"], years)
    ibov     = _future_value_series(initial_amount, monthly_contrib, BENCHMARK_RATES["ibovespa"], years)
    poup     = _future_value_series(initial_amount, monthly_contrib, BENCHMARK_RATES["poupanca"], years)

    data = [
        {"year": year, "carteira": carteira[year], "cdi": cdi[year], "ibovespa": ibov[year], "poupanca": poup[year]}
        for year in range(years + 1)
    ]

    total_contributed = initial_amount + monthly_contrib * 12 * years
    final_carteira = carteira[-1]
    roi_percentage = (
        round((final_carteira - total_contributed) / total_contributed * 100, 2)
        if total_contributed > 0 else 0.0
    )

    return {
        "data":              data,
        "weighted_return":   weighted_return,
        "final_carteira":    final_carteira,
        "final_cdi":         cdi[-1],
        "final_ibovespa":    ibov[-1],
        "gain_vs_cdi":       round(final_carteira - cdi[-1], 2),
        "total_contributed": round(total_contributed, 2),
        "roi_percentage":    roi_percentage,
    }


def get_scenarios(profile: str) -> list[dict[str, Any]]:
    """Compara o mesmo perfil sob 6 valores de aporte mensal distintos,
    com valor inicial e horizonte padrão (ver constantes acima)."""
    scenarios = []
    for monthly in _SCENARIO_MONTHLY_CONTRIBS:
        result = run_simulation(profile, _SCENARIO_DEFAULT_INITIAL, monthly, _SCENARIO_DEFAULT_YEARS)
        scenarios.append({
            "monthly_contrib":   monthly,
            "final_carteira":    result["final_carteira"],
            "total_contributed": result["total_contributed"],
            "roi_percentage":    result["roi_percentage"],
        })
    return scenarios


def get_benchmark_rates() -> dict[str, float]:
    return BENCHMARK_RATES
