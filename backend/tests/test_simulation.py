import pytest

from app.services.simulation import (
    BENCHMARK_RATES,
    get_benchmark_rates,
    get_scenarios,
    run_simulation,
)


def test_run_simulation_returns_years_plus_one_data_points():
    result = run_simulation("moderado", 10_000, 500, 10)
    assert len(result["data"]) == 11  # ano 0 até ano 10


def test_run_simulation_year_zero_is_initial_amount():
    result = run_simulation("moderado", 10_000, 500, 5)
    assert result["data"][0]["carteira"] == 10_000
    assert result["data"][0]["year"] == 0


def test_run_simulation_grows_over_time_with_positive_rate():
    result = run_simulation("conservador", 10_000, 0, 10)
    values = [point["carteira"] for point in result["data"]]
    assert values == sorted(values)
    assert values[-1] > values[0]


def test_run_simulation_total_contributed_matches_formula():
    result = run_simulation("moderado", 10_000, 1_000, 5)
    expected = 10_000 + 1_000 * 12 * 5
    assert result["total_contributed"] == pytest.approx(expected)


def test_run_simulation_roi_percentage_matches_final_vs_contributed():
    result = run_simulation("moderado", 10_000, 500, 10)
    expected_roi = (result["final_carteira"] - result["total_contributed"]) / result["total_contributed"] * 100
    assert result["roi_percentage"] == pytest.approx(expected_roi, abs=0.01)


def test_run_simulation_more_aggressive_profile_yields_more_with_same_inputs():
    conservador = run_simulation("conservador", 10_000, 500, 20)
    sofisticado = run_simulation("sofisticado", 10_000, 500, 20)
    assert sofisticado["final_carteira"] > conservador["final_carteira"]


def test_run_simulation_gain_vs_cdi_is_consistent():
    result = run_simulation("arrojado", 10_000, 500, 10)
    assert result["gain_vs_cdi"] == pytest.approx(result["final_carteira"] - result["final_cdi"], abs=0.01)


def test_get_scenarios_returns_six_scenarios():
    scenarios = get_scenarios("moderado")
    assert len(scenarios) == 6


def test_get_scenarios_higher_contribution_yields_higher_final_value():
    scenarios = get_scenarios("moderado")
    final_values = [s["final_carteira"] for s in scenarios]
    assert final_values == sorted(final_values)


def test_get_benchmark_rates_matches_module_constant():
    assert get_benchmark_rates() == BENCHMARK_RATES
    assert set(get_benchmark_rates().keys()) == {"cdi", "ibovespa", "poupanca", "ipca"}
