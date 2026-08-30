def test_run_simulation_valid_profile(client):
    response = client.post(
        "/api/simulation/run",
        json={"profile": "moderado", "initial_amount": 100000, "monthly_contrib": 2000, "years": 10},
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body["data"]) == 11
    assert body["final_carteira"] > body["total_contributed"]


def test_run_simulation_invalid_profile_returns_404(client):
    response = client.post(
        "/api/simulation/run",
        json={"profile": "inexistente", "initial_amount": 1000, "years": 5},
    )
    assert response.status_code == 422  # rejeitado pelo enum ProfileType antes de chegar no handler


def test_run_simulation_invalid_years_returns_422(client):
    response = client.post(
        "/api/simulation/run",
        json={"profile": "moderado", "initial_amount": 1000, "years": 0},
    )
    assert response.status_code == 422


def test_scenarios_returns_six(client):
    response = client.get("/api/simulation/scenarios/arrojado")
    assert response.status_code == 200
    body = response.json()
    assert len(body["scenarios"]) == 6


def test_scenarios_invalid_profile_returns_404(client):
    response = client.get("/api/simulation/scenarios/inexistente")
    assert response.status_code == 404


def test_benchmarks_returns_four_rates(client):
    response = client.get("/api/simulation/benchmarks")
    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {"cdi", "ibovespa", "poupanca", "ipca"}
